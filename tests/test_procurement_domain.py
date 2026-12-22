from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from pydantic import TypeAdapter, ValidationError

from nexusai.domain.common import EvidenceReference, Money
from nexusai.domain.procurement import (
    EquipmentLineItem,
    ProcurementRequest,
    QuotedLineItem,
)
from nexusai.domain.purchasing import ExecutionResult, PurchaseOrderProposal
from nexusai.orchestration.state import (
    ProcurementWorkflowState,
    WorkflowStatus,
    initialize_procurement_state,
)

ID = UUID(int=1)
NOW = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize("quantity", [0, -1, True, 1.5])
def test_equipment_requires_positive_integer_quantity(quantity: object) -> None:
    with pytest.raises(ValidationError, match="quantity"):
        EquipmentLineItem.model_validate(
            {"line_item_id": ID, "equipment": "Laptop", "quantity": quantity}
        )


@pytest.mark.parametrize("amount", ["-0.01", "NaN", "Infinity"])
def test_money_rejects_invalid_amounts(amount: str) -> None:
    with pytest.raises(ValidationError, match="amount"):
        Money.model_validate({"amount": amount, "currency": "USD"})


def test_request_requires_timezone() -> None:
    item = EquipmentLineItem(line_item_id=ID, equipment="Laptop", quantity=1)
    with pytest.raises(ValidationError, match="timezone"):
        ProcurementRequest(
            request_id=ID,
            requester_id=ID,
            purpose="Refresh",
            submitted_at=NOW.replace(tzinfo=None),
            line_items=(item,),
        )


def test_proposal_checks_decimal_subtotal() -> None:
    price = Money(amount=Decimal("0.10"), currency="USD")
    line = QuotedLineItem(
        request_line_item_id=ID,
        offered_equipment="Laptop",
        quantity=3,
        unit_price=price,
    )
    fields = {
        "proposal_id": ID,
        "request_id": ID,
        "quotation_id": ID,
        "supplier_id": ID,
        "created_at": NOW,
        "line_items": [line],
    }
    proposal = PurchaseOrderProposal.model_validate(
        fields | {"subtotal": {"amount": "0.30", "currency": "USD"}}
    )
    assert proposal.subtotal.amount == Decimal("0.30")
    with pytest.raises(ValidationError, match="Subtotal must equal"):
        PurchaseOrderProposal.model_validate(fields | {"subtotal": price})


@pytest.mark.parametrize("status", ["succeeded", "unexpected"])
def test_execution_rejects_missing_receipt_or_unknown_status(status: str) -> None:
    with pytest.raises(ValidationError):
        ExecutionResult.model_validate(
            {
                "execution_id": ID,
                "proposal_id": ID,
                "approval_decision_id": ID,
                "idempotency_key": "operation",
                "status": status,
                "completed_at": NOW,
            }
        )


def test_workflow_state_isolated_and_round_trips() -> None:
    request = ProcurementRequest(
        request_id=ID,
        requester_id=ID,
        purpose="Refresh",
        submitted_at=NOW,
        line_items=(
            EquipmentLineItem(line_item_id=ID, equipment="Laptop", quantity=1),
        ),
        budget=Money(amount=Decimal("123.45"), currency="USD"),
    )
    first = initialize_procurement_state(request, run_id=ID)
    second = initialize_procurement_state(request)
    for key in ("quotations", "evidence", "errors"):
        assert first[key] is not second[key]
    first["evidence"].append(EvidenceReference(evidence_id=ID, source="Supplier quote"))
    assert second["evidence"] == []
    assert first["status"] is WorkflowStatus.PENDING
    assert "approval_decision" not in first
    assert "execution_result" not in first

    adapter = TypeAdapter(ProcurementWorkflowState)
    assert adapter.validate_json(adapter.dump_json(first)) == first
