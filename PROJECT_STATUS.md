# Project status

## Phase 1A implementation

The service exposes `GET /health` and uses Pydantic Settings to read process variables and optional local dotenv settings. The health response reports application liveness. Tests cover startup, configuration precedence, and the HTTP response.

## Planned architecture

Add packages under `src/nexusai` as their first working capabilities are implemented.

| Area | Intended modules and responsibilities |
| --- | --- |
| Agent execution | `agents` for specialist roles and `orchestration` for LangGraph supervision and approval checkpoints |
| Model and tools | `llm` for cloud provider adapters and `tools` for typed tool interfaces |
| Domain and delivery | `domain` for procurement schemas and policy rules, `api` for HTTP contracts and frontend integration |
| Storage and search | `memory` for persistence using PostgreSQL, `retrieval` for RAG and Qdrant |
| Integrations | `integrations` for MCP clients and `workflows` for external automation such as n8n |
| Quality | `observability` for tracing and Langfuse integration, `evaluation` for quality and behavior checks |

Procurement workflow implementation awaits the detailed agent architecture. Supplier contact and purchase-order execution require explicit human approval and integration safeguards.

## Phase 1A verification

- uv 0.14.0 installed 55 packages under Python 3.12.16 during foundation setup.
- The pre-commit review reran the uv lockfile check, Ruff lint, and Ruff format check successfully. Pytest passed all three tests in 0.70 seconds.
- The foundation smoke test started Uvicorn and recorded HTTP 200 with {"status":"ok"} from /health.
- The project owner independently verified the health endpoint and Swagger UI in Chrome.

The application factory supports explicit test settings, and process environment variables take precedence over the optional dotenv file. The health route checks service liveness without provider calls.

## Task 03A domain contracts and workflow state

The domain package validates requests, supplier quotes, evidence, comparison results, policy findings, purchase proposals, approval records, and execution outcomes. It uses UUID identifiers, timezone-aware timestamps, and decimal money. Monetary fields accept three-letter uppercase currency codes and up to eight fractional digits within 24 total digits. Proposal subtotal validation uses exact arithmetic and requires a single currency.

The orchestration package defines a TypedDict state with validated domain payloads and independently initialized collections. Later-stage results are optional keys. Collections use replacement semantics, so future parallel graph writers will need explicit reducers or separate channels. Pydantic TypeAdapter supports JSON serialization and revalidation of the state. Runtime checkpoint storage and cross-record approval authorization belong to future orchestration work.

The initial agent roles are supervision, research and knowledge intelligence, combined data engineering and business intelligence, and automation and integration. Agents and graph execution remain planned.

## Task 03C fixture integration

Codex domain contracts and Copilot fixture development were completed in separate worktrees and integrated with a two-parent merge. The merged dataset contains five procurement requests, six fictional suppliers, twelve quotations, eight demonstration policy rules, and eight evaluation scenarios, six of them negative.

The adapter projects the three canonical record sets into the existing domain models. It converts integer INR paise to Decimal rupees, uses namespaced UUIDv5 identifiers and resolves cross-record links. The fixture README documents field mapping, synthetic date assumptions, unmapped source fields, and two scenario labels that need review before evaluator use. Dataset JSON and domain model validation are preserved.

Policy evaluation, agent evaluation, LLM provider integration, and LangGraph execution and checkpointing remain planned.

Verification collected 24 existing tests after the merge and passed all 27 tests after adding three integration tests. The lockfile check, Ruff lint and formatting checks, and Git whitespace check passed.
