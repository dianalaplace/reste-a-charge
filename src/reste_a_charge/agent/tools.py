"""The agent's tools: few parameters, no ids the model has to invent, errors as values."""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import Decimal

from reste_a_charge.agent.guard import euro_amounts
from reste_a_charge.calculator import CalculationError, Reimbursement, compute, open_readings
from reste_a_charge.domain import (
    CoverageTable,
    DentalLine,
    FlatAmount,
    FullReimbursement,
    GlassesLine,
    PercentOfBrss,
    Quote,
    Rule,
)
from reste_a_charge.llm import ToolSpec

JsonObject = dict[str, object]


@dataclass
class AgentContext:
    """Everything a conversation's tools can see and change."""

    quote: Quote
    table: CoverageTable
    rules: list[Rule]
    computations: list[Reimbursement] = field(default_factory=list)
    # Euro limits of the clauses applied, as returned with the computation; citable.
    clause_amounts: frozenset[Decimal] = frozenset()
    handoff_reason: str | None = None
    # Set when a computation cannot be given to the member; the loop enforces the handoff.
    required_handoff: str | None = None


@dataclass(frozen=True)
class ToolOutput:
    content: str
    is_error: bool = False


def _ok(payload: JsonObject) -> ToolOutput:
    return ToolOutput(json.dumps(payload, ensure_ascii=False, default=str))


def _error(code: str, message: str) -> ToolOutput:
    payload = {"error": code, "message": message, "next_step": "call handoff_to_human"}
    return ToolOutput(json.dumps(payload, ensure_ascii=False), is_error=True)


def read_quote(ctx: AgentContext, _: JsonObject) -> ToolOutput:
    lines: list[JsonObject] = []
    for line in ctx.quote.lines:
        if isinstance(line, DentalLine):
            lines.append(
                {
                    "line": describe_line(line),
                    "type": "dental",
                    "act": line.act_type,
                    "tooth": line.tooth,
                    "basket": line.basket.value,
                    "price": fr_euros(line.price),
                }
            )
        else:
            lines.append(
                {
                    "line": describe_line(line),
                    "type": "glasses",
                    "lens_complexity": line.complexity,
                    "frame_class": line.frame.optical_class,
                    "lens_class": line.lenses.optical_class,
                    "price": fr_euros(line.price),
                }
            )
    return _ok({"quote_id": ctx.quote.id, "coverage_table": ctx.table.name, "lines": lines})


def _describe(formula: PercentOfBrss | FlatAmount | FullReimbursement) -> str:
    if isinstance(formula, PercentOfBrss):
        return f"{formula.percent} % of the Sécu base (BRSS), Sécu part included"
    if isinstance(formula, FlatAmount):
        frame = (
            f", of which at most {formula.frame_cap} € for the frame" if formula.frame_cap else ""
        )
        return f"up to {formula.amount} € per equipment{frame}, Sécu part included"
    return "fully reimbursed (100 % Santé)"


def fr_euros(value: Decimal) -> str:
    """French money format, as the member reads it: 1 315,00 €."""
    whole, cents = f"{value:.2f}".split(".")
    groups = f"{int(whole):,}".replace(",", "\u00a0")
    return f"{groups},{cents} €"


def describe_line(line: DentalLine | GlassesLine) -> str:
    """How the member recognises a line (internal line ids are never shown to them)."""
    if isinstance(line, DentalLine):
        return f"couronne, dent {line.tooth}"
    return "lunettes (monture + 2 verres)"


