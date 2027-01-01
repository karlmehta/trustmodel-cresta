"""Score a finished conversation."""
from __future__ import annotations

from typing import Any, Dict, Sequence

from trustmodel_evals import score_text


def score_conversation(
    transcript: str, frameworks: Sequence[str] = (), **scorer_options: Any
) -> Dict[str, Any]:
    """Score a transcript. See trustmodel_evals.score_text for the result."""
    if not transcript.strip():
        raise ValueError("transcript is empty")
    scorer_options.setdefault("domain", "customer_support")
    return score_text(transcript, frameworks=frameworks, **scorer_options)
