"""Load the repository's canonical synthetic records into domain models."""

import json
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal
from uuid import NAMESPACE_URL, UUID, uuid5

from nexusai.domain.common import Money
from nexusai.domain.procurement import (
    DeliveryEstimate,
    EquipmentLineItem,
    ProcurementRequest,
    QuotedLineItem,
    Supplier,
    SupplierQuotation,
    TechnicalRequirement,
)

FixtureKind = Literal["request", "requester", "line-item", "supplier", "quotation"]
_SYNTHETIC_SUBMITTED_AT = datetime(2025, 1, 1, tzinfo=UTC)


def fixture_id(kind: FixtureKind, source_id: str) -> UUID:
    return uuid5(
        NAMESPACE_URL,
        f"https://github.com/SoumyaDhole/NexusAI/data/synthetic/{kind}/{source_id}",
    )


@dataclass(frozen=True)
class SyntheticProcurement:
    requests: dict[str, ProcurementRequest]
    suppliers: dict[str, Supplier]
    quotations: dict[str, SupplierQuotation]


def _records(
    directory: Path, filename: str, id_field: str
) -> dict[str, dict[str, Any]]:
    records = json.loads(
        (directory / filename).read_text(encoding="utf-8"), parse_float=Decimal
    )
    indexed = {}
    for record in records:
        source_id = record[id_field]
        if source_id in indexed:
            raise ValueError(f"Duplicate {id_field} in {filename}: {source_id}")
        indexed[source_id] = record
    return indexed


def _inr(minor: int, currency: str) -> Money:
    if currency != "INR" or type(minor) is not int or minor < 0:
        raise ValueError("Expected an INR amount in nonnegative integer paise")
    rupees, paise = divmod(minor, 100)
    return Money(amount=Decimal(f"{rupees}.{paise:02d}"), currency=currency)


def _request(source_id: str, record: dict[str, Any]) -> ProcurementRequest:
    return ProcurementRequest(
        request_id=fixture_id("request", source_id),
        requester_id=fixture_id("requester", record["department"]),
        purpose=record["business_context"],
        submitted_at=_SYNTHETIC_SUBMITTED_AT,
        budget=_inr(record["budget_minor"], record["currency"]),
        line_items=(
            EquipmentLineItem(
                line_item_id=fixture_id("line-item", source_id),
                equipment=record["title"],
                quantity=record["quantity"],
                requirements=tuple(
                    TechnicalRequirement(
                        name=name,
                        specification=json.dumps(value, ensure_ascii=False)
                        if isinstance(value, (bool, list))
                        else str(value),
                    )
                    for name, value in record["equipment_requirements"].items()
                ),
            ),
        ),
    )


def _quotation(
    source_id: str,
    record: dict[str, Any],
    request: ProcurementRequest,
    supplier: Supplier,
) -> SupplierQuotation:
    requested_line = request.line_items[0]
    if record["quantity"] != requested_line.quantity:
        raise ValueError(
            f"Quotation {source_id} quantity differs from its fixture request"
        )
    quoted_at = datetime.combine(
        date.fromisoformat(record["valid_from"]), time.min, UTC
    )
    valid_until = datetime.combine(
        date.fromisoformat(record["valid_until"]), time.max, UTC
    )
    delivery_at = quoted_at + timedelta(days=record["delivery_days"])
    return SupplierQuotation(
        quotation_id=fixture_id("quotation", source_id),
        request_id=request.request_id,
        supplier=supplier,
        quoted_at=quoted_at,
        valid_until=valid_until,
        currency=record["currency"],
        line_items=(
            QuotedLineItem(
                request_line_item_id=requested_line.line_item_id,
                offered_equipment=record["product_name"],
                quantity=record["quantity"],
                unit_price=_inr(record["unit_price_minor"], record["currency"]),
                delivery=DeliveryEstimate(
                    earliest_at=delivery_at, latest_at=delivery_at
                ),
            ),
        ),
    )


def load_synthetic_procurement(directory: Path) -> SyntheticProcurement:
    """Load canonical records, leaving policy and evaluation inputs separate."""
    requests = {
        key: _request(key, row)
        for key, row in _records(
            directory, "procurement_requests.json", "request_id"
        ).items()
    }
    suppliers = {
        key: Supplier(supplier_id=fixture_id("supplier", key), name=row["name"])
        for key, row in _records(directory, "suppliers.json", "supplier_id").items()
    }
    quotations = {}
    for key, row in _records(directory, "quotations.json", "quotation_id").items():
        try:
            request = requests[row["request_id"]]
            supplier = suppliers[row["supplier_id"]]
        except KeyError as exc:
            raise ValueError(
                f"Quotation {key} has an unknown request or supplier reference"
            ) from exc
        quotations[key] = _quotation(key, row, request, supplier)
    return SyntheticProcurement(
        requests=requests, suppliers=suppliers, quotations=quotations
    )
