from datetime import UTC, datetime
from enum import StrEnum
from typing import NotRequired, TypedDict
from uuid import UUID, uuid4

from pydantic import AwareDatetime

from nexusai.domain.common import DomainModel, EvidenceReference, Text
from nexusai.domain.procurement import (
    PolicyValidationResult,
    ProcurementRequest,
    SupplierComparisonResult,
    SupplierQuotation,
)
from nexusai.domain.purchasing import (
    ApprovalDecision,
    ApprovalRequest,
    ApprovalStatus,
    ExecutionResult,
    PurchaseOrderProposal,
)


class WorkflowStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_FOR_APPROVAL = "waiting_for_approval"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingStage(StrEnum):
    REQUEST_VALIDATION = "request_validation"
    SUPPLIER_RESEARCH = "supplier_research"
    QUOTATION_COMPARISON = "quotation_comparison"
    POLICY_VALIDATION = "policy_validation"
    PURCHASE_PROPOSAL = "purchase_proposal"
    HUMAN_APPROVAL = "human_approval"
    EXECUTION = "execution"


class WorkflowError(DomainModel):
    stage: ProcessingStage
    code: Text
    message: Text
    retryable: bool = False


class ExecutionMetadata(DomainModel):
    created_at: AwareDatetime
    correlation_id: UUID | None = None


class ProcurementWorkflowState(TypedDict):
    """Graph state. Collection updates replace the corresponding state value."""

    run_id: UUID
    request: ProcurementRequest
    status: WorkflowStatus
    stage: ProcessingStage
    approval_status: ApprovalStatus
    metadata: ExecutionMetadata
    quotations: list[SupplierQuotation]
    evidence: list[EvidenceReference]
    errors: list[WorkflowError]
    comparison: NotRequired[SupplierComparisonResult]
    policy_validation: NotRequired[PolicyValidationResult]
    purchase_order_proposal: NotRequired[PurchaseOrderProposal]
    approval_request: NotRequired[ApprovalRequest]
    approval_decision: NotRequired[ApprovalDecision]
    execution_result: NotRequired[ExecutionResult]


def initialize_procurement_state(
    request: ProcurementRequest,
    *,
    run_id: UUID | None = None,
    correlation_id: UUID | None = None,
) -> ProcurementWorkflowState:
    return ProcurementWorkflowState(
        run_id=run_id if run_id is not None else uuid4(),
        request=request,
        status=WorkflowStatus.PENDING,
        stage=ProcessingStage.REQUEST_VALIDATION,
        approval_status=ApprovalStatus.NOT_REQUESTED,
        metadata=ExecutionMetadata(
            created_at=datetime.now(UTC), correlation_id=correlation_id
        ),
        quotations=[],
        evidence=[],
        errors=[],
    )
