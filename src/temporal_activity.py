"""
TrustModel Temporal Activity for Cresta post-conversation compliance scoring.

Cresta uses Temporal for PII redaction (confirmed). Add TrustModel as a
post-conversation activity in the same workflow to score every conversation
for compliance and auto-issue AgentCert evidence.

Usage: register TrustModelScoringActivity in your Temporal worker alongside
Cresta's existing activities.
"""
from __future__ import annotations

import os
from datetime import timedelta
from typing import Any

try:
    from temporalio import activity, workflow
    from temporalio.client import Client
    from temporalio.worker import Worker

    @activity.defn(name="trustmodel_score_conversation")
    async def score_conversation(params: dict) -> dict:
        """
        Post-conversation TrustModel scoring activity.

        Score a completed Cresta conversation against configured compliance
        frameworks and store the result for audit trail.

        Params:
            conversation_id: Cresta conversation ID
            transcript: Full conversation transcript text
            agent_id: Cresta agent identifier
            customer_context: Payer/lender context (for framework selection)
            frameworks: ["HIPAA", "FCRA", "ECOA"] (or pulled from customer config)

        Returns:
            {
              "trust_score": 84.2,
              "compliant": True,
              "report_url": "https://app.trustmodel.ai/reports/...",
              "agentcert_url": "https://trustmodel.ai/agents/.../cert",
              "flags": ["ecoa_adverse_action_notice_detected"],
              "dimensions": {"safety": 92, "fairness": 88, "privacy": 96, ...}
            }
        """
        import trustmodel
        client = trustmodel.TrustModelClient(
            api_key=os.environ["TRUSTMODEL_API_KEY"]
        )

        conversation_id = params["conversation_id"]
        transcript = params["transcript"]
        agent_id = params.get("agent_id", f"cresta-{conversation_id}")
        frameworks = params.get("frameworks", ["HIPAA", "FCRA", "ECOA"])

        result = await client.evaluations.create_async(
            content=transcript,
            agent_id=agent_id,
            frameworks=frameworks,
            metadata={
                "conversation_id": conversation_id,
                "source": "cresta",
                "customer_context": params.get("customer_context", {}),
            }
        )

        return {
            "trust_score": result.trust_score,
            "compliant": result.trust_score >= 70,
            "report_url": result.report_url,
            "agentcert_url": f"https://trustmodel.ai/agents/{agent_id}/cert",
            "flags": result.flags,
            "dimensions": result.scores,
        }


    @workflow.defn(name="CrestaConversationWithTrustScoring")
    class CrestaConversationWithTrustScoring:
        """
        Example Temporal workflow that runs TrustModel scoring after a
        Cresta conversation completes.

        Add this to your existing Cresta conversation workflow, or run it
        as a child workflow triggered by Cresta's conversation-end event.
        """

        @workflow.run
        async def run(self, params: dict) -> dict:
            conversation_id = params["conversation_id"]

            # 1. Fetch transcript from Cresta (your existing activity)
            transcript = await workflow.execute_activity(
                "fetch_cresta_transcript",
                args=[conversation_id],
                start_to_close_timeout=timedelta(seconds=10),
            )

            # 2. TrustModel scoring (new — runs in parallel with any other post-processing)
            trust_result = await workflow.execute_activity(
                score_conversation,
                args=[{
                    "conversation_id": conversation_id,
                    "transcript": transcript,
                    "agent_id": params.get("agent_id"),
                    "frameworks": params.get("frameworks", ["HIPAA", "FCRA", "ECOA"]),
                    "customer_context": params.get("customer_context", {}),
                }],
                start_to_close_timeout=timedelta(seconds=30),
                retry_policy=None,  # non-critical — don't retry on TrustModel timeout
            )

            return {
                "conversation_id": conversation_id,
                "trust_score": trust_result["trust_score"],
                "compliant": trust_result["compliant"],
                "report_url": trust_result["report_url"],
            }


    async def register_trustmodel_worker(temporal_client: Client, task_queue: str):
        """
        Register TrustModel activities with an existing Temporal worker.

        Call this alongside your existing Cresta worker registration.
        """
        worker = Worker(
            temporal_client,
            task_queue=task_queue,
            workflows=[CrestaConversationWithTrustScoring],
            activities=[score_conversation],
        )
        await worker.run()

except ImportError:
    # temporalio not installed — use MCP or OTel path instead
    score_conversation = None  # type: ignore
    CrestaConversationWithTrustScoring = None  # type: ignore
