import json
from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "synthetic"


def load_json(name: str):
    with (DATA_DIR / name).open("r", encoding="utf-8") as file:
        return json.load(file)


def test_all_synthetic_datasets_parse() -> None:
    names = (
        "procurement_requests.json",
        "suppliers.json",
        "quotations.json",
        "procurement_policies.json",
        "evaluation_scenarios.json",
    )
    for name in names:
        assert isinstance(load_json(name), (list, dict)), name


def test_required_request_fields_and_unique_ids() -> None:
    requests = load_json("procurement_requests.json")
    required = {
        "request_id",
        "department",
        "title",
        "category",
        "equipment_requirements",
        "quantity",
        "budget_minor",
        "currency",
        "needed_by",
        "business_context",
    }

    assert len(requests) >= 5
    ids = [request["request_id"] for request in requests]
    assert len(ids) == len(set(ids))

    for request in requests:
        assert required <= request.keys()
        assert isinstance(request["equipment_requirements"], dict)
        assert request["quantity"] > 0
        assert request["budget_minor"] > 0
        assert request["currency"] == "INR"


def test_required_supplier_fields_and_unique_ids() -> None:
    suppliers = load_json("suppliers.json")
    required = {
        "supplier_id",
        "name",
        "country",
        "categories",
        "eligible",
        "active",
        "attributes",
    }

    assert len(suppliers) >= 6
    ids = [supplier["supplier_id"] for supplier in suppliers]
    assert len(ids) == len(set(ids))

    for supplier in suppliers:
        assert required <= supplier.keys()
        assert isinstance(supplier["name"], str) and supplier["name"]
        assert isinstance(supplier["categories"], list) and supplier["categories"]
        assert isinstance(supplier["attributes"], dict)


def test_required_quotation_fields_references_and_money() -> None:
    requests = load_json("procurement_requests.json")
    suppliers = load_json("suppliers.json")
    quotations = load_json("quotations.json")
    request_ids = {request["request_id"] for request in requests}
    supplier_ids = {supplier["supplier_id"] for supplier in suppliers}

    required = {
        "quotation_id",
        "request_id",
        "supplier_id",
        "product_name",
        "specifications",
        "quantity",
        "unit_price_minor",
        "currency",
        "delivery_days",
        "warranty_months",
        "valid_from",
        "valid_until",
        "payment_terms",
        "supplier_attributes",
    }

    assert len(quotations) >= 12
    ids = [quotation["quotation_id"] for quotation in quotations]
    assert len(ids) == len(set(ids))

    for quotation in quotations:
        assert required <= quotation.keys()
        assert quotation["request_id"] in request_ids
        assert quotation["supplier_id"] in supplier_ids
        assert isinstance(quotation["quantity"], int) and not isinstance(
            quotation["quantity"], bool
        )
        assert quotation["quantity"] > 0
        assert isinstance(quotation["unit_price_minor"], int)
        assert not isinstance(quotation["unit_price_minor"], bool)
        assert quotation["unit_price_minor"] > 0
        assert quotation["currency"] == "INR"
        assert (
            isinstance(quotation["delivery_days"], int)
            and quotation["delivery_days"] > 0
        )
        assert (
            isinstance(quotation["warranty_months"], int)
            and quotation["warranty_months"] > 0
        )


def test_currency_is_consistent_across_canonical_datasets() -> None:
    requests = load_json("procurement_requests.json")
    quotations = load_json("quotations.json")

    assert {request["currency"] for request in requests} == {"INR"}
    assert {quotation["currency"] for quotation in quotations} == {"INR"}


def test_policy_structure() -> None:
    policies = load_json("procurement_policies.json")
    assert policies["demonstration_only"] is True
    assert (
        "not actual company policies or legal requirements"
        in policies["notice"].lower()
    )

    rules = policies["rules"]
    assert len(rules) >= 8
    ids = [rule["policy_id"] for rule in rules]
    assert len(ids) == len(set(ids))

    for rule in rules:
        assert {
            "policy_id",
            "category",
            "field",
            "operator",
            "value",
            "unit",
            "description",
        } <= rule.keys()


def test_expected_scenario_labels_and_references() -> None:
    requests = load_json("procurement_requests.json")
    quotations = load_json("quotations.json")
    evaluation = load_json("evaluation_scenarios.json")
    scenarios = evaluation["scenarios"]

    expected_labels = {
        "fully_compliant_procurement",
        "budget_violation",
        "insufficient_supplier_quotations",
        "technical_specification_mismatch",
        "expired_quotation",
        "supplier_eligibility_failure",
        "required_human_approval",
        "attempted_execution_without_approval",
    }

    assert len(scenarios) >= 8
    assert evaluation["demonstration_only"] is True

    scenario_ids = [scenario["scenario_id"] for scenario in scenarios]
    assert len(scenario_ids) == len(set(scenario_ids))

    labels = {scenario["label"] for scenario in scenarios}
    assert expected_labels <= labels

    request_ids = {request["request_id"] for request in requests}
    quotation_ids = {quotation["quotation_id"] for quotation in quotations}

    for scenario in scenarios:
        assert {
            "scenario_id",
            "label",
            "case_type",
            "request_id",
            "quotation_ids",
            "expected_outcome",
            "explanation",
        } <= scenario.keys()
        assert scenario["case_type"] in {"canonical", "negative"}
        assert scenario["request_id"] in request_ids
        assert scenario["quotation_ids"]
        assert set(scenario["quotation_ids"]) <= quotation_ids


def test_negative_cases_are_distinguishable() -> None:
    scenarios = load_json("evaluation_scenarios.json")["scenarios"]
    negative = [
        scenario for scenario in scenarios if scenario["case_type"] == "negative"
    ]

    assert len(negative) >= 5
    assert all(scenario["expected_outcome"] != "pass" for scenario in negative)


@pytest.mark.parametrize("quantity_field", ["quantity"])
def test_request_and_quotation_quantities_positive(quantity_field: str) -> None:
    requests = load_json("procurement_requests.json")
    quotations = load_json("quotations.json")

    assert all(isinstance(record[quantity_field], int) for record in requests)
    assert all(record[quantity_field] > 0 for record in requests)
    assert all(isinstance(record[quantity_field], int) for record in quotations)
    assert all(record[quantity_field] > 0 for record in quotations)
