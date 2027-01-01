import json
import sys
from types import SimpleNamespace

import httpx
import pymupdf
import pytest

from src.controllers import ProjectController
from src.db_schemas import RetrievedDocument
from src.stores import TemplateParser
from src.stores.llm.providers import OllamaProvider

URL = "/api/v1/chat/"


class FakeVectorDB:
    default_vector_size = 3

    def __init__(self):
        self.texts = []

    async def create_collection(self, **kwargs):
        return True

    async def insert_many(self, texts, **kwargs):
        self.texts.extend(texts)
        return True

    async def search_by_vector(self, limit, **kwargs):
        return [RetrievedDocument(text=t, score=0.9) for t in self.texts[:limit]]


class FakeModel:
    """Remplace ProjectModel, AssetModel et ChunkModel (pas de PostgreSQL)."""

    @classmethod
    async def create_instance(cls, db_client):
        return cls()

    async def create_new_project(self):
        return SimpleNamespace(project_id=1)

    async def create_asset(self, asset):
        asset.asset_id = 1
        return asset

    async def insert_many_chunks(self, chunks):
        for i, chunk in enumerate(chunks):
            chunk.chunk_id = i + 1
        return len(chunks)


@pytest.fixture
def ollama():
    """Vrai OllamaProvider, avec un faux serveur HTTP."""
    provider = OllamaProvider(api_url="http://ollama")
    provider.set_generation_model("gen")
    provider.set_embedding_model("emb", 3)
    provider.chat_payloads = []
    provider.embed_status = 200

    def handler(request):
        if request.url.path == "/api/embed":
            return httpx.Response(
                provider.embed_status, json={"embeddings": [[0.1, 0.2, 0.3]]}
            )
        provider.chat_payloads.append(json.loads(request.content))
        return httpx.Response(200, json={"message": {"content": "Rabat"}})

    provider.client = httpx.Client(transport=httpx.MockTransport(handler))
    return provider


@pytest.fixture
def chat_client(client, ollama, monkeypatch, tmp_path):
    for name in ("ProjectModel", "AssetModel", "ChunkModel"):
        monkeypatch.setattr(sys.modules["src.controllers.ChatController"], name, FakeModel)
    monkeypatch.setattr(
        ProjectController, "get_project_path", lambda self, project_id: str(tmp_path)
    )

    state = client.app.state
    monkeypatch.setattr(state, "db_client", None, raising=False)
    monkeypatch.setattr(state, "vectordb_client", FakeVectorDB(), raising=False)
    monkeypatch.setattr(state, "generation_client", ollama, raising=False)
    monkeypatch.setattr(state, "embedding_client", ollama, raising=False)
    monkeypatch.setattr(
        state, "template_parser", TemplateParser("fr", "fr"), raising=False
    )
    return client


def send(client, content=b"La capitale du Maroc est Rabat.", name="a.txt",
         content_type="text/plain", question="Quelle est la capitale ?"):
    return client.post(
        URL, files={"file": (name, content, content_type)}, data={"question": question}
    )


def test_chat_returns_answer_and_sources(chat_client, ollama):
    response = send(chat_client)

    assert response.status_code == 200
    assert response.json() == {
        "project_id": 1,
        "answer": "Rabat",
        "sources": [{"text": "La capitale du Maroc est Rabat.", "score": 0.9}],
    }

    # la question et le document doivent arriver jusqu'au modele
    user_message = ollama.chat_payloads[0]["messages"][-1]
    assert user_message["role"] == "user"
    assert "Quelle est la capitale ?" in user_message["content"]
    assert "La capitale du Maroc est Rabat." in user_message["content"]


def test_chat_rejects_unsupported_file(chat_client):
    response = send(chat_client, name="a.png", content_type="image/png")

    assert response.status_code == 400
    assert response.json() == {"error": "File type not allowed."}


def test_chat_rejects_blank_question(chat_client):
    response = send(chat_client, question="   ")

    assert response.status_code == 400
    assert response.json() == {"error": "question is empty"}


def test_chat_rejects_pdf_without_text(chat_client):
    pdf = pymupdf.open()
    pdf.new_page()

    response = send(chat_client, pdf.tobytes(), "vide.pdf", "application/pdf")

    assert response.status_code == 400
    assert response.json() == {"error": "processing failed"}


def test_chat_reports_embedding_failure(chat_client, ollama):
    ollama.embed_status = 500

    response = send(chat_client)

    assert response.status_code == 500
    assert response.json() == {"error": "insert into vector error"}


def test_long_line_is_split_without_losing_text(chat_client):
    words = [f"mot{i}" for i in range(1000)]

    assert send(chat_client, " ".join(words).encode()).status_code == 200

    texts = chat_client.app.state.vectordb_client.texts
    assert " ".join(texts).split() == words
    assert all(len(t) <= 1024 for t in texts)
