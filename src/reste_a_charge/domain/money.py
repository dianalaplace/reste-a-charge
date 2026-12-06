"""Exact decimal amounts. Floats are refused at the boundary so no cent is ever lost."""

from decimal import Decimal
from typing import Annotated

from pydantic import BeforeValidator


def _reject_float(value: object) -> object:
    if isinstance(value, float):
        raise ValueError("amounts must be strings or Decimal, not float (e.g. '120.00')")
    return value


Amount = Annotated[Decimal, BeforeValidator(_reject_float)]
"""Money (euros) or a percentage, always exact. Write it as a string in JSON: "120.00"."""
