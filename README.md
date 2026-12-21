# trustmodel-cresta

**TrustModel AI Assurance for Cresta AI Agent deployments.**

[![PyPI](https://img.shields.io/pypi/v/trustmodel-cresta)](https://pypi.org/project/trustmodel-cresta/)
[![npm](https://img.shields.io/npm/v/@trustmodel/cresta)](https://www.npmjs.com/package/@trustmodel/cresta)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![TrustScore](https://trustmodel.ai/badge/cresta-integration.svg)](https://trustmodel.ai/agents/cresta-integration)

Plug TrustModel into Cresta AI Agent as a third-party AI assurance layer. Three integration paths — pick the one that fits your deployment:

| Path | What it does | Setup time |
|---|---|---|
| **MCP Tool** | TrustModel tools available to Cresta agents mid-conversation | 5 minutes |
| **OTel Bridge** | Every Cresta conversation scored with live TrustScore | 15 minutes |
| **Temporal Activity** | Post-conversation compliance scoring via Temporal workflow | 30 minutes |

---

## Why this matters for Cresta deployments

Cresta agents handle regulated conversations — healthcare intake, insurance claims, mortgage servicing, financial hardship. Those conversations have compliance obligations (HIPAA, FCRA, ECOA, TCPA) that Cresta's platform enforces internally. TrustModel adds:

- **Independent 3rd-party TrustScore** — your customers and their regulators can verify agent trust via a public URL, not just Cresta's internal metrics
- **10-dimension compliance scoring** — Safety, Fairness, Privacy, Accuracy, Transparency, Robustness, Accountability, Explainability, Compliance, Reliability — mapped to your regulatory framework
- **AgentCert (X.509)** — a verifiable trust credential issued per Cresta deployment that enterprise clients (Cigna, Molina, etc.) can reference in their AI risk management programs
- **Runtime guardrail enforcement** — TrustModel decides allow/deny/redact before Cresta's agent responds, as a MCP tool or sidecar

---

## Quick Start — MCP Tool (5 minutes)

Add TrustModel as a tool in your Cresta agent configuration:

```json
{
  "mcpServers": {
    "trustmodel": {
      "command": "npx",
      "args": ["@trustmodel/mcp-server"],
      "env": {
        "TRUSTMODEL_API_KEY": "tm-your-key",
        "TRUSTMODEL_COMPLIANCE_FRAMEWORKS": "HIPAA,FCRA,ECOA"
      }
    }
  }
}
```

Your Cresta agent can now call TrustModel tools mid-conversation:

```
# Agent calls trustmodel_decide before sending a sensitive response
trustmodel_decide(
  action="send_message",
  content="Your loan application has been denied.",
  context={"customer_id": "...", "conversation_id": "..."}
)
# → {"decision": "ALLOW", "trust_score": 84, "flags": ["ecoa_adverse_action_notice_required"]}
```

---

## Quick Start — OTel Bridge (15 minutes)

If Cresta is already exporting OTel traces (e.g. to LangFuse), point a copy at TrustModel:

```yaml
# otel-collector.yaml — add TrustModel as an additional OTLP exporter
exporters:
  otlp/trustmodel:
    endpoint: api.trustmodel.ai/v1/traces
    headers:
      Authorization: "Bearer tm-your-key"

service:
  pipelines:
    traces:
      exporters: [langfuse, otlp/trustmodel]  # or replace langfuse entirely
```

TrustModel reads every Cresta conversation span and publishes a live TrustScore. No code changes in your Cresta deployment.

---

## Quick Start — Temporal Activity (30 minutes)

Add TrustModel post-conversation scoring as a Temporal activity in your workflow:

```python
from trustmodel_cresta import TrustModelScoringActivity

@workflow.defn
class CrestaConversationWorkflow:
    @workflow.run
    async def run(self, conversation_id: str) -> dict:
        # ... existing Cresta workflow steps ...
        
        # Add TrustModel scoring at the end
        trust_result = await workflow.execute_activity(
            TrustModelScoringActivity.score_conversation,
            args=[conversation_id],
            start_to_close_timeout=timedelta(seconds=30),
        )
        return {"conversation_id": conversation_id, "trust_score": trust_result}
```

```python
# trustmodel_cresta/temporal.py
from temporalio import activity
import trustmodel

@activity.defn
async def score_conversation(conversation_id: str) -> dict:
    client = trustmodel.TrustModelClient(api_key=os.environ["TRUSTMODEL_API_KEY"])
    
    # Fetch Cresta transcript by conversation ID
    transcript = fetch_cresta_transcript(conversation_id)
    
    # Score against configured compliance frameworks
    result = await client.evaluations.create_async(
        content=transcript,
        frameworks=["HIPAA", "FCRA", "ECOA"],
        agent_id=f"cresta-{conversation_id}"
    )
    return {"trust_score": result.trust_score, "report_url": result.report_url}
```

---

## Compliance Frameworks Supported

| Framework | Coverage |
|---|---|
| HIPAA | PHI handling, minimum necessary, disclosure rules |
| FCRA | Consumer report accuracy, permissible purpose, adverse action |
| ECOA / Reg B | Disparate impact, adverse action notice requirements |
| TCPA | Consent verification for outbound calling |
| CCPA / CPRA | Data minimization, right to opt-out |
| EU AI Act | High-risk AI system obligations for CX agents |

---

## Enterprise: AgentCert for Cresta Deployments

After scoring, TrustModel auto-issues an X.509 AgentCert for your Cresta deployment:

```bash
# After your first eval, claim your AgentCert
trustmodel cert issue --agent cresta-your-deployment

# → ✓ DV AgentCert issued
# → ✓ Public verify URL: trustmodel.ai/agents/cresta-your-deployment/cert
# → ✓ Your enterprise clients can verify agent trust independently
```

Enterprise clients (payers, lenders, insurers) can reference this cert in their AI vendor risk management programs — independent of Cresta's own trust assertions.

---

## Architecture

```
┌─────────────────────────────────────────────────┐
│  Cresta AI Agent (your deployment)               │
│                                                  │
│  ┌──────────────┐    ┌────────────────────────┐  │
│  │ Agent Logic  │───▶│ TrustModel MCP Tool    │  │
│  │ (LLM + tools)│    │ trustmodel_decide()     │  │
│  └──────────────┘    │ trustmodel_score()      │  │
│         │            │ trustmodel_flag_pii()   │  │
│         ▼            └────────────────────────┘  │
│  ┌──────────────┐                                 │
│  │ OTel Spans   │───▶ api.trustmodel.ai/v1/traces │
│  │ (gRPC export)│    Live TrustScore per conv.    │
│  └──────────────┘                                 │
│         │                                         │
│         ▼ (post-conversation)                     │
│  ┌──────────────┐                                 │
│  │ Temporal     │───▶ TrustModelScoringActivity   │
│  │ Workflow     │    Compliance report + AgentCert │
│  └──────────────┘                                 │
└─────────────────────────────────────────────────┘
```

---

## Who uses this

- **BPO operators** (like Firstsource) who run Cresta on behalf of regulated enterprise clients and need independent trust evidence for HIPAA/FCRA audits
- **Healthcare payers** (Cigna, Aetna, Molina) deploying Cresta for member services — need HIPAA compliance scoring independent of Cresta's own assertions
- **Mortgage servicers** using Cresta for hardship conversations — need ECOA adverse action tracking and FCRA compliance scoring
- **Insurance carriers** using Cresta for claims intake — need CCPA/TCPA compliance verification

---

## Contributing

Issues and PRs welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

Built with ❤️ by [TrustModel.ai](https://trustmodel.ai) — the AI Assurance Control Plane.
