"""Every golden case must match to the cent (hard gate, docs/EVALUATION.md)."""

import json
from decimal import Decimal
from typing import Any

import pytest

from reste_a_charge.calculator import CalculationError, Reimbursement, compute
from reste_a_charge.coverage import DATA_DIR, load_coverage_table, load_rules
from reste_a_charge.domain import Quote

CASES: list[dict[str, Any]] = json.loads((DATA_DIR / "golden" / "cases.json").read_text("utf-8"))


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_golden_case(case: dict[str, Any]) -> None:
    result = compute(
        Quote.model_validate(case["quote"]), load_coverage_table(case["table_id"]), load_rules()
    )
    if "expected_error" in case:
        assert isinstance(result, CalculationError)
        assert result.code == case["expected_error"]
        return
    assert isinstance(result, Reimbursement), result
    for got, want in zip(result.lines, case["expected"]["lines"], strict=True):
        assert got.line_id == want["line_id"]
        assert got.secu == Decimal(want["secu"])
        assert got.insurer == Decimal(want["insurer"])
        assert got.out_of_pocket == Decimal(want["out_of_pocket"])
        assert got.clause_id == want["clause_id"]
        assert list(got.rule_ids) == want["rule_ids"]
    totals = case["expected"]["totals"]
    assert result.totals.price == Decimal(totals["price"])
    assert result.totals.secu == Decimal(totals["secu"])
    assert result.totals.insurer == Decimal(totals["insurer"])
    assert result.totals.out_of_pocket == Decimal(totals["out_of_pocket"])


def test_every_cited_clause_exists() -> None:
    table = load_coverage_table("mef26-base")
    rule_ids = {r.id for r in load_rules()}
    for case in CASES:
        for line in case.get("expected", {}).get("lines", []):
            assert table.get(line["clause_id"]) is not None, line["clause_id"]
            assert set(line["rule_ids"]) <= rule_ids
