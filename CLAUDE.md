# trustmodel-cresta — Claude Code Context

## Repository
- **Org:** karlmehta
- **Stack:** Python + YAML · MIT
- **Role:** TrustModel integration for Cresta AI Agent — MCP tools, OTel bridge, Temporal activity
- **Primary branch:** main
- **Prod deploy:** PyPI package (`trustmodel-cresta`) and npm (`@trustmodel/cresta`); no server infra — consumers integrate via their own Cresta deployments

## Architecture
Three integration paths ship from `src/`: `mcp_tools.py` (MCP tool definitions for mid-conversation guardrail calls), `otel_bridge.py` (OTLP collector config + bridge to `api.trustmodel.ai/v1/traces`), and `temporal_activity.py` (Temporal `@activity.defn` for post-conversation compliance scoring via `trustmodel.TrustModelClient`). All three paths share the published `trustmodel` Python SDK as their upstream dependency. No Django, no database — this is a thin integration library.

## Development Conventions
- Branch naming: `feature/TRUS-NNNN-short-description` · `fix/...` · `chore/...`
- PRs required; direct pushes to main are blocked on `aurora-gateway` but allowed here — verify repo settings before force-pushing
- No secrets in code — use environment variables (`TRUSTMODEL_API_KEY`, `TRUSTMODEL_COMPLIANCE_FRAMEWORKS`)
- No `Co-Authored-By: Claude` trailers in commits
- No AI footer in PR bodies

## Key Commands
```bash
# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Build distribution
python -m build

# Check package
twine check dist/*
```

## Do Not
- Commit `.env` files, API keys, signing credentials, or sensitive customer data
- Include real conversation transcripts, PHI, or customer PII in tests — use synthetic data
- Add speculative abstractions beyond what the task requires
- Reference specific named customers in public-facing content (use role descriptions instead)
