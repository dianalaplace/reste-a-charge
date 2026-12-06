"""Readings the coverage table leaves open, when they change the money (ADR 0003).

The calculator always computes with the documented assumption. This module says when that
assumption decides the amount for a given quote. The agent then hands off instead of
answering: an amount that depends on an unclear contract term is not given to the member.
"""

from pydantic import BaseModel, ConfigDict

from reste_a_charge.domain import Category, CoverageTable, DentalLine, Quote

SECOND_PREMOLAR = 5


class OpenReading(BaseModel):
    model_config = ConfigDict(frozen=True)
    assumption_id: str
    line_id: str
    reason: str


def open_readings(quote: Quote, table: CoverageTable) -> list[OpenReading]:
    """Every line whose amount depends on a reading the table does not settle."""
    found: list[OpenReading] = []
    for line in quote.lines:
        if isinstance(line, DentalLine) and _visibility_decides(line, table):
            found.append(
                OpenReading(
                    assumption_id="ASSUMPTION-1",
                    line_id=line.id,
                    reason=(
                        f"The coverage table does not define whether tooth {line.tooth} "
                        "(a second premolar) is a visible tooth, and the visible and "
                        "non-visible clauses pay differently in this basket."
                    ),
                )
            )
    return found


def _visibility_decides(line: DentalLine, table: CoverageTable) -> bool:
    """True for a crown on a second premolar when visible/non-visible clauses differ.

    Incisors, canines and first premolars are visible and molars are not under every common
    reading; only the second premolar is disputed (docs/OPEN_QUESTIONS.md, ASSUMPTION-1).
    """
    if line.act_type == "crown_temporary" or line.tooth % 10 != SECOND_PREMOLAR:
        return False
    visible = table.find(Category.DENTAL, "crown_or_bridge_visible", line.basket)
    non_visible = table.find(Category.DENTAL, "crown_or_bridge_non_visible", line.basket)
    if visible is None or non_visible is None:
        return False
    return visible.formula != non_visible.formula
