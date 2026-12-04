import io

import pytest
from docx import Document
from fastapi.testclient import TestClient

from app.main import app
from app.parsing import UnsupportedFileError, extract_text, normalize_text

client = TestClient(app)


def make_docx(*paragraphs: str) -> bytes:
    document = Document()
    for paragraph in paragraphs:
        document.add_paragraph(paragraph)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_normalize_collapses_whitespace():
    assert normalize_text("Python   developer\r\n\r\n\r\nSQL\t\tReact") == "Python developer\n\nSQL React"


def test_extract_txt():
    assert extract_text("cv.txt", b"Skills: Python, SQL") == "Skills: Python, SQL"


def test_extract_docx_paragraphs():
    text = extract_text("cv.docx", make_docx("Musab Khan", "Skills: React, Node.js"))
    assert "Musab Khan" in text and "React, Node.js" in text


def test_unsupported_extension():
    with pytest.raises(UnsupportedFileError):
        extract_text("photo.png", b"...")


def test_parse_endpoint_txt():
    response = client.post("/api/parse", files={"file": ("cv.txt", b"Java Spring Boot", "text/plain")})
    assert response.status_code == 200
    assert response.json()["text"] == "Java Spring Boot"


def test_parse_endpoint_rejects_images():
    response = client.post("/api/parse", files={"file": ("cv.png", b"x", "image/png")})
    assert response.status_code == 415


def test_parse_endpoint_rejects_empty():
    response = client.post("/api/parse", files={"file": ("cv.txt", b"   ", "text/plain")})
    assert response.status_code == 422
