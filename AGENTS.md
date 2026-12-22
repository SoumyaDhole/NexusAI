# NexusAI engineering instructions

- Build an enterprise-oriented IT procurement system that turns requirements into supplier comparisons, policy checks, and human-approved purchase workflows.
- Keep HTTP adapters, typed domain rules, orchestration, and external integrations modular. Keep LangGraph orchestration and LLM provider adapters behind clear boundaries. Prefer cloud inference with explicit cost controls.
- Add packages when they gain working behavior. Use clear names, type hints, and Pydantic at configuration and data boundaries. Prefer small, focused changes.
- Use uv and the pinned Python 3.12 interpreter. Put development tools in the dev dependency group. Add dependencies only when justified, review their footprint, and update and commit the lockfile alongside dependency changes when authorized.
- Test behavior through normal entry points. Add focused regression coverage for changed behavior. Use fakes for providers and external services, and keep tests deterministic and offline. Run Ruff lint, Ruff format checks, and pytest before handing off changes.
- Keep credentials in environment variables or a secret manager. Commit only example configuration. Redact secrets and sensitive procurement data from logs and traces, validate inputs, and use least-privilege integration credentials.
- Require explicit human approval before external supplier communications or purchase execution. Design external write operations for retries and auditability.
- Preserve user edits and existing workspace infrastructure. Review Git status and diffs and keep commits focused. Ask before changing global Git settings, performing destructive Git operations, or publishing changes. Create commits only when authorized.

## Git conventions

- Create small, focused commits after meaningful, verified milestones. Run the relevant automated tests and lint checks before committing.
- Use Conventional Commits. Use `feat` for new functionality, `fix` for bug fixes, `chore` for setup and maintenance, `docs` for documentation, `test` for automated tests, `refactor` for code restructuring, and `ci` for CI/CD.
- Keep credentials, API keys, authentication tokens, and generated caches out of history.
- Report implementation progress and test results accurately. Never fabricate commit history or backdate commits.
- Preserve existing remote history. Obtain explicit approval before publishing changes, force-pushing, or performing destructive Git operations.

## AI-native development

- Let coding agents carry work through implementation and verification and minimize repetitive manual work for the project owner.
- Keep AGENTS.md and PROJECT_STATUS.md current so another agent can resume work. Distinguish planned, implemented, and verified functionality.
- Prefer free and open-source technologies. Obtain explicit approval before incurring subscription or API costs.
- Record significant architecture decisions and their reasoning. Maintain production-oriented engineering standards and add complexity as requirements warrant it.
