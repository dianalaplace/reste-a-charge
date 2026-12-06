from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from reste_a_charge.domain import (
    Basket,
    Category,
    Clause,
    CoverageTable,
    FlatAmount,
    PercentOfBrss,
    Rule,
)

VISIBLE_LIBRE = {
    "id": "mef26-base.dental.fixed-visible.libre",
    "category": "dental",
    "act_type": "crown_or_bridge_visible",
    "basket": "libre",
    "formula": {"kind": "percent_brss", "percent": "300"},
    "label_fr": "Prothèses dentaires fixes (couronnes et bridges): dents visibles — Panier libre",
    "source_page": 5,
}


def make_table(*clauses: dict[str, object]) -> CoverageTable:
    return CoverageTable.model_validate(
        {
            "id": "mef26-base",
            "name": "Alan MEF 2026 base",
            "year": 2026,
            "source_url": "https://example.org/table.pdf",
            "includes_secu": True,
            "clauses": list(clauses),
        }
    )


def test_clause_parses_formula_as_exact_decimal() -> None:
    clause = Clause.model_validate(VISIBLE_LIBRE)
    assert isinstance(clause.formula, PercentOfBrss)
    assert clause.formula.percent == Decimal("300")


def test_float_amounts_are_refused() -> None:
    bad = VISIBLE_LIBRE | {"formula": {"kind": "percent_brss", "percent": 300.0}}
    with pytest.raises(ValidationError, match="not float"):
        Clause.model_validate(bad)


def test_unknown_formula_kind_is_refused() -> None:
    bad = VISIBLE_LIBRE | {"formula": {"kind": "guess", "percent": "300"}}
    with pytest.raises(ValidationError):
        Clause.model_validate(bad)


def test_frame_cap_cannot_exceed_total() -> None:
    with pytest.raises(ValidationError, match="frame_cap"):
        FlatAmount(amount=Decimal("170"), frame_cap=Decimal("200"))


def test_find_returns_clause_or_none() -> None:
    table = make_table(VISIBLE_LIBRE)
    found = table.find(Category.DENTAL, "crown_or_bridge_visible", Basket.LIBRE)
    assert found is not None and found.id == VISIBLE_LIBRE["id"]
    assert table.find(Category.DENTAL, "crown_or_bridge_visible", Basket.MAITRISE) is None
    assert table.get("does-not-exist") is None


def test_duplicate_clause_keys_are_refused() -> None:
    twin = VISIBLE_LIBRE | {"id": "mef26-base.dental.other"}
    with pytest.raises(ValidationError, match="same"):
        make_table(VISIBLE_LIBRE, twin)


def test_rule_requires_source_and_valid_rate() -> None:
    rule = Rule.model_validate(
        {
            "id": "secu.dental.crown.ceramometal-front.100-sante",
            "category": "dental",
            "act_type": "crown_ceramometal_front",
            "basket": "100_sante",
            "label": "Couronne céramométallique, incisive/canine/1re prémolaire",
            "brss": "120.00",
            "rate_percent": "60",
            "price_cap": "515.00",
            "source_url": "https://www.ameli.fr/assure/remboursements",
            "source_title": "ameli — Prothèses dentaires",
            "effective_from": "2026-01-01",
        }
    )
    assert rule.effective_from == date(2026, 1, 1)
    with pytest.raises(ValidationError):
        Rule.model_validate(rule.model_dump() | {"source_url": "not a url"})
    with pytest.raises(ValidationError):
        Rule.model_validate(rule.model_dump() | {"rate_percent": "160"})
