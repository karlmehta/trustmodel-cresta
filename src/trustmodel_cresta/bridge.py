"""OpenTelemetry Collector config that sends a copy of traces to TrustModel."""

_TEMPLATE = """\
# Merge into your OpenTelemetry Collector config.
processors:
  resource/trustmodel:
    attributes:
      # Without this, traces are accepted but not attached to an agent.
      - key: trustmodel.agent_id
        value: {agent_id}
        action: upsert

exporters:
  otlphttp/trustmodel:  # HTTP exporter; it appends /v1/traces
    endpoint: https://api.trustmodel.ai/sdk/v1/otel
    compression: none  # the gateway does not accept gzip
    headers:
      X-API-Key: ${{env:TRUSTMODEL_API_KEY}}

service:
  pipelines:
    traces/trustmodel:
      receivers: [{receiver}]
      processors: [resource/trustmodel]
      exporters: [otlphttp/trustmodel]
"""


def collector_config(agent_id: str, receiver: str = "otlp") -> str:
    """Return the YAML. Your existing pipelines are left as they are."""
    return _TEMPLATE.format(agent_id=agent_id, receiver=receiver)
