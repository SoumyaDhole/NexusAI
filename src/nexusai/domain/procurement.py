from enum import StrEnum
from typing import Annotated, Self
from uuid import UUID

from pydantic import AwareDatetime, Field, model_validator

from nexusai.domain.common import Currency, DomainModel, Money, Quantity, Text


class TechnicalRequirement(DomainModel):
    name: Text
    specification: Text
    mandatory: bool = True


class EquipmentLineItem(DomainModel):
    line_item_id: UUID
    equipment: Text
    quantity: Quantity
    requirements: tuple[TechnicalRequirement, ...] = ()


class ProcurementRequest(DomainModel):
    request_id: UUID
    requester_id: UUID
    purpose: Text
    submitted_at: AwareDatetime
    line_items: Annotated[tuple[EquipmentLineItem, ...], Field(min_length=1)]
    budget: Money | None = None

    @model_validator(mode="after")
    def check_unique_line_items(self) -> Self:
        if len({item.line_item_id for item in self.line_items}) != len(self.line_items):
            raise ValueError("Request line item IDs must be unique")
        return self


class Supplier(DomainModel):
    supplier_id: UUID
    name: Text


class DeliveryEstimate(DomainModel):
    earliest_at: AwareDatetime
    latest_at: AwareDatetime

    @model_validator(mode="after")
    def check_delivery_window(self) -> Self:
        if self.latest_at < self.earliest_at:
            raise ValueError("Latest delivery must be on or after earliest delivery")
        return self


class QuotedLineItem(DomainModel):
    request_line_item_id: UUID
    offered_equipment: Text
    quantity: Quantity
    unit_price: Money
    delivery: DeliveryEstimate | None = None


class SupplierQuotation(DomainModel):
    quotation_id: UUID
    request_id: UUID
    supplier: Supplier
    quoted_at: AwareDatetime
    valid_until: AwareDatetime | None = None
    currency: Currency
    line_items: Annotated[tuple[QuotedLineItem, ...], Field(min_length=1)]

    @model_validator(mode="after")
    def check_quote_consistency(self) -> Self:
        if self.valid_until is not None and self.valid_until < self.quoted_at:
            raise ValueError("Quotation expiry must be on or after the quotation time")
        if any(item.unit_price.currency != self.currency for item in self.line_items):
            raise ValueError("Quoted prices must use the quotation currency")
        return self


class ComplianceStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    NEEDS_REVIEW = "needs_review"


class ComplianceFinding(DomainModel):
    rule_id: Text
    status: ComplianceStatus
    explanation: Text
    evidence_ids: tuple[UUID, ...] = ()


class PolicyValidationResult(DomainModel):
    request_id: UUID
    evaluated_at: AwareDatetime
    findings: Annotated[tuple[ComplianceFinding, ...], Field(min_length=1)]

    @property
    def status(self) -> ComplianceStatus:
        statuses = {finding.status for finding in self.findings}
        if ComplianceStatus.FAIL in statuses:
            return ComplianceStatus.FAIL
        if ComplianceStatus.NEEDS_REVIEW in statuses:
            return ComplianceStatus.NEEDS_REVIEW
        return ComplianceStatus.PASS


class SupplierComparisonResult(DomainModel):
    request_id: UUID
    quotation_ids: Annotated[tuple[UUID, ...], Field(min_length=1)]
    recommended_quotation_id: UUID | None = None
    analysis: Text
    evidence_ids: tuple[UUID, ...] = ()

    @model_validator(mode="after")
    def check_recommendation(self) -> Self:
        recommendation = self.recommended_quotation_id
        if recommendation is not None and recommendation not in self.quotation_ids:
            raise ValueError("The recommended quotation must be part of the comparison")
        return self
