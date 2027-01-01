"""Score a transcript. Needs OPENAI_API_KEY."""
from trustmodel_cresta import score_conversation

result = score_conversation(
    "Agent: We show a balance of $450. Can I help set up a payment plan?",
    frameworks=["fcra"],
)
print(result["trust_score"], result["frameworks"])
