from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Currency = Annotated[str, StringConstraints(pattern=r"^[A-Z]{3}$")]
Amount = Annotated[
    Decimal, Field(ge=0, max_digits=24, decimal_places=8, allow_inf_nan=False)
]
Quantity = Annotated[int, Field(strict=True, gt=0)]


class DomainModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Money(DomainModel):
    amount: Amount
    currency: Currency


class EvidenceReference(DomainModel):
    evidence_id: UUID
    source: Text
    locator: Text | None = None
    description: Text | None = None
