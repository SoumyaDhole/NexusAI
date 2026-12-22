# NexusAI

### Autonomous Multi-Agent Enterprise Intelligence & Workflow Orchestration Engine

![Status](https://img.shields.io/badge/Status-Phase%201A-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue) ![Architecture](https://img.shields.io/badge/Architecture-Multi--Agent-663399)

NexusAI is a proposed modular agentic intelligence platform designed to transform unstructured enterprise information and high-level business objectives into evidence-grounded decisions, governed tool executions and auditable operational workflows.

The architecture combines hierarchical multi-agent orchestration, adaptive retrieval-augmented generation, contextual memory, Model Context Protocol (MCP) interoperability, deterministic policy enforcement and evaluation-driven execution. Rather than treating an LLM as an unrestricted autonomous executor, NexusAI separates probabilistic reasoning from authorization and external side effects.

> **Development status:** Phase 1A provides a runnable FastAPI foundation. The remaining architecture in this README is planned. See PROJECT_STATUS.md for verification results.

## Table of contents

- [Motivation](#motivation)
- [Initial use case](#initial-use-case)
- [System architecture](#system-architecture)
- [Agent responsibilities](#agent-responsibilities)
- [Execution lifecycle](#execution-lifecycle)
- [Retrieval and context engineering](#retrieval-and-context-engineering)
- [Memory and state](#memory-and-state)
- [Tool interoperability and automation](#tool-interoperability-and-automation)
- [Model engineering](#model-engineering)
- [Reliability and security](#reliability-and-security)
- [Evaluation and observability](#evaluation-and-observability)
- [Technology stack](#technology-stack)
- [API and persistence design](#api-and-persistence-design)
- [Repository structure](#repository-structure)
- [Implementation roadmap](#implementation-roadmap)
- [Getting started](#getting-started)

## Motivation

Enterprise workflows frequently require information retrieval across fragmented documents, interpretation of organizational policies, coordination between heterogeneous services and human authorization before consequential actions. Conventional chat interfaces can generate recommendations but often lack durable execution state, verifiable evidence, controlled tool access and systematic evaluation.

NexusAI aims to address these limitations through:

- **Hierarchical task decomposition:** translate ambiguous objectives into bounded, dependency-aware execution plans.
- **Evidence-grounded intelligence:** retrieve and reconcile relevant information with traceable source provenance.
- **Governed automation:** execute validated operations through typed interfaces and explicit authorization boundaries.
- **Durable orchestration:** checkpoint execution state and resume interrupted workflows without duplicating side effects.
- **Evaluation-first engineering:** measure retrieval quality, agent behavior, reliability, latency and operational cost.

## Initial use case

The first vertical is **intelligent procurement decision support**, using synthetic purchase requests, supplier quotations, procurement policies and approval thresholds. The core engine is intended to remain domain-agnostic.

Example objective:

> Compare supplier quotations for 50 laptops, verify procurement policy compliance, identify the most suitable supplier within budget, and prepare a purchase request for approval.

Expected output: a structured supplier comparison, evidence-backed recommendation, policy compliance report, unresolved exceptions and a draft purchase request. External submission requires explicit approval; the MVP uses simulated integrations rather than live purchasing systems.

## System architecture

```mermaid
flowchart TD
    U[User or enterprise client] --> API[FastAPI gateway]
    API --> S[LangGraph supervisor]
    S --> P[Planning agent]
    P --> R[Retrieval agent]
    R --> Q[(Qdrant vector index)]
    R -. future .-> KG[(Knowledge graph)]
    R --> A[Analysis agent]
    A --> V[Verification agent]
    V --> G{Deterministic policy gate}
    G -->|Insufficient evidence| R
    G -->|Denied| F[Exception report]
    G -->|Read-only or draft| E[Response synthesis]
    G -->|Approval required| H[Human approval]
    H -->|Rejected| F
    H -->|Approved| T[Tool execution adapter]
    T --> M[MCP servers]
    T --> N[n8n workflows]
    T --> E
    S <--> DB[(PostgreSQL checkpoints)]
    E --> API
    F --> API
    S -. traces .-> O[Langfuse observability]
    T -. audit events .-> O
```

The supervisor coordinates a bounded state graph rather than an unrestricted conversation between agents. Conditional transitions enforce retry budgets, evidence requirements and approval boundaries. Agents are logical roles and may share a model; separate model instances are not required.

## Agent responsibilities

| Component | Responsibility | Output contract |
|---|---|---|
| Supervisor | Route tasks, maintain state, enforce transition budgets | Next node and run status |
| Planner | Decompose objectives and identify dependencies | Typed execution plan |
| Retrieval agent | Reformulate queries, retrieve and rerank evidence | Evidence records with source IDs |
| Analysis agent | Compare alternatives, extract structured facts and identify trade-offs | Decision candidates and rationale |
| Verification agent | Check evidence coverage, contradictions and policy exceptions | Verification report |
| Execution adapter | Validate and invoke authorized tools | Typed tool result and execution receipt |
| Response synthesizer | Consolidate findings, citations and unresolved issues | Structured final response |

The policy gate is ordinary application code, not an LLM agent. Numerical calculations and policy thresholds should also be evaluated deterministically wherever possible.

## Execution lifecycle

```mermaid
sequenceDiagram
    actor User
    participant API as API Gateway
    participant S as Supervisor
    participant R as Retrieval
    participant V as Verification
    participant H as Approval Service
    participant T as Tool Adapter
    User->>API: Submit objective and constraints
    API->>S: Create run and initialize state
    S->>S: Generate bounded execution plan
    S->>R: Retrieve supporting evidence
    R-->>S: Ranked passages and provenance
    S->>V: Validate proposed decision
    V-->>S: Findings and exceptions
    alt Consequential action requested
        S->>H: Persist exact action proposal
        H-->>User: Request explicit approval
        User->>H: Approve or reject
        H-->>S: Recorded decision
        opt Approved and policy-valid
            S->>T: Execute with idempotency key
            T-->>S: Execution receipt
        end
    end
    S-->>API: Final report and run status
    API-->>User: Recommendation and evidence
```

1. Validate the request and initialize a unique run identifier.
2. Produce a typed plan with explicit task dependencies and constraints.
3. Retrieve relevant documents and normalize extracted facts.
4. Analyze alternatives using grounded evidence and deterministic calculations.
5. Verify policy compliance and evidence sufficiency; retry retrieval within a fixed budget if needed.
6. Persist a proposed action and interrupt execution when approval is required.
7. Resume only after authorization, revalidate the exact approved payload and invoke the tool idempotently.
8. Return citations, decision rationale, exceptions and execution receipts. Persist trace metadata for evaluation.

## Retrieval and context engineering

### Document ingestion

```mermaid
flowchart LR
    D[PDFs and structured records] --> X[Parsing and optional OCR]
    X --> C[Structure-aware segmentation]
    C --> M[Metadata and provenance]
    M --> E[Dense and sparse representations]
    E --> I[(Retrieval index)]
```

The proposed ingestion pipeline preserves document identifiers, page references, section boundaries, version metadata and access-control attributes. Initial support targets text PDFs and structured quotation records; scanned PDFs and multimodal extraction are later extensions.

### Adaptive retrieval

- Dense semantic retrieval using embedding models and Qdrant.
- Sparse lexical retrieval for identifiers, policy clauses and exact terminology.
- Reciprocal rank fusion or another evaluated fusion strategy to combine retrieval results.
- Cross-encoder reranking to prioritize relevant evidence.
- Query reformulation and optional HyDE when initial retrieval is inadequate.
- Context budgeting, deduplication and provenance-aware evidence assembly.
- Evidence sufficiency checks and bounded retrieval refinement.

GraphRAG is a planned extension for entity relationships such as suppliers, contracts, policies and purchase orders. It will be introduced only after a reliable retrieval baseline exists and its incremental value can be measured.

## Memory and state

| Memory layer | Intended implementation |
|---|---|
| Working memory | Typed LangGraph run state containing objective, plan, evidence and pending actions |
| Durable execution memory | PostgreSQL-backed checkpoints for interruption and resumption |
| Semantic knowledge | Qdrant document embeddings and authorized retrieval metadata |
| Episodic memory | Optional summaries of prior runs, subject to retention and access policies |
| Audit history | Append-oriented records of state transitions, approvals and tool outcomes |

A proposed state contract:

```python
from typing import TypedDict


class WorkflowState(TypedDict):
    run_id: str
    objective: str
    constraints: dict
    plan: list[dict]
    evidence: list[dict]
    findings: list[dict]
    pending_action: dict | None
    approval_status: str
    tool_receipts: list[dict]
    remaining_steps: int
    status: str
```

This is an illustrative design contract, not an existing source file. Production-facing payloads will use validated Pydantic models. Sensitive context will not be indiscriminately persisted or injected into prompts.

## Tool interoperability and automation

MCP is intended to provide standardized discovery and invocation of approved tools. Initial adapters will expose simulated supplier lookup, quotation retrieval and purchase-request drafting. Tool schemas will be validated before execution, and tool outputs will be treated as untrusted data.

n8n will serve as an integration layer for approved workflow dispatch, notifications and webhook-based automation. LangGraph remains the owner of agent execution state; n8n does not replace the reasoning supervisor.

Proposed tool registry fields: tool name, input/output schema, required permissions, side-effect classification, timeout, retry policy and approval requirement. Webhooks will use authentication, replay protection and idempotency keys.

## Model engineering

The initial implementation will use a configurable hosted LLM through a provider abstraction. Structured outputs will be validated before downstream use. Embedding and reranking components will be selected using retrieval evaluation rather than model popularity alone.

Later experiments may introduce capability-aware model routing, Hugging Face and PyTorch inference, quantized local models, LoRA adaptation and inference optimization. These are experimental extensions, not MVP prerequisites. Model selection will consider quality, latency, token consumption and deployment constraints.

## Reliability and security

- Treat retrieved documents, tool results and external messages as untrusted content; never grant them instruction authority.
- Enforce tenant and document authorization before retrieval; apply least-privilege tool permissions.
- Validate structured model outputs, reject malformed requests and restrict tool destinations.
- Require explicit approval for consequential actions; bind approval to the exact action payload and expiry.
- Use bounded execution steps, timeouts and selective retries; never blindly retry non-idempotent operations.
- Store secrets outside source control and redact sensitive data from traces.
- Record execution receipts and distinguish successful, failed and uncertain external outcomes.
- Fail closed when policy checks, authorization or required evidence are missing.

These are intended safeguards. Security and production readiness must be established through implementation, testing and review.

## Evaluation and observability

Langfuse is the proposed tracing and evaluation layer for agent transitions, retrieval spans, model calls, token consumption and tool outcomes. Pytest will cover deterministic components, contracts and integration scenarios.

| Evaluation dimension | Proposed metric |
|---|---|
| Retrieval | Recall@k, MRR, nDCG@k against labeled evidence |
| Grounding | Citation correctness, evidence coverage, unsupported claim rate |
| Agent execution | Task completion rate, valid plan rate, step count |
| Tool reliability | Schema validity, invocation success, duplicate side effects |
| Governance | Unauthorized execution rate, approval enforcement, policy violation rate |
| Efficiency | End-to-end p50/p95 latency, tokens and estimated cost per run |
| Resilience | Recovery after interruption, timeout and simulated tool failure |

The evaluation dataset will contain synthetic procurement cases with expected decisions, supporting clauses, missing-evidence cases and adversarial instructions. Deterministic checks will be preferred where possible; LLM-based judges may supplement human-reviewed labels. No performance results are available yet.

## Technology stack

| Layer | Proposed technology |
|---|---|
| Language and API | Python, FastAPI, Pydantic |
| Agent orchestration | LangGraph, LangChain |
| Retrieval | Qdrant, dense/sparse embeddings, cross-encoder reranking |
| State and persistence | PostgreSQL |
| Tool interoperability | MCP |
| Workflow integrations | n8n, REST APIs, webhooks |
| Model ecosystem | Hosted LLMs, Hugging Face; PyTorch for later experiments |
| Observability | Langfuse |
| Testing | Pytest |
| Packaging and delivery | Docker, Docker Compose, GitHub Actions CI/CD |
| Future deployment | AWS, subject to cost and deployment requirements |

## API and persistence design

Implemented and proposed endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/v1/documents` | Register documents for ingestion |
| POST | `/v1/runs` | Create an orchestration run |
| GET | `/v1/runs/{run_id}` | Retrieve status and results |
| GET | `/v1/runs/{run_id}/events` | Retrieve execution events |
| POST | `/v1/runs/{run_id}/approvals` | Record an authorized approval or rejection |
| GET | `/health` | Implemented service liveness check |

Proposed relational entities: `documents`, `runs`, `checkpoints`, `evidence`, `approvals`, `tool_executions`, `audit_events`. Qdrant stores retrieval vectors and document references; PostgreSQL is the authoritative store for workflow state and approvals. Tenant scoping and unique idempotency constraints will be included before external integrations.

## Repository structure

The following is the intended layout, to be created incrementally:

```text
NexusAI/
├── README.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── src/nexusai/
│   ├── api/             # FastAPI routes and schemas
│   ├── orchestration/   # Graph, state and routing
│   ├── agents/          # Planning, retrieval, analysis, verification
│   ├── retrieval/       # Ingestion, indexing, search, reranking
│   ├── memory/          # Checkpoints and persistence
│   ├── tools/           # MCP clients and tool adapters
│   ├── governance/      # Policy checks and approvals
│   ├── models/          # Provider abstraction and routing
│   └── observability/   # Tracing and evaluation hooks
├── integrations/n8n/
├── data/synthetic/
├── evals/
├── tests/
├── docs/
└── .github/workflows/
```

## Implementation roadmap

| Phase | Deliverable | Status |
|---|---|---|
| 0 | Architecture blueprint and repository initialization | Documented |
| 1 | FastAPI skeleton, typed state, synthetic procurement fixtures | Planned |
| 2 | Document ingestion, dense retrieval and evidence citations | Planned |
| 3 | LangGraph supervisor, planning, analysis and verification | Planned |
| 4 | Policy gate, durable checkpoints and approval/resume flow | Planned |
| 5 | MCP simulated tools, idempotent execution and n8n integration | Planned |
| 6 | Hybrid retrieval, reranking, evaluation suite and Langfuse tracing | Planned |
| 7 | Docker packaging, CI, demonstration and measured results | Planned |
| 8 | GraphRAG, multimodal ingestion, model routing and local inference experiments | Future extension |

**MVP acceptance criteria:** a synthetic procurement request can be processed end-to-end; the recommendation cites supporting evidence; insufficient evidence produces an explicit exception; consequential actions cannot execute without valid approval; interrupted runs can resume; duplicate submissions do not duplicate simulated side effects; and automated tests demonstrate these behaviors.

## Getting started

### Run locally

From the workspace root with uv installed:

```powershell
uv sync --locked
uv run --locked uvicorn nexusai.main:create_app --factory
```

Open http://127.0.0.1:8000/docs for the API docs. From another PowerShell session, run `Invoke-RestMethod http://127.0.0.1:8000/health` to check liveness. The JSON response is `{"status":"ok"}`.

Configuration works with defaults. Optionally copy `.env.example` to `.env`. Environment variables take precedence over values in the local file.

| Variable | Default | Accepted values |
| --- | --- | --- |
| `NEXUSAI_APP_NAME` | `NexusAI` | Nonempty string |
| `NEXUSAI_ENVIRONMENT` | `development` | `development`, `test`, `production` |

### Development checks

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
```

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the implementation scope and roadmap.

## Design principles

- Evidence before assertion.
- Explicit state before implicit autonomy.
- Deterministic authorization before probabilistic execution.
- Measurable reliability before architectural expansion.
- Modular interfaces before provider-specific coupling.

## Author

**Soumya Dhole** — B.Tech, Computer Science and Engineering (Data Science)

[GitHub](https://github.com/SoumyaDhole) · [LinkedIn](https://www.linkedin.com/in/soumya-dhole-63629228a/)

---

*NexusAI is an evolving engineering project. This blueprint records design intent and will be revised as implementation, testing and empirical evaluation progress.*
