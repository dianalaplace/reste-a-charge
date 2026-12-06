"""Deterministic reimbursement engine. No LLM, Decimal only, every line cites its sources."""

from reste_a_charge.calculator.engine import (
    CalculationError,
    LineResult,
    Reimbursement,
    compute,
)

__all__ = ["CalculationError", "LineResult", "Reimbursement", "compute"]
