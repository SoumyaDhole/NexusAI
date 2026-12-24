import json
from datetime import UTC, date, timedelta
from decimal import Decimal
from pathlib import Path

from nexusai.domain.procurement import ProcurementRequest, Supplier, SupplierQuotation
from nexusai.synthetic import fixture_id, load_synthetic_procurement

DATA = Path(__file__).resolve().parents[1] / "data" / "synthetic"


def test_request_money_and_technical_requirements_survive_projection() -> None:
    fixtures = load_synthetic_procurement(DATA)
    raw_requests = json.loads(
        (DATA / "procurement_requests.json").read_text(encoding="utf-8")
    )
    assert len(fixtures.requests) == len(raw_requests) == 5
    for raw in raw_requests:
        request = fixtures.requests[raw["request_id"]]
        assert request.budget is not None
        assert request.budget.amount * 100 == raw["budget_minor"]
        assert request.budget.currency == raw["currency"]
        assert request.line_items[0].quantity == raw["quantity"]
        assert {item.name for item in request.line_items[0].requirements} == set(
            raw["equipment_requirements"]
        )
        assert (
            ProcurementRequest.model_validate_json(request.model_dump_json()) == request
        )

    monitor = fixtures.requests["REQ-IT-1004"].line_items[0]
    specs = {item.name: item.specification for item in monitor.requirements}
    assert json.loads(specs["ports"]) == ["HDMI", "DisplayPort", "USB-C"]
    assert specs["monitor_size_inches"] == "27"
    rugged = fixtures.requests["REQ-IT-1005"].line_items[0]
    assert any(
        item.name == "ruggedized" and item.specification == "true"
        for item in rugged.requirements
    )


def test_quote_links_amounts_dates_and_serialization() -> None:
    fixtures = load_synthetic_procurement(DATA)
    raw_quotes = json.loads((DATA / "quotations.json").read_text(encoding="utf-8"))
    assert fixtures == load_synthetic_procurement(DATA)
    assert len(fixtures.suppliers) == 6
    assert len(fixtures.quotations) == len(raw_quotes) == 12
    for raw in raw_quotes:
        quote = fixtures.quotations[raw["quotation_id"]]
        request = fixtures.requests[raw["request_id"]]
        supplier = fixtures.suppliers[raw["supplier_id"]]
        line = quote.line_items[0]
        assert (
            quote.request_id
            == request.request_id
            == fixture_id("request", raw["request_id"])
        )
        assert quote.supplier == supplier
        assert supplier.supplier_id == fixture_id("supplier", raw["supplier_id"])
        assert line.request_line_item_id == request.line_items[0].line_item_id
        assert line.quantity == request.line_items[0].quantity == raw["quantity"]
        assert request.budget is not None
        assert (
            line.unit_price.currency
            == quote.currency
            == request.budget.currency
            == "INR"
        )
        assert line.unit_price.amount * 100 == raw["unit_price_minor"]
        assert quote.quoted_at.date() == date.fromisoformat(raw["valid_from"])
        assert quote.quoted_at.tzinfo is UTC
        assert quote.valid_until is not None
        assert quote.valid_until.date() == date.fromisoformat(raw["valid_until"])
        assert line.delivery is not None
        assert line.delivery.earliest_at == quote.quoted_at + timedelta(
            days=raw["delivery_days"]
        )
        assert SupplierQuotation.model_validate_json(quote.model_dump_json()) == quote
        assert Supplier.model_validate_json(supplier.model_dump_json()) == supplier

    fractional = fixtures.quotations["QTN-2026-0009"].line_items[0]
    assert fractional.unit_price.amount == Decimal("365.00")


def test_evaluation_cases_reference_records_without_becoming_domain_outcomes() -> None:
    fixtures = load_synthetic_procurement(DATA)
    scenarios = json.loads(
        (DATA / "evaluation_scenarios.json").read_text(encoding="utf-8")
    )["scenarios"]
    assert len(scenarios) == 8
    assert sum(case["case_type"] == "negative" for case in scenarios) == 6
    for case in scenarios:
        request = fixtures.requests[case["request_id"]]
        for quote_id in case["quotation_ids"]:
            assert fixtures.quotations[quote_id].request_id == request.request_id

    expired = next(case for case in scenarios if case["label"] == "expired_quotation")
    quote = fixtures.quotations[expired["quotation_ids"][0]]
    assert quote.valid_until is not None
    assert quote.valid_until.date() < date.fromisoformat(expired["evaluation_date"])
