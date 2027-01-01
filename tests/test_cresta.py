import types


def judge(score="0.9", error=None):
    """OpenAI-shaped client that returns a fixed score."""
    seen = []

    def create(**kw):
        seen.append(kw["messages"][0]["content"])
        if error:
            raise error
        msg = types.SimpleNamespace(content=f"SCORE: {score}")
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])

    completions = types.SimpleNamespace(create=create)
    return types.SimpleNamespace(chat=types.SimpleNamespace(completions=completions), seen=seen)


import pytest
import yaml

from trustmodel_cresta import collector_config, score_conversation


def test_scores_a_transcript():
    client = judge("0.9")
    result = score_conversation("Agent: hello", frameworks=["HIPAA", "FCRA"], client=client)
    assert result["trust_score"] == 90.0
    assert result["frameworks"] == {"hipaa": 90.0, "fcra": 90.0}


def test_unsupported_framework_and_empty_transcript():
    with pytest.raises(ValueError, match="Unknown framework"):
        score_conversation("x", frameworks=["tcpa"], client=judge())
    with pytest.raises(ValueError, match="empty"):
        score_conversation(" ")


def test_collector_config():
    cfg = yaml.safe_load(collector_config("my-agent"))
    assert cfg["exporters"]["otlphttp/trustmodel"]["endpoint"] == "https://api.trustmodel.ai/sdk/v1/otel"


def test_temporal_activity(monkeypatch):
    pytest.importorskip("temporalio")
    from temporalio.testing import ActivityEnvironment

    import trustmodel_cresta.temporal as t

    monkeypatch.setattr(t, "score_conversation", lambda text, frameworks: {"trust_score": 90, "f": frameworks})
    out = ActivityEnvironment().run(t.score_conversation_activity, "Agent: hi", ["hipaa"])
    assert out == {"trust_score": 90, "f": ["hipaa"]}
