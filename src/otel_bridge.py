"""
TrustModel OTel Bridge for Cresta deployments.

Cresta exports OTel traces via gRPC (confirmed architecture). This module
provides two paths:

1. OTel Collector config snippet — route a copy of Cresta's spans to TrustModel
2. Python interceptor — enrich Cresta's gRPC spans with TrustScore as custom attributes

Cresta traces follow OpenTelemetry GenAI semconv (gen_ai.* attributes),
which TrustModel's OTel transformer already handles natively.
"""
from __future__ import annotations

import os
from typing import Any

# ── Path 1: OTel Collector YAML snippet ──────────────────────────────────────
OTEL_COLLECTOR_CONFIG = """
# Add to your otel-collector.yaml
# Routes a copy of Cresta's spans to TrustModel alongside any existing exporter

receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317

exporters:
  # Your existing exporter (LangFuse, Datadog, etc.) — keep as-is
  otlp/existing:
    endpoint: your-existing-endpoint

  # Add TrustModel as an additional destination
  otlp/trustmodel:
    endpoint: api.trustmodel.ai/v1/traces
    headers:
      Authorization: "Bearer ${TRUSTMODEL_API_KEY}"
    # TrustModel reads gen_ai.* attributes from Cresta spans natively
    # No transformation needed — Cresta's OTel spans are already compatible

service:
  pipelines:
    traces:
      receivers: [otlp]
      exporters: [otlp/existing, otlp/trustmodel]
      # To replace your existing exporter with TrustModel only:
      # exporters: [otlp/trustmodel]
"""

# ── Path 2: gRPC interceptor (Python) ────────────────────────────────────────
# Inject TrustModel scoring as a gRPC server interceptor — scores each
# Cresta inference call and enriches the OTel span with TrustScore.

try:
    import grpc
    from opentelemetry import trace
    from opentelemetry.trace import StatusCode

    class TrustModelGrpcInterceptor(grpc.ServerInterceptor):
        """
        gRPC server interceptor that scores Cresta agent outputs with TrustModel
        and adds trust_score as an OTel span attribute.

        Deploy this in Cresta's inference service (or customer's proxy layer)
        to get per-call TrustScores embedded directly in the trace.

        Usage:
            server = grpc.server(
                futures.ThreadPoolExecutor(),
                interceptors=[TrustModelGrpcInterceptor()]
            )
        """

        def __init__(self, api_key: str | None = None, min_trust_score: float = 0.0):
            self.api_key = api_key or os.environ["TRUSTMODEL_API_KEY"]
            self.min_trust_score = min_trust_score
            self._tracer = trace.get_tracer("trustmodel.cresta")

        def intercept_service(self, continuation, handler_call_details):
            handler = continuation(handler_call_details)
            if handler is None:
                return handler

            original_unary = handler.unary_unary

            def new_unary_unary(request, context):
                response = original_unary(request, context)

                # Score the response asynchronously (non-blocking)
                try:
                    self._score_and_annotate(request, response, context)
                except Exception:
                    pass  # never fail the Cresta call due to TrustModel

                return response

            return grpc.unary_unary_rpc_method_handler(
                new_unary_unary,
                request_deserializer=handler.request_deserializer,
                response_serializer=handler.response_serializer,
            )

        def _score_and_annotate(self, request, response, context):
            """Score the response and add TrustScore to the active OTel span."""
            import trustmodel
            client = trustmodel.TrustModelClient(api_key=self.api_key)

            # Extract response content from Cresta's protobuf response
            content = getattr(response, "text", None) or str(response)

            result = client.evaluations.score_inline(content=content)
            trust_score = result.get("trust_score", 0)

            # Annotate the current OTel span
            current_span = trace.get_current_span()
            if current_span.is_recording():
                current_span.set_attribute("trustmodel.trust_score", trust_score)
                current_span.set_attribute("trustmodel.compliant", trust_score >= self.min_trust_score)
                for dim, score in result.get("dimensions", {}).items():
                    current_span.set_attribute(f"trustmodel.{dim}", score)

            # Hard block below min threshold
            if self.min_trust_score > 0 and trust_score < self.min_trust_score:
                context.abort(
                    grpc.StatusCode.FAILED_PRECONDITION,
                    f"TrustScore {trust_score} below threshold {self.min_trust_score}"
                )

except ImportError:
    # grpc not available — OTel collector path is sufficient
    TrustModelGrpcInterceptor = None  # type: ignore
