from enum import StrEnum
from fractions import Fraction
from typing import Annotated, Self
from uuid import UUID

from pydantic import AwareDatetime, Field, model_validator

from nexusai.domain.common import DomainModel, Money, Text
from nexusai.domain.procurement import QuotedLineItem


class PurchaseOrderProposal(DomainModel):
    proposal_id: UUID
    request_id: UUID
    quotation_id: UUID
    supplier_id: UUID
    created_at: AwareDatetime
    line_items: Annotated[tuple[QuotedLineItem, ...], Field(min_length=1)]
    subtotal: Money

    @model_validator(mode="after")
    def check_subtotal(self) -> Self:
        if any(
            item.unit_price.currency != self.subtotal.currency
            for item in self.line_items
        ):
            raise ValueError("Purchase proposal prices must use the subtotal currency")
        expected = sum(
            Fraction(item.unit_price.amount) * item.quantity for item in self.line_items
        )
        if self.subtotal.amount != expected:
            raise ValueError("Subtotal must equal the sum of extended line prices")
        return self


class ApprovalStatus(StrEnum):
    NOT_REQUESTED = "not_requested"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class ApprovalOutcome(StrEnum):
    APPROVED = "approved"
    REJECTED = "rejected"


class ApprovalRequest(DomainModel):
    approval_request_id: UUID
    proposal_id: UUID
    requested_at: AwareDatetime
    expires_at: AwareDatetime

    @model_validator(mode="after")
    def check_expiry(self) -> Self:
        if self.expires_at <= self.requested_at:
            raise ValueError("Approval expiry must follow the request time")
        return self


class ApprovalDecision(DomainModel):
    decision_id: UUID
    approval_request_id: UUID
    approver_id: UUID
    outcome: ApprovalOutcome
    decided_at: AwareDatetime
    reason: Text | None = None


class ExecutionStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ExecutionReceipt(DomainModel):
    receipt_id: UUID
    reference: Text
    recorded_at: AwareDatetime


class ExecutionResult(DomainModel):
    execution_id: UUID
    proposal_id: UUID
    approval_decision_id: UUID
    idempotency_key: Text
    status: ExecutionStatus
    completed_at: AwareDatetime
    receipt: ExecutionReceipt | None = None
    error: Text | None = None

    @model_validator(mode="after")
    def check_outcome_details(self) -> Self:
        if self.status == ExecutionStatus.SUCCEEDED:
            if self.receipt is None or self.error is not None:
                raise ValueError("Successful execution requires a receipt and no error")
        elif self.error is None or self.receipt is not None:
            raise ValueError("Failed execution requires an error and no receipt")
        return self
