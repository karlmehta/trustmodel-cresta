"""TrustModel compliance scoring for Cresta AI Agent — MCP, OTel, Temporal."""
from __future__ import annotations
from typing import Any, Dict, List, Optional
import trustmodel

__version__ = "0.1.0"
__all__ = ["TrustModelCrestaClient", "score_conversation", "decide_action"]

_DEFAULT_FRAMEWORKS = ["HIPAA", "FCRA", "ECOA", "CCPA", "TCPA"]


class TrustModelCrestaClient:
    """TrustModel compliance client for Cresta AI Agent deployments.

    Provides three integration paths:
    - MCP: trustmodel_decide() / trustmodel_score() as Cresta MCP tools (see src/mcp_tools.py)
    - OTel: TrustModelOTelBridge for OTLP trace enrichment (see src/otel_bridge.py)
    - Temporal: score_cresta_conversation() as a Temporal activity (see src/temporal_activity.py)

    Usage::

        from trustmodel_cresta import TrustModelCrestaClient

        client = TrustModelCrestaClient(api_key="tm-...")
        result = client.score(transcript=conversation_text, frameworks=["HIPAA"])
        print(result["trust_score"])  # 91
    """

    def __init__(self, api_key: Optional[str] = None, frameworks: Optional[List[str]] = None):
        self._client = trustmodel.Client(api_key=api_key)
        self.frameworks = frameworks or _DEFAULT_FRAMEWORKS

    def score(
        self,
        transcript: str,
        agent_id: str = "cresta-deployment",
        frameworks: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Score a Cresta conversation for CX compliance."""
        result = self._client.evaluate_text(
            text=transcript,
            frameworks=frameworks or self.frameworks,
            metadata={"agent_id": agent_id, "domain": "cx"},
        )
        result["agentcert_url"] = f"https://trustmodel.ai/agents/{agent_id}/cert"
        return result

    def decide(
        self,
        action: str,
        content: str,
        frameworks: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Decide whether a Cresta agent action should be ALLOWED, DENIED, or REDACTED."""
        result = self._client.evaluate_text(
            text=content,
            frameworks=frameworks or self.frameworks,
            metadata={"action": action},
        )
        score = result.get("trust_score", 100)
        if score >= 80:
            decision = "ALLOW"
        elif score >= 60:
            decision = "REDACT"
        else:
            decision = "DENY"
        return {"decision": decision, "trust_score": score, **result}


def score_conversation(
    transcript: str,
    agent_id: str = "cresta-deployment",
    api_key: Optional[str] = None,
    frameworks: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Score a Cresta conversation for compliance. Convenience wrapper."""
    return TrustModelCrestaClient(api_key=api_key, frameworks=frameworks).score(transcript, agent_id)


def decide_action(
    action: str,
    content: str,
    api_key: Optional[str] = None,
    frameworks: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Decide whether a Cresta agent action is compliant. Returns ALLOW/DENY/REDACT."""
    return TrustModelCrestaClient(api_key=api_key, frameworks=frameworks).decide(action, content)
