"""Hard rule check: every euro amount in an answer must come from compute_reimbursement.

Allowed: the money fields of each computation, and the limits written in the clause the
calculator applied (e.g. "450 € dont 50 € de monture"), which it returns with the result.
"""

import re
from decimal import Decimal, InvalidOperation

from reste_a_charge.calculator import Reimbursement

_SPACES = " \u00a0\u202f"  # space, no-break space, narrow no-break space
_NUMBER = r"\d{1,3}(?:[" + _SPACES + r"]\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?"
_EURO = re.compile(
    r"(?:(?P<a>" + _NUMBER + r")\s?(?:€|euros?\b|EUR\b))|(?:€\s?(?P<b>" + _NUMBER + r"))",
    re.IGNORECASE,
)


def euro_amounts(text: str) -> list[Decimal]:
    """All euro amounts written in `text`, normalised (1 315,00 € -> Decimal('1315.00'))."""
    amounts: list[Decimal] = []
    for match in _EURO.finditer(text):
        raw = match.group("a") or match.group("b") or ""
        cleaned = re.sub("[" + _SPACES + "]", "", raw).replace(",", ".")
        try:
            amounts.append(Decimal(cleaned).quantize(Decimal("0.01")))
        except InvalidOperation:
            continue
    return amounts


def allowed_amounts(computations: list[Reimbursement]) -> set[Decimal]:
    allowed: set[Decimal] = set()
    for result in computations:
        for line in result.lines:
            allowed |= {line.price, line.secu, line.insurer, line.out_of_pocket}
        t = result.totals
        allowed |= {t.price, t.secu, t.insurer, t.out_of_pocket}
    return allowed


def unsupported_amounts(
    text: str, computations: list[Reimbursement], cited: frozenset[Decimal] = frozenset()
) -> list[Decimal]:
    """Amounts in the answer that no compute_reimbursement output contains.

    `cited` holds the clause limits shown with the computation (see AgentContext).
    """
    allowed = allowed_amounts(computations) | cited
    return [a for a in euro_amounts(text) if a not in allowed]
