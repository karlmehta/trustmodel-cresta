# trustmodel-cresta

Score Cresta conversations with TrustModel. Independent project, not affiliated
with or endorsed by Cresta.

| Path | What it does |
|---|---|
| MCP tool | Checks a proposed action against your TrustModel policy |
| Traces | Sends a copy of OpenTelemetry traces to your TrustModel console |
| Python | Scores a finished transcript, directly or as a Temporal activity |

## MCP tool

For any MCP client:

```json
{
  "mcpServers": {
    "trustmodel": {
      "command": "npx",
      "args": ["-y", "@trustmodel/mcp-server"],
      "env": { "TRUSTMODEL_API_KEY": "tm-..." }
    }
  }
}
```

Call `trustmodel_guardrails_check` with `agent_id`, `action_type` and
`action_payload`. Proceed only when the decision is `allow`. Needs Node.js 22.12+.

## Traces

If your deployment exports OpenTelemetry traces, add this to your collector:

```yaml
# Merge into your OpenTelemetry Collector config.
processors:
  resource/trustmodel:
    attributes:
      # Without this, traces are accepted but not attached to an agent.
      - key: trustmodel.agent_id
        value: my-agent
        action: upsert

exporters:
  otlphttp/trustmodel:  # HTTP exporter; it appends /v1/traces
    endpoint: https://api.trustmodel.ai/sdk/v1/otel
    compression: none  # the gateway does not accept gzip
    headers:
      X-API-Key: ${env:TRUSTMODEL_API_KEY}

service:
  pipelines:
    traces/trustmodel:
      receivers: [otlp]
      processors: [resource/trustmodel]
      exporters: [otlphttp/trustmodel]
```

## Score a transcript

```bash
pip install git+https://github.com/karlmehta/trustmodel-cresta
```

```python
from trustmodel_cresta import score_conversation

result = score_conversation(transcript, frameworks=["hipaa", "fcra"])
print(result["trust_score"], result["frameworks"])
```

For Temporal, register `trustmodel_cresta.temporal.score_conversation_activity`.
Transcripts passed to an activity are stored in Temporal's workflow history, so
redact or encrypt them.

Scoring uses an LLM judge on your own `OPENAI_API_KEY`: 10 calls per output,
plus one per framework. The text goes to the judge model, so check your data
agreements before sending PHI.

Frameworks: `hipaa`, `ecoa`, `fcra`, `nyc_ll144`, `eu_ai_act`, `nist_ai_rmf`.

Scores are an automated review signal, not a legal compliance finding.

MIT licensed.
