import httpx
import pytest

from app import advisor
from app.scoring import analyze_match

RESUME = "Skills\nReact, Node.js\nExperience\nBuilt apps."
JOB = "Need React, Node.js, Docker and AWS."


@pytest.fixture(autouse=True)
def no_api_key(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)


def test_rules_mention_missing_skills():
    result = analyze_match(RESUME, JOB)
    out = advisor.suggest(RESUME, JOB, result)
    assert out["source"] == "rules"
    assert any("Docker" in s["detail"] for s in out["suggestions"])
    assert all(s["priority"] in {"high", "medium", "low"} for s in out["suggestions"])


def test_llm_used_when_key_present(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")

    def fake_post(*args, **kwargs):
        body = {"choices": [{"message": {"content": '{"suggestions": [{"title": "T", "detail": "D", "priority": "high"}]}'}}]}
        return httpx.Response(200, json=body, request=httpx.Request("POST", args[0]))

    monkeypatch.setattr(advisor.httpx, "post", fake_post)
    out = advisor.suggest(RESUME, JOB, analyze_match(RESUME, JOB))
    assert out == {"source": "llm", "suggestions": [{"title": "T", "detail": "D", "priority": "high"}]}


def test_falls_back_when_llm_fails(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key")

    def broken_post(*args, **kwargs):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(advisor.httpx, "post", broken_post)
    out = advisor.suggest(RESUME, JOB, analyze_match(RESUME, JOB))
    assert out["source"] == "rules"
