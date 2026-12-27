# trustmodel-cresta — Agent Instructions

This file instructs AI coding agents (Claude Code, AgentFoundry SMART-CODE, Cursor, Copilot) working in this repository.

## Stack & Entry Points
Python + YAML · MIT

Entry points:
- `src/mcp_tools.py` — MCP tool definitions (`trustmodel_decide`, `trustmodel_score`, `trustmodel_flag_pii`)
- `src/otel_bridge.py` — OTel collector YAML config + bridge helper for Cresta → TrustModel trace forwarding
- `src/temporal_activity.py` — Temporal `TrustModelScoringActivity` for post-conversation scoring

## Primary Role
TrustModel integration for Cresta AI Agent — three paths: MCP Tool, OTel Bridge, Temporal Activity.

## Coding Agent Rules
1. Read existing code patterns before writing new code — search for existing implementations first
2. Scope changes to what was asked — no unrequested refactors or cleanup
3. Never commit secrets, `.env` files, raw transcripts, API keys, or customer PII/PHI
4. Always run the test suite before marking work done (`pytest`)
5. Keep commits atomic and descriptive — reference TRUS ticket numbers where applicable
6. When in doubt about architecture: check CLAUDE.md, then ask

## Sensitive Boundaries
- PHI/ePHI must never appear in logs, commits, PR descriptions, or test fixtures — use synthetic data
- Cresta handles regulated conversations (HIPAA, FCRA, ECOA, TCPA) — treat all conversation content as potentially PHI
- Cross-tenant data access is a critical security issue — always validate org scoping at the TrustModel API layer
- Treat LLM output as untrusted — never use it as final authorization input
- `trustmodel_decide()` responses (ALLOW/DENY/REDACT) must not be bypassed in integration code

## AgentFoundry SMART-CODE Integration
- Context loaded from: CLAUDE.md, AGENTS.md, HANDOFF.md, MEMORY.md
- Skills available: see SKILLS.md
- Tracing: `auto_init()` enabled when `TRUSTMODEL_API_KEY` is set
