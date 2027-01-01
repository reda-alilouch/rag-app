"""Endpoint chat complet, avec un vrai PostgreSQL."""

import pymupdf
import pytest


def send(api, content, question, name="a.txt", content_type="text/plain"):
    return api.post(
        "/api/v1/chat/",
        files={"file": (name, content, content_type)},
        data={"question": question},
    )


@pytest.mark.parametrize("vector_db", ["PGVECTOR", "QDRANT"])
def test_chat_with_txt(api, fake_ollama):
    fake_ollama.answer = "90 minutes"

    response = send(api, b"La cuisson dure 90 minutes.", "Combien de temps ?")

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "90 minutes"
    assert [s["text"] for s in body["sources"]] == ["La cuisson dure 90 minutes."]

    info = api.get(f"/api/v1/nlp/index/info/{body['project_id']}").json()
    assert info["collection info"]["record_count"] == 1


def test_chat_with_multi_page_pdf(api, fake_ollama):
    pdf = pymupdf.open()
    pdf.new_page().insert_text((50, 72), "Le prix est de 450 euros.")
    pdf.new_page().insert_text((50, 72), "Le responsable est Karim.")

    response = send(api, pdf.tobytes(), "Quel prix ?", "a.PDF", "application/pdf")

    assert response.status_code == 200
    prompt = fake_ollama.chat_payloads[0]["messages"][-1]["content"]
    assert "450 euros" in prompt
    assert "Karim" in prompt


def test_chat_never_mixes_two_documents(api):
    first = send(api, b"Document un.", "Question ?").json()
    second = send(api, b"Document deux.", "Question ?").json()

    assert first["project_id"] != second["project_id"]
    assert [s["text"] for s in second["sources"]] == ["Document deux."]


def test_chat_after_a_project_with_a_chosen_id(api):
    api.post("/api/v1/data/upload/20", files={"file": ("a.txt", b"a", "text/plain")})

    response = send(api, b"Document.", "Question ?")

    assert response.status_code == 200
    assert response.json()["project_id"] == 21


def test_chat_returns_at_most_five_sources(api):
    text = "\n".join(f"mot{i} " * 60 for i in range(20))

    assert len(send(api, text.encode(), "mot1 ?").json()["sources"]) == 5


def test_chat_reports_model_failure(api, fake_ollama):
    fake_ollama.chat_status = 500

    response = send(api, b"Document.", "Question ?")

    assert response.status_code == 500
    assert response.json() == {"error": "rag answer error"}


def test_chat_requires_file_and_question(api):
    assert api.post("/api/v1/chat/", data={"question": "a"}).status_code == 422
    assert api.post("/api/v1/chat/", files={"file": ("a.txt", b"a")}).status_code == 422
