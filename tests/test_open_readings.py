"""ADR 0003: which lines depend on a reading the coverage table leaves open."""

import pytest

from reste_a_charge.agent.session import golden_quote
from reste_a_charge.calculator import open_readings
from reste_a_charge.coverage import load_coverage_table

TABLE = load_coverage_table("mef26-base")


def test_free_price_crown_on_second_premolar_is_open() -> None:
    # Visible 300 % vs non-visible 250 % in the libre basket: the reading decides the amount.
    found = open_readings(golden_quote("D12"), TABLE)
    assert [(r.assumption_id, r.line_id) for r in found] == [("ASSUMPTION-1", "l1")]
    assert "tooth 15" in found[0].reason


@pytest.mark.parametrize(
    "case_id",
    [
        "D05",  # 2nd premolar, maîtrisé: 375 % visible or not, same money
        "D06",  # 2nd premolar, maîtrisé
        "D08",  # incisor: visible under every reading
        "D07",  # molar: non-visible under every reading
        "D01",  # 100 % Santé: fully reimbursed whatever the tooth
        "O03",  # glasses
    ],
)
def test_lines_where_the_reading_does_not_change_the_money_are_not_open(case_id: str) -> None:
    assert open_readings(golden_quote(case_id), TABLE) == []
