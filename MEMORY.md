# trustmodel-cresta — Persistent Memory

## Key Architecture Decisions
- Three integration paths (MCP Tool, OTel Bridge, Temporal Activity) are intentionally independent — a Cresta deployer picks one; they are not chained
- All paths consume the published `trustmodel` Python SDK (`TrustModelClient`) as the upstream dependency — do not vendor or fork SDK logic here
- No server infra in this repo — it is a library; `api.trustmodel.ai` is the only external service called at runtime

## Critical Conventions
- Never include real Cresta conversation content, PHI, or named customer data in tests, examples, or fixtures — Cresta handles regulated conversations (HIPAA, FCRA, ECOA)
- Named customer references are forbidden in public-facing content — use role descriptions (see commit history for the cleanup precedent)
- The `trustmodel_decide()` ALLOW/DENY/REDACT response must be treated as an enforcement signal, not a suggestion — do not add bypass logic

## Related Repos
- `pdxlab/trustmodel-python-sdk` — the upstream Python SDK (`trustmodel` PyPI) this integration wraps; API changes there break this repo
- `pdxlab/trustmodel-mcp-server` — the npm `@trustmodel/mcp-server` used in the MCP Tool path's `npx` invocation
- `pdxlab/aurora-gateway` — the backend (`api.trustmodel.ai`) that processes OTel traces and scoring requests
