"""The committed data files must load and match what the source PDF says."""

from decimal import Decimal

from reste_a_charge.coverage import load_coverage_table, load_rules
from reste_a_charge.domain import Basket, Category, FlatAmount, FullReimbursement, PercentOfBrss


def test_base_table_loads_with_expected_scope() -> None:
    table = load_coverage_table("mef26-base")
    assert table.includes_secu is True
    assert len(table.clauses) == 17
    assert all(c.source_page in (4, 5) for c in table.clauses)


def test_spot_check_against_pdf() -> None:
    table = load_coverage_table("mef26-base")
    visible = table.find(Category.DENTAL, "crown_or_bridge_visible", Basket.LIBRE)
    assert visible is not None and visible.formula == PercentOfBrss(percent=Decimal("300"))
    simple = table.find(Category.OPTICAL, "glasses_simple", Basket.LIBRE)
    assert simple is not None and isinstance(simple.formula, FlatAmount)
    assert simple.formula.amount == Decimal("170.00")
    assert simple.formula.frame_cap == Decimal("50.00")
    sante = table.find(Category.OPTICAL, "glasses_simple", Basket.SANTE_100)
    assert sante is not None and isinstance(sante.formula, FullReimbursement)


def test_rules_load_with_expected_bases() -> None:
    rules = load_rules()
    assert len(rules) == 14
    dental = [r for r in rules if r.category == Category.DENTAL and r.brss is not None]
    assert {r.brss for r in dental} == {Decimal("120.00"), Decimal("10.00")}
    assert all(r.rate_percent == Decimal("60") for r in rules)
