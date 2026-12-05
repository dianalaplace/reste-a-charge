"""quote + coverage table + Sécu rules -> Sécu part, insurer part, out-of-pocket, per line.

Errors are returned as `CalculationError` values (never raised), so the agent can read the
code and hand off to a human. Assumptions are cited as ASSUMPTION-n (docs/OPEN_QUESTIONS.md).
"""

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal

from pydantic import BaseModel, ConfigDict

from reste_a_charge.domain import (
    Basket,
    Category,
    Clause,
    CoverageTable,
    DentalLine,
    FlatAmount,
    FullReimbursement,
    GlassesLine,
    OpticalItem,
    PercentOfBrss,
    Quote,
    Rule,
)

CENT = Decimal("0.01")
ZERO = Decimal("0.00")
HUNDRED = Decimal(100)


class LineResult(BaseModel):
    model_config = ConfigDict(frozen=True)
    line_id: str
    price: Decimal
    secu: Decimal
    insurer: Decimal
    out_of_pocket: Decimal
    clause_id: str
    rule_ids: tuple[str, ...]
    steps: tuple[str, ...]


class Totals(BaseModel):
    model_config = ConfigDict(frozen=True)
    price: Decimal
    secu: Decimal
    insurer: Decimal
    out_of_pocket: Decimal


class Reimbursement(BaseModel):
    model_config = ConfigDict(frozen=True)
    quote_id: str
    table_id: str
    lines: tuple[LineResult, ...]
    totals: Totals


class CalculationError(BaseModel):
    """A structured reason the amount cannot be computed. The agent must hand off."""

    model_config = ConfigDict(frozen=True)
    code: str
    message: str
    line_id: str | None = None


def cents(value: Decimal) -> Decimal:
    """Round to the cent, half up (ASSUMPTION-4)."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def euros(value: Decimal) -> str:
    return f"{cents(value)} €"


def compute(
    quote: Quote, table: CoverageTable, rules: Sequence[Rule]
) -> Reimbursement | CalculationError:
    """Compute the full breakdown, or the first error met."""
    results: list[LineResult] = []
    for line in quote.lines:
        result = (
            _dental(line, table, rules)
            if isinstance(line, DentalLine)
            else _glasses(line, table, rules)
        )
        if isinstance(result, CalculationError):
            return result
        results.append(result)
    totals = Totals(
        price=sum((r.price for r in results), ZERO),
        secu=sum((r.secu for r in results), ZERO),
        insurer=sum((r.insurer for r in results), ZERO),
        out_of_pocket=sum((r.out_of_pocket for r in results), ZERO),
    )
    return Reimbursement(quote_id=quote.id, table_id=table.id, lines=tuple(results), totals=totals)


# --- dental -------------------------------------------------------------------------------


def clause_act_type(line: DentalLine) -> str:
    """Map a crown to the table's act type. Visible = FDI positions 1-5 (ASSUMPTION-1)."""
    if line.act_type == "crown_temporary":
        return "crown_temporary"
    position = line.tooth % 10
    return "crown_or_bridge_visible" if 1 <= position <= 5 else "crown_or_bridge_non_visible"


def _find_rule(
    rules: Sequence[Rule], category: Category, act_type: str, basket: Basket
) -> Rule | None:
    for rule in rules:
        if (rule.category, rule.act_type, rule.basket) == (category, act_type, basket):
            return rule
    return None


def _dental(
    line: DentalLine, table: CoverageTable, rules: Sequence[Rule]
) -> LineResult | CalculationError:
    rule = _find_rule(rules, Category.DENTAL, line.act_type, line.basket)
    if rule is None and line.basket == Basket.LIBRE:
        rule = _find_rule(rules, Category.DENTAL, "crown_any", Basket.LIBRE)
    if rule is None:
        return CalculationError(
            code="no_rule",
            message=f"No Sécu rule for {line.act_type} in basket {line.basket}",
            line_id=line.id,
        )
    clause = table.find(Category.DENTAL, clause_act_type(line), line.basket)
    if clause is None:
        return CalculationError(
            code="no_clause",
            message=f"No clause in {table.id} for {clause_act_type(line)} / {line.basket}",
            line_id=line.id,
        )

    steps: list[str] = []
    secu = cents(line.brss * rule.rate_percent / HUNDRED)
    steps.append(f"Sécu = {euros(line.brss)} x {rule.rate_percent} % = {euros(secu)} [{rule.id}]")

    if isinstance(clause.formula, FullReimbursement):
        covered = line.price
        if rule.price_cap is not None and line.price > rule.price_cap:
            covered = rule.price_cap  # ASSUMPTION-6: excess over the legal ceiling is out-of-pocket
            steps.append(f"Price above the legal ceiling {euros(rule.price_cap)}: covered capped")
        steps.append(f"100 % Santé: covered = {euros(covered)} [{clause.id}]")
    elif isinstance(clause.formula, PercentOfBrss):
        guarantee = cents(line.brss * clause.formula.percent / HUNDRED)
        pct = clause.formula.percent
        steps.append(f"Guarantee = {pct} % x {euros(line.brss)} = {euros(guarantee)} [{clause.id}]")
        covered = _covered_from_guarantee(guarantee, secu, line.price, table.includes_secu)
    else:
        return CalculationError(
            code="unsupported_formula",
            message=f"Formula {clause.formula.kind} is not supported for dental lines",
            line_id=line.id,
        )
    return _finish(line.id, line.price, secu, covered, clause, (rule.id,), steps)


