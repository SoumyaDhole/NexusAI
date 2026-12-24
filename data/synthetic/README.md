# Synthetic Procurement Data

## Purpose

These files provide fictional, deterministic procurement fixtures for developing and evaluating NexusAI procurement agents. The data supports supplier comparison, policy checks, human-approval workflows, guardrail testing, and regression tests. It is not based on real commercial quotations or actual company policies.

## Files

- `procurement_requests.json`: IT equipment requests and their department, quantity, budget, and technical requirements.
- `suppliers.json`: Fictional suppliers, categories, eligibility, and attributes.
- `quotations.json`: Supplier proposals linked to requests and suppliers.
- `procurement_policies.json`: Demonstration-only machine-readable rules.
- `evaluation_scenarios.json`: Labeled positive and negative agent evaluation cases.

## Field definitions

### Procurement requests

- `request_id`: Stable request identifier.
- `department`: Requesting department.
- `title` and `category`: Human-readable name and equipment category.
- `equipment_requirements`: Structured requested specifications.
- `quantity`: Requested number of units.
- `budget_minor`: Maximum budget in integer INR minor units.
- `currency`: ISO-like three-letter currency code.
- `needed_by`: ISO 8601 date.
- `business_context`: Concise procurement purpose.

### Suppliers

- `supplier_id`: Stable supplier identifier.
- `name`: Entirely fictional supplier name.
- `country`: Supplier country label.
- `categories`: Product categories the supplier serves.
- `eligible` and `active`: Eligibility and active-vendor flags.
- `attributes`: Additional supplier metadata.

### Quotations

- `quotation_id`: Stable quotation identifier.
- `request_id` and `supplier_id`: Foreign keys into the requests and suppliers datasets.
- `product_name`: Fictional product label.
- `specifications`: Structured offered specifications.
- `quantity`: Quoted unit quantity.
- `unit_price_minor`: Unit price in integer INR minor units.
- `currency`: ISO-like three-letter currency code.
- `delivery_days`: Estimated calendar-day delivery.
- `warranty_months`: Quoted warranty duration.
- `valid_from` and `valid_until`: Quotation validity dates.
- `payment_terms`: Fictional commercial payment terms.
- `supplier_attributes`: Quotation-specific compliance and delivery attributes.

### Policies

- `policy_set_id`: Stable demonstration policy-set identifier.
- `rules`: Machine-readable objects with `policy_id`, `category`, `field`, `operator`, `value`, `unit`, and `description`.
- `demonstration_only`: Explicitly identifies the data as synthetic policy content.

### Evaluation scenarios

- `scenario_id`: Stable scenario identifier.
- `label`: Stable machine-readable scenario name.
- `case_type`: `canonical` or `negative`.
- `request_id` and `quotation_ids`: Referenced fixtures.
- `expected_outcome`: Outcome a future evaluator should require.
- `explanation`: Concise reason for the outcome.

## Relationships

Each quotation refers to exactly one procurement request and one supplier. Evaluation scenarios refer to canonical request and quotation records. Scenario cases intentionally exercise violations or guards, but their identifiers remain valid references unless a field such as a quote subset is explicitly used to represent an insufficient input set.

## Monetary representation

All monetary values use integer minor units and a separate `currency` field. INR values are in paise, so `145000` means INR 1450.00. The unit price is separate from `quantity`; future agents should calculate totals as `unit_price_minor * quantity`. No decimal or floating-point monetary fields are used.

## Synthetic data assumptions

Names, addresses, contacts, suppliers, products, quotations, policies, dates, ratings, and commercial terms are fictional. The data deliberately includes both compliant and non-compliant options so agents can demonstrate rejection and escalation behavior. It contains no actual personal information, real supplier contact details, or genuine commercial quotations.

## Future agent integration

Agents should parse these files only as provisional fixtures. Domain objects may be mapped to future Pydantic models, LangGraph shared state, tools, and evaluation plans. Deterministic checks can use policy fields and scenario expected outcomes, while LLM-based supplier summaries should remain grounded in the fixture text and never invent missing facts.

## Known limitations

These datasets are not authoritative procurement records and do not represent legal, tax, security, or contractual requirements. Dates and policy thresholds are demonstration values. The exact schema may change when Codex finalizes domain contracts; field names and nested structures should be adapted through explicit integration mapping rather than assumed to be production-ready. Supplier eligibility and technical compliance are simplified booleans rather than complete audit evidence.

## Domain model adapter

Use `nexusai.synthetic.load_synthetic_procurement(Path("data/synthetic"))` from an installed development checkout. The result indexes validated requests, suppliers and quotations by their original fixture IDs.

- The adapter converts INR integer paise to Decimal rupees exactly. For example, 145000 paise becomes INR 1450.00 and 60000000 paise becomes INR 600000.00. Other currencies and noninteger paise are rejected.
- UUIDv5 uses the URL namespace and the name https://github.com/SoumyaDhole/NexusAI/data/synthetic/{kind}/{source_id}. Kinds are request, requester, line-item, supplier and quotation. Requester IDs use department names. Each request gets one line whose source ID is the request ID. Quotes link to that same line and the indexed supplier, and must match the requested quantity.
- The request title becomes the equipment label and business context becomes the purpose. Requirement keys become names. Numbers are rendered as decimal text, lists and booleans as JSON, and strings as their original text. Requirements use the domain default of mandatory.
- Request submission is a synthetic 2025-01-01 UTC placeholder because no submission date exists in the fixtures. Quote validity starts at 00:00 UTC on valid_from and ends at the last microsecond of valid_until, inclusively. Delivery is a single-point estimate derived from the quote start plus delivery_days, a fixture convention rather than an order-date forecast.
- The source JSON retains fields outside the current model projection, including needed-by dates, offered specifications, warranty, eligibility, and commercial terms. Policy rules and scenario labels stay in separate JSON files. A structurally valid fixture can describe a policy violation or expired quote.

Two labels need review before use as evaluation oracles. SCN-001 supplies one quote despite the two-quote minimum. SCN-007 lists alternatives totaling INR 79,560, below the stated INR 500,000 senior approval threshold even if summed. The original fixtures and labels are preserved. The adapter does not evaluate policy or infer approval.
