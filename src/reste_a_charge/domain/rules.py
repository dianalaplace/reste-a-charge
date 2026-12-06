"""Sécurité sociale rules: base (BRSS), rate and price ceiling for one act, with their source."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from reste_a_charge.domain.coverage import Basket, Category
from reste_a_charge.domain.money import Amount


class Rule(BaseModel):
    """One Sécu rule. Every rule carries where it comes from and since when it applies."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1)
    category: Category
    act_type: str = Field(min_length=1)
    basket: Basket
    label: str
    brss: Amount | None = Field(default=None, ge=0)
    """Fixed BRSS when the rule sets one; None = read it from the devis (ASSUMPTION-2)."""
    rate_percent: Amount = Field(ge=0, le=100)
    price_cap: Amount | None = Field(default=None, ge=0)
    source_url: HttpUrl
    source_title: str = Field(min_length=1)
    effective_from: date
    note: str | None = None
    """Caveats, e.g. which ASSUMPTION-n from docs/OPEN_QUESTIONS.md the rule relies on."""