def _covered_from_guarantee(
    guarantee: Decimal, secu: Decimal, price: Decimal, includes_secu: bool
) -> Decimal:
    """Sécu + insurer, never above the price."""
    total = guarantee if includes_secu else secu + guarantee
    return min(total, price)


# --- glasses ------------------------------------------------------------------------------

_BASKET_BY_CLASS = {"A": Basket.SANTE_100, "B": Basket.LIBRE}


def _glasses(
    line: GlassesLine, table: CoverageTable, rules: Sequence[Rule]
) -> LineResult | CalculationError:
    if line.frame.optical_class != line.lenses.optical_class:
        return CalculationError(
            code="mixed_optical_classes",
            message="Frame and lenses are of different classes (A/B): out of scope (ASSUMPTION-9)",
            line_id=line.id,
        )
    basket = _BASKET_BY_CLASS[line.frame.optical_class]
    frame_rule = _find_rule(rules, Category.OPTICAL, "frame", basket)
    lens_rule = _find_rule(rules, Category.OPTICAL, "lens", basket)
    if frame_rule is None or lens_rule is None:
        return CalculationError(
            code="no_rule", message=f"No optical Sécu rule for {basket}", line_id=line.id
        )
    act_type = f"glasses_{line.complexity}"
    clause = table.find(Category.OPTICAL, act_type, basket)
    if clause is None:
        return CalculationError(
            code="no_clause",
            message=f"No clause in {table.id} for {act_type} / {basket}",
            line_id=line.id,
        )

    steps: list[str] = []
    secu = ZERO
    for name, item, rule in (("frame", line.frame, frame_rule), ("lenses", line.lenses, lens_rule)):
        part = _item_secu(item, rule)
        steps.append(
            f"Sécu {name} = {euros(item.brss)} x {rule.rate_percent} % = {euros(part)} [{rule.id}]"
        )
        secu += part

    if isinstance(clause.formula, FullReimbursement):
        covered = line.price
        steps.append(f"100 % Santé: covered = {euros(covered)} [{clause.id}]")
    elif isinstance(clause.formula, FlatAmount):
        formula = clause.formula
        frame_cap = formula.frame_cap if formula.frame_cap is not None else formula.amount
        frame_covered = min(line.frame.price, frame_cap)
        lenses_covered = min(line.lenses.price, formula.amount - frame_covered)  # ASSUMPTION-5
        covered = frame_covered + lenses_covered
        if not table.includes_secu:
            covered = min(covered + secu, line.price)
        steps.append(
            f"Guarantee {euros(formula.amount)} (frame <= {euros(frame_cap)}): "
            f"frame {euros(frame_covered)} + lenses {euros(lenses_covered)} = {euros(covered)}"
            f" [{clause.id}]"
        )
    else:
        return CalculationError(
            code="unsupported_formula",
            message=f"Formula {clause.formula.kind} is not supported for glasses",
            line_id=line.id,
        )
    return _finish(line.id, line.price, secu, covered, clause, (frame_rule.id, lens_rule.id), steps)


def _item_secu(item: OpticalItem, rule: Rule) -> Decimal:
    return cents(item.brss * rule.rate_percent / HUNDRED)


# --- shared -------------------------------------------------------------------------------


def _finish(
    line_id: str,
    price: Decimal,
    secu: Decimal,
    covered: Decimal,
    clause: Clause,
    rule_ids: tuple[str, ...],
    steps: list[str],
) -> LineResult:
    """Insurer = covered - Sécu (never negative); out-of-pocket = price - Sécu - insurer."""
    secu = min(secu, price)
    insurer = cents(max(covered - secu, ZERO))
    out_of_pocket = cents(price - secu - insurer)
    steps.append(
        f"Insurer = {euros(insurer)}; out-of-pocket = {euros(price)} - {euros(secu)}"
        f" - {euros(insurer)} = {euros(out_of_pocket)}"
    )
    return LineResult(
        line_id=line_id,
        price=cents(price),
        secu=cents(secu),
        insurer=insurer,
        out_of_pocket=out_of_pocket,
        clause_id=clause.id,
        rule_ids=rule_ids,
        steps=tuple(steps),
    )