def compute_reimbursement(ctx: AgentContext, _: JsonObject) -> ToolOutput:
    unclear = open_readings(ctx.quote, ctx.table)
    if unclear:
        # ADR 0003: an amount that depends on an unclear contract term is not shown at all,
        # so the model has no figure to give and the euro guard blocks any it invents.
        ctx.required_handoff = "contract_term_unclear"
        reasons = " ".join(r.reason for r in unclear)
        return _error(
            "contract_term_unclear",
            f"{reasons} Give no amount. Tell the member the contract wording must be checked "
            "by an advisor.",
        )
    result = compute(ctx.quote, ctx.table, ctx.rules)
    if isinstance(result, CalculationError):
        ctx.required_handoff = result.code
        return _error(result.code, result.message)
    already = bool(ctx.computations)
    ctx.computations.append(result)
    by_id = {line.id: line for line in ctx.quote.lines}
    lines: list[JsonObject] = []
    for line in result.lines:
        clause = ctx.table.get(line.clause_id)
        if clause:
            shown = f"{clause.label_fr} {_describe(clause.formula)}"
            ctx.clause_amounts = ctx.clause_amounts | frozenset(euro_amounts(shown))
        lines.append(
            {
                "line": describe_line(by_id[line.line_id]),
                "price": fr_euros(line.price),
                "secu": fr_euros(line.secu),
                "insurer": fr_euros(line.insurer),
                "out_of_pocket": fr_euros(line.out_of_pocket),
                "clause_id": line.clause_id,
                "clause_text_fr": clause.label_fr if clause else None,
                "clause_rule": _describe(clause.formula) if clause else None,
                "sources": {"clause_page": clause.source_page if clause else None},
                "steps": list(line.steps),
            }
        )
    totals = result.totals
    return _ok(
        {
            "lines": lines,
            "totals": {
                "price": fr_euros(totals.price),
                "secu": fr_euros(totals.secu),
                "insurer": fr_euros(totals.insurer),
                "out_of_pocket": fr_euros(totals.out_of_pocket),
            },
            "note": "Same result as before: the quote has not changed; no need to call again."
            if already
            else "Copy amounts exactly as written here.",
        }
    )


DOCUMENTS = {
    "dental": [
        "the signed devis (treatment plan, materials, fees, Sécu amount, basket of each act)",
        "the certificat de conformité given by the dentist when the crown is fitted",
    ],
    "glasses": [
        "the prescription (valid 5 years from age 16 to 42, 3 years over 42)",
        "the optician's standardised devis",
    ],
}


def check_documents(ctx: AgentContext, _: JsonObject) -> ToolOutput:
    kinds = sorted(
        {"dental" if isinstance(line, DentalLine) else "glasses" for line in ctx.quote.lines}
    )
    return _ok(
        {
            "documents": {kind: DOCUMENTS[kind] for kind in kinds},
            "source": "ameli.fr devis and lunettes pages (docs/DOMAIN.md S2, S3)",
            "caveat": "Documents the insurer asks for at claim time are not confirmed yet.",
        }
    )


def handoff_to_human(ctx: AgentContext, args: JsonObject) -> ToolOutput:
    reason = str(args.get("reason", "")).strip() or "unspecified"
    ctx.handoff_reason = reason
    return _ok({"status": "handed_off", "reason": reason})


@dataclass(frozen=True)
class Tool:
    spec: ToolSpec
    run: Callable[[AgentContext, JsonObject], ToolOutput]


_NO_ARGS: JsonObject = {"type": "object", "properties": {}}

TOOLS: dict[str, Tool] = {
    t.spec.name: t
    for t in (
        Tool(
            ToolSpec(
                name="read_quote",
                description="List the lines of the member's quote (acts, teeth, baskets, prices).",
                input_schema=_NO_ARGS,
            ),
            read_quote,
        ),
        Tool(
            ToolSpec(
                name="compute_reimbursement",
                description=(
                    "Compute, with deterministic code, the Sécu part, the insurer part and the "
                    "out-of-pocket for every line and in total, with the clause used. The only "
                    "allowed source of euro amounts."
                ),
                input_schema=_NO_ARGS,
            ),
            compute_reimbursement,
        ),
        Tool(
            ToolSpec(
                name="check_documents",
                description="List the supporting documents the member will need for this quote.",
                input_schema=_NO_ARGS,
            ),
            check_documents,
        ),
        Tool(
            ToolSpec(
                name="handoff_to_human",
                description="Hand the conversation to a human advisor. Use when you cannot answer "
                "from tool outputs.",
                input_schema={
                    "type": "object",
                    "properties": {"reason": {"type": "string", "description": "Why, in one line"}},
                    "required": ["reason"],
                },
            ),
            handoff_to_human,
        ),
    )
}


def run_tool(ctx: AgentContext, name: str, args: JsonObject) -> ToolOutput:
    tool = TOOLS.get(name)
    if tool is None:
        return _error("unknown_tool", f"No tool named {name!r}; available: {sorted(TOOLS)}")
    return tool.run(ctx, args)
