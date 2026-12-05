from fastapi.testclient import TestClient

from app.main import app
from app.skills import extract_skills, group_by_category

client = TestClient(app)


def names(text: str) -> set[str]:
    return {s.name for s in extract_skills(text)}


def test_finds_common_skills():
    found = names("Built REST APIs with Node.js, Express and MongoDB; frontend in React.")
    assert {"Node.js", "Express", "MongoDB", "React", "REST APIs"} <= found


def test_java_does_not_match_javascript():
    assert names("Expert in JavaScript") == {"JavaScript"}


def test_symbols_in_names():
    assert {"C++", "C#"} <= names("Languages: C++, C# and SQL")


def test_aliases_map_to_canonical_name():
    assert "PostgreSQL" in names("Database: Postgres 16")
    assert "Kubernetes" in names("Deployed on k8s")


def test_case_insensitive():
    assert "Docker" in names("DOCKER, docker-compose")


def test_group_by_category():
    grouped = group_by_category(extract_skills("Python, React, MySQL"))
    assert grouped == {"Languages": ["Python"], "Frontend": ["React"], "Databases": ["MySQL"]}


def test_skills_endpoint():
    response = client.post("/api/skills", json={"text": "FastAPI and PyTorch"})
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 2
    assert body["by_category"]["Backend"] == ["FastAPI"]
