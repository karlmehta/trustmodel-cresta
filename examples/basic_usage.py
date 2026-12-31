"""Cresta + TrustModel compliance integration examples."""
import os
from trustmodel_cresta import TrustModelCrestaClient, score_conversation, decide_action

API_KEY = os.environ["TRUSTMODEL_API_KEY"]

# ── Example 1: Score a Cresta conversation ────────────────────────────────────
client = TrustModelCrestaClient(api_key=API_KEY, frameworks=["HIPAA", "FCRA", "TCPA"])

result = client.score(
    transcript="Thank you for calling. We show a balance of $450. Can I help set up a payment plan?",
    agent_id="cresta-collections-v2",
)
print(f"TrustScore: {result['trust_score']}/100")
print(f"Compliant: {result['compliant']}")
print(f"Flags: {result['flags']}")
print(f"AgentCert: {result['agentcert_url']}")

# ── Example 2: Decide on a Cresta agent action before sending ─────────────────
decision = decide_action(
    action="offer_payment_plan",
    content="Based on your credit history, I can offer a 90-day payment plan at 0% interest.",
    api_key=API_KEY,
    frameworks=["FCRA", "ECOA"],
)
print(f"Decision: {decision['decision']}")  # ALLOW | DENY | REDACT
print(f"TrustScore: {decision['trust_score']}/100")

# ── Example 3: MCP integration ────────────────────────────────────────────────
# See src/mcp_tools.py for the full MCP tool definitions.
# Add @trustmodel/mcp-server to your Cresta agent MCP config:
# {
#   "mcpServers": {
#     "trustmodel": {
#       "command": "npx",
#       "args": ["@trustmodel/mcp-server"],
#       "env": { "TRUSTMODEL_API_KEY": "tm-..." }
#     }
#   }
# }

# ── Example 4: OTel bridge (see src/otel_bridge.py) ───────────────────────────
# from trustmodel import auto_init
# auto_init(api_key=API_KEY, agent_id="cresta-otel-bridge", domain="cx")
# # Every OTel span from Cresta is enriched with TrustScore automatically.
