"""A devis (quote) as structured data: what the member will be charged, line by line."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from reste_a_charge.domain.coverage import Basket
from reste_a_charge.domain.money import Amount

GlassesComplexity = Literal["simple", "complex_single_vision", "complex_multifocal", "very_complex"]


class DentalLine(BaseModel):
    """One prosthetic act. `brss` is copied from the devis (ASSUMPTION-2)."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: Literal["dental"] = "dental"
    id: str = Field(min_length=1)
    act_type: str = Field(min_length=1)
    basket: Basket
    tooth: int = Field(ge=11, le=48, description="FDI tooth number, e.g. 11 = upper right incisor")
    price: Amount = Field(ge=0)
    brss: Amount = Field(ge=0)


class OpticalItem(BaseModel):
    """A frame, or both lenses together, with their class (A = 100 % Santé, B = free price)."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    optical_class: Literal["A", "B"]
    price: Amount = Field(ge=0)
    brss: Amount = Field(ge=0)


class GlassesLine(BaseModel):
    """One optical equipment: a frame and two lenses of the same complexity."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: Literal["glasses"] = "glasses"
    id: str = Field(min_length=1)
    complexity: GlassesComplexity
    frame: OpticalItem
    lenses: OpticalItem

    @property
    def price(self) -> Amount:
        return self.frame.price + self.lenses.price


QuoteLine = Annotated[DentalLine | GlassesLine, Field(discriminator="kind")]


class Quote(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str = Field(min_length=1)
    lines: tuple[QuoteLine, ...] = Field(min_length=1)
