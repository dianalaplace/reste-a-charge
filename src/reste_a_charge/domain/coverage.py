"""Coverage tables (tableaux de garanties): clauses with a typed formula and a source page."""

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from reste_a_charge.domain.money import Amount


class Category(StrEnum):
    DENTAL = "dental"
    OPTICAL = "optical"


class Basket(StrEnum):
    """Dental 'panier' or optical class. 100 % Santé = no out-of-pocket by law."""

    SANTE_100 = "100_sante"
    MAITRISE = "maitrise"
    LIBRE = "libre"


class PercentOfBrss(BaseModel):
    """Total paid (Sécu + insurer when the table includes Sécu) = percent x BRSS."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: Literal["percent_brss"] = "percent_brss"
    percent: Amount = Field(gt=0)


class FlatAmount(BaseModel):
    """A euro ceiling, optionally with a sub-ceiling for the frame and a renewal period."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: Literal["flat_amount"] = "flat_amount"
    amount: Amount = Field(gt=0)
    frame_cap: Amount | None = Field(default=None, gt=0)
    period_years: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def _frame_cap_within_amount(self) -> "FlatAmount":
        if self.frame_cap is not None and self.frame_cap > self.amount:
            raise ValueError("frame_cap cannot exceed amount")
        return self


class FullReimbursement(BaseModel):
    """'Entièrement remboursé': the 100 % Santé baskets, out-of-pocket is zero."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: Literal["full"] = "full"


Formula = Annotated[PercentOfBrss | FlatAmount | FullReimbursement, Field(discriminator="kind")]


class Clause(BaseModel):
    """One line of a coverage table, citable by id, checkable against the PDF page."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]*$")
    category: Category
    act_type: str = Field(min_length=1)
    basket: Basket
    formula: Formula
    label_fr: str = Field(min_length=1)
    source_page: int = Field(gt=0)


class CoverageTable(BaseModel):
    """A whole tableau de garanties. Lookup is exact: no clause found means hand off."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1)
    name: str
    year: int
    source_url: HttpUrl
    includes_secu: bool
    clauses: tuple[Clause, ...]

    @model_validator(mode="after")
    def _unique_clauses(self) -> "CoverageTable":
        ids = [c.id for c in self.clauses]
        if len(ids) != len(set(ids)):
            raise ValueError("clause ids must be unique")
        keys = [(c.category, c.act_type, c.basket) for c in self.clauses]
        if len(keys) != len(set(keys)):
            raise ValueError("two clauses match the same (category, act_type, basket)")
        return self

    def find(self, category: Category, act_type: str, basket: Basket) -> Clause | None:
        """The clause for this act and basket, or None (the agent must then hand off)."""
        for clause in self.clauses:
            if (clause.category, clause.act_type, clause.basket) == (category, act_type, basket):
                return clause
        return None

    def get(self, clause_id: str) -> Clause | None:
        """The clause with this id, or None. Used to validate citations."""
        return next((c for c in self.clauses if c.id == clause_id), None)
