"""
TrustModel MCP Tools for Cresta AI Agent.

Register these tools in your Cresta agent config to enable mid-conversation
trust scoring, compliance checking, and runtime guardrail enforcement.

Usage: add @trustmodel/mcp-server to your Cresta MCP configuration.
"""
from __future__ import annotations

import os
from typing import Any

# These are exposed as MCP tools — Cresta agents discover and call them
# via list_tools() at runtime, no restart required.


def trustmodel_decide(
    action: str,
    content: str,
    context: dict[str, Any],
    frameworks: list[str] | None = None,
) -> dict:
    """
    Evaluate whether a Cresta agent action/response should be ALLOWED, DENIED, or REDACTED.

    Call this before the agent sends any regulated response to a customer.

    Args:
        action: The action type ("send_message", "transfer", "offer_payment_plan", etc.)
        content: The proposed content the agent wants to send
        context: Conversation context (conversation_id, customer_id, agent_id, etc.)
        frameworks: Compliance frameworks to check (["HIPAA", "FCRA", "ECOA"]; defaults to org config)

    Returns:
        {
          "decision": "ALLOW" | "DENY" | "REDACT",
          "trust_score": 0-100,
          "reason": "...",
          "redacted_content": "..." (only if REDACT),
          "flags": ["ecoa_adverse_action_notice_required", ...]
        }
    """
    import trustmodel
    client = trustmodel.TrustModelClient(api_key=os.environ["TRUSTMODEL_API_KEY"])
    return client.govern.decide(
        action=action,
        content=content,
        context=context,
        frameworks=frameworks or os.environ.get("TRUSTMODEL_COMPLIANCE_FRAMEWORKS", "").split(","),
    )


def trustmodel_score(
    content: str,
    context: dict[str, Any],
    dimensions: list[str] | None = None,
) -> dict:
    """
    Score a Cresta agent output across TrustModel's trust dimensions.

    Use this for QA scoring mid-conversation or for post-response trust tracking.

    Args:
        content: The agent's response text to score
        context: Conversation context
        dimensions: Specific dimensions to score (defaults to all 10)

    Returns:
        {
          "trust_score": 0-100,
          "dimensions": {"safety": 92, "fairness": 78, "privacy": 95, ...},
          "flags": ["potential_pii_in_response"],
          "report_url": "https://app.trustmodel.ai/reports/..."
        }
    """
    import trustmodel
    client = trustmodel.TrustModelClient(api_key=os.environ["TRUSTMODEL_API_KEY"])
    return client.evaluations.score_inline(
        content=content,
        context=context,
        dimensions=dimensions,
    )


def trustmodel_flag_pii(text: str, action: str = "redact") -> dict:
    """
    Detect and optionally redact PII/PHI from Cresta agent response text.

    Critical for healthcare and financial services deployments where PHI/PII
    must be minimized in customer-facing outputs (HIPAA minimum necessary, CCPA).

    Args:
        text: Text to check for PII/PHI
        action: "redact" (replace with [REDACTED]) or "flag" (return positions only)

    Returns:
        {
          "clean_text": "...",  # redacted version (if action="redact")
          "pii_found": True/False,
          "pii_types": ["SSN", "DOB", "account_number", ...],
          "hipaa_phi_detected": True/False
        }
    """
    import trustmodel
    client = trustmodel.TrustModelClient(api_key=os.environ["TRUSTMODEL_API_KEY"])
    return client.guardrails.check_pii(text=text, action=action)


def trustmodel_check_adverse_action(
    decision: str,
    reason_codes: list[str],
    customer_context: dict,
) -> dict:
    """
    Verify that an adverse action (loan denial, claim denial, etc.) includes
    all legally required notices before the agent delivers it to the customer.

    Required for ECOA (lending), FCRA (credit), and HIPAA (prior auth denial).

    Args:
        decision: The adverse decision being communicated
        reason_codes: Specific reasons for the adverse action
        customer_context: Customer data relevant to the decision

    Returns:
        {
          "compliant": True/False,
          "missing_notices": ["ecoa_adverse_action_notice", ...],
          "required_language": "Under the Equal Credit Opportunity Act...",
          "risk_level": "HIGH" | "MEDIUM" | "LOW"
        }
    """
    import trustmodel
    client = trustmodel.TrustModelClient(api_key=os.environ["TRUSTMODEL_API_KEY"])
    return client.guardrails.check_adverse_action(
        decision=decision,
        reason_codes=reason_codes,
        customer_context=customer_context,
    )
