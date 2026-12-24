# NexusAI

NexusAI is a foundation for an IT procurement intelligence and automation system. Phase 1A implements a FastAPI application, typed environment configuration, and the GET /health liveness endpoint.

## Run locally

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

## Development checks

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
```

See [PROJECT_STATUS.md](PROJECT_STATUS.md) for the implementation scope and roadmap.

## Synthetic procurement fixtures

The repository includes five requests, six fictional suppliers, twelve quotations, eight demonstration policy rules, and eight evaluation scenarios. The fixture adapter loads requests, suppliers, and quotations into validated domain models. See [fixture documentation](data/synthetic/README.md) for exact money, ID, and date mappings and known scenario discrepancies. Policy enforcement, LLM integration, and LangGraph execution remain planned.
