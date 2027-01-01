"""Temporal activity. Needs `pip install "trustmodel-cresta[temporal]"`.

The transcript is an activity argument, so Temporal stores it in workflow
history. Redact it first, or use an encrypting payload codec.
"""
from __future__ import annotations

from typing import Any, Dict, List

from temporalio import activity

from .scorer import score_conversation


@activity.defn(name="trustmodel_score_conversation")
def score_conversation_activity(transcript: str, frameworks: List[str]) -> Dict[str, Any]:
    """Synchronous: give the Worker an activity_executor (a thread pool)."""
    return score_conversation(transcript, frameworks=frameworks)
