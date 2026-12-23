from fastapi.testclient import TestClient

from app.main import app
from app.scoring import analyze_match, find_sections, text_similarity

client = TestClient(app)

RESUME = """Summary
Full stack developer who builds web apps.

Experience
Software Intern - built REST APIs in Node.js and Express, cut response time by 40%.
Shipped a React dashboard used by 500 students.

Education
B.E. Information Technology

Skills
JavaScript, React, Node.js, Express, MongoDB, Git

Projects
Student management system (MERN)
"""

JOB = """We are hiring a full stack developer with React, Node.js, Express, MongoDB,
Docker and AWS experience. You will build REST APIs and work with Git."""


def test_similarity_bounds():
    assert text_similarity("react node", "react node") > 0.99
    assert text_similarity("python", "banana") == 0.0


def test_sections_detected():
    assert find_sections(RESUME) == ["Summary", "Experience", "Education", "Skills", "Projects"]


def test_match_reports_missing_skills():
    result = analyze_match(RESUME, JOB)
    assert {"React", "Node.js", "Express", "MongoDB", "Git"} <= set(result.matched_skills)
    assert set(result.missing_skills) == {"Docker", "AWS"}
    assert result.quantified_bullets >= 2
    assert 0 <= result.score <= 100


def test_better_resume_scores_higher():
    weak = analyze_match("I like cooking and travel.", JOB)
    strong = analyze_match(RESUME, JOB)
    assert strong.score > weak.score
    assert weak.verdict == "Weak match"


def test_analyze_endpoint():
    response = client.post(
        "/api/analyze",
        data={"job_description": JOB},
        files={"file": ("cv.txt", RESUME.encode(), "text/plain")},
    )
    assert response.status_code == 200
    body = response.json()
    assert set(body["missing_skills"]) == {"Docker", "AWS"}
    assert set(body["breakdown"]) == {"skills", "similarity", "structure"}


def test_analyze_requires_job_description():
    response = client.post(
        "/api/analyze",
        data={"job_description": "  "},
        files={"file": ("cv.txt", RESUME.encode(), "text/plain")},
    )
    assert response.status_code == 422


def test_analyze_includes_advice():
    response = client.post(
        "/api/analyze",
        data={"job_description": JOB},
        files={"file": ("cv.txt", RESUME.encode(), "text/plain")},
    )
    advice = response.json()["advice"]
    assert advice["source"] in {"llm", "rules"}
    assert len(advice["suggestions"]) >= 1
