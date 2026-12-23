"""Improvement suggestions: LLM-powered when an API key is set, rule-based otherwise.

Works with any OpenAI-compatible Chat Completions API (Groq by default).
"""

import json
import os

import httpx

from app.scoring import MatchResult

LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
LLM_TIMEOUT = float(os.getenv("LLM_TIMEOUT", "30"))

SYSTEM_PROMPT = """You are an experienced technical recruiter reviewing a resume for a specific job.
Give specific, actionable advice. Never invent experience the candidate does not have;
for missing skills, suggest how to gain or demonstrate them honestly.
Reply ONLY with JSON: {"suggestions": [{"title": str, "detail": str, "priority": "high"|"medium"|"low"}]}
Return 4 to 6 suggestions, highest impact first."""


def rule_based_suggestions(result: MatchResult) -> list[dict]:
    tips: list[dict] = []
    if result.missing_skills:
        top = ", ".join(result.missing_skills[:5])
        tips.append({
            "title": "Close the skill gap",
            "detail": f"The job asks for {top}. If you have used them, name them explicitly in your "
                      "Skills section and in a project bullet. If not, a small project using them is "
                      "the fastest honest way to add them.",
            "priority": "high",
        })
    if result.quantified_bullets < 3:
        tips.append({
            "title": "Quantify your impact",
            "detail": "Add numbers to your bullets (users served, % faster, time saved). "
                      "Recruiters skim for measurable results.",
            "priority": "high",
        })
    for section in result.sections_missing:
        tips.append({
            "title": f"Add a {section} section",
            "detail": f"Applicant tracking systems look for a clearly titled '{section}' heading.",
            "priority": "medium",
        })
    if result.breakdown["similarity"] < 50:
        tips.append({
            "title": "Mirror the job's wording",
            "detail": "Reuse key phrases from the job description where they truthfully describe "
                      "your work, so keyword filters recognise the match.",
            "priority": "medium",
        })
    if result.word_count > 900:
        tips.append({
            "title": "Tighten the length",
            "detail": "Aim for one page (about 450-700 words) for early-career roles.",
            "priority": "low",
        })
    if not tips:
        tips.append({
            "title": "Tailor the summary",
            "detail": "Your resume already matches well. Open with a two-line summary aimed at this role.",
            "priority": "low",
        })
    return tips


def _llm_suggestions(resume: str, job: str, result: MatchResult, api_key: str) -> list[dict]:
    user_prompt = (
        f"JOB DESCRIPTION:\n{job[:6000]}\n\nRESUME:\n{resume[:8000]}\n\n"
        f"ANALYSIS: score={result.score}, missing_skills={result.missing_skills}, "
        f"sections_missing={result.sections_missing}, quantified_bullets={result.quantified_bullets}"
    )
    response = httpx.post(
        f"{LLM_BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": LLM_MODEL,
            "temperature": 0.3,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        },
        timeout=LLM_TIMEOUT,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    suggestions = json.loads(content)["suggestions"]
    return [
        {"title": str(s["title"]), "detail": str(s["detail"]), "priority": str(s.get("priority", "medium"))}
        for s in suggestions
        if isinstance(s, dict) and "title" in s and "detail" in s
    ]


def suggest(resume: str, job: str, result: MatchResult) -> dict:
    """Return {"source": "llm"|"rules", "suggestions": [...]}."""
    api_key = os.getenv("LLM_API_KEY")
    if api_key:
        try:
            suggestions = _llm_suggestions(resume, job, result, api_key)
            if suggestions:
                return {"source": "llm", "suggestions": suggestions}
        except (httpx.HTTPError, KeyError, ValueError, TypeError):
            pass  # fall back to rules if the LLM is down or replies badly
    return {"source": "rules", "suggestions": rule_based_suggestions(result)}
