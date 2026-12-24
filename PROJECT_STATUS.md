# Project status

## Temporarily paused on 24 December 2026

The owner is prioritizing the Round 2 competition submission due on 27 December 2026. Resume NexusAI only when the owner returns to this project.

Phase 1A and Tasks 03A, 03B and 03C are implemented and verified locally. On 24 December the offline lockfile check, Ruff lint, and Ruff format check passed (20 files), and all 27 tests passed in 1.44 seconds. The latest implementation is the fixture adapter. This checkpoint adds documentation only.

| Branch or milestone | Commit at pause before this documentation commit |
| --- | --- |
| Live origin/main and shared foundation baseline | cef39b80a3410a6c8ead42175c20d45fdea3f081 |
| Task 03A domain models and state | 5911e86c1e87410310f55601f79f372828c37611 |
| Task 03B feat/procurement-fixtures | 3034f52a008e470e0e3f05802535ea179a5c6d44 |
| Task 03C two-parent merge of 03A and 03B | a9a07d322c0a0fdb9d4a9b6469624a8f220c0944 |
| Task 03C integrated main | 034a8e09524728525d8e4463edb8160f50131e8e |

Both worktrees were clean before writing this note. Local main tracks origin/main. The Copilot worktree has no upstream. The integrated milestone is local and needs explicit publication approval. Preserve both worktrees and the merge history.

### Resume after the pause

Run these PowerShell commands in the main checkout to inspect changes since the pause and verify the existing environment.

```powershell
Set-Location D:\Projects\NexusAI
git worktree list
git status --short --branch
git -C D:\Projects\NexusAI-Copilot --no-optional-locks status --short --branch
git fetch origin
git log --left-right --oneline origin/main...main
git merge-base --is-ancestor 034a8e09524728525d8e4463edb8160f50131e8e main
uv lock --check
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
```

Confirm ancestry and checks succeeded. Inspect any new remote commits or local edits before integrating. Obtain explicit approval for the exact public tip before running `git push origin main`, then compare `git ls-remote origin refs/heads/main` with `git rev-parse HEAD`.

Task 04 (LLM provider integration) is the next development milestone after the pause. Start with the owner's provider requirements, offline fakes and explicit cost controls. Resolve SCN-001 (one quotation versus the two-quotation minimum) and SCN-007 (INR 79,560 combined versus INR 500,000 threshold) before relying on evaluation labels. These issues do not block fixture loading. Provider calls, graph execution, policy enforcement, and purchase execution remain future work.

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
