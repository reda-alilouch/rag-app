import asyncio
import json
import os
import re
import uuid
import zlib

import asyncpg
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from main import app
from src.controllers import ProjectController
from src.db_schemas.ragapp.schemas import SQLAlchemyBase
from src.helpers.config import get_settings

VECTOR_SIZE = 64


@pytest.fixture
def client():
    """Client sans démarrage de l'application : ni PostgreSQL, ni Ollama."""
    return TestClient(app)


# ------------------------------ Faux Ollama ------------------------------


def fake_embedding(text: str):
    """Deux textes qui partagent des mots ont des vecteurs proches."""
    vector = [0.001] * VECTOR_SIZE
    for word in re.findall(r"\w+", text.lower()):
        vector[zlib.crc32(word.encode()) % VECTOR_SIZE] += 1
    return vector


class FakeOllama:
    """Remplace le serveur Ollama : rapide, et toujours la même réponse."""

    def __init__(self):
        self.answer = "Réponse de test"
        self.embed_status = 200
        self.chat_status = 200
        self.embed_payloads = []
        self.chat_payloads = []
        self.http_client = httpx.Client(transport=httpx.MockTransport(self.handle))

    def handle(self, request):
        payload = json.loads(request.content)

        if request.url.path == "/api/embed":
            self.embed_payloads.append(payload)
            embeddings = [fake_embedding(text) for text in payload["input"]]
            return httpx.Response(self.embed_status, json={"embeddings": embeddings})

        self.chat_payloads.append(payload)
        return httpx.Response(
            self.chat_status, json={"message": {"content": self.answer}}
        )


@pytest.fixture
def fake_ollama():
    return FakeOllama()


# --------------------------- PostgreSQL de test ---------------------------


async def run_sql(database: str, *statements: str):
    settings = get_settings()
    connection = await asyncpg.connect(
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT,
        user=settings.POSTGRES_USERNAME,
        password=settings.POSTGRES_PASSWORD,
        database=database,
        timeout=5,
    )
    try:
        for statement in statements:
            await connection.execute(statement)
    finally:
        await connection.close()


def create_engine(database: str):
    settings = get_settings()
    return create_async_engine(
        URL.create(
            "postgresql+asyncpg",
            username=settings.POSTGRES_USERNAME,
            password=settings.POSTGRES_PASSWORD,
            host=settings.POSTGRES_HOST,
            port=settings.POSTGRES_PORT,
            database=database,
        ),
        poolclass=NullPool,
    )


async def create_tables(database: str):
    engine = create_engine(database)
    async with engine.begin() as connection:
        await connection.run_sync(SQLAlchemyBase.metadata.create_all)
    await engine.dispose()


@pytest.fixture(scope="session")
def test_database():
    """Base temporaire au nom unique : la vraie base n'est jamais utilisée."""
    name = f"ragapp_test_{uuid.uuid4().hex[:8]}"

    try:
        asyncio.run(run_sql("postgres", f"CREATE DATABASE {name}"))
    except (OSError, TimeoutError) as e:
        if os.getenv("REQUIRE_DB"):
            raise
        pytest.skip(f"PostgreSQL n'est pas démarré : {e}")

    try:
        asyncio.run(run_sql(name, "CREATE EXTENSION IF NOT EXISTS vector"))
        asyncio.run(create_tables(name))
        yield name
    finally:
        asyncio.run(run_sql("postgres", f"DROP DATABASE {name} WITH (FORCE)"))


@pytest.fixture
def clean_database(test_database):
    """Chaque test commence avec une base vide."""
    asyncio.run(
        run_sql(
            test_database,
            """
            DO $$ DECLARE t text; BEGIN
                FOR t IN SELECT tablename FROM pg_tables
                         WHERE tablename LIKE 'collection\\_%' LOOP
                    EXECUTE format('DROP TABLE %I', t);
                END LOOP;
            END $$
            """,
            "TRUNCATE projects, assets, chunks RESTART IDENTITY",
        )
    )
    return test_database


@pytest.fixture
async def db_client(clean_database):
    """Même objet que app.state.db_client."""
    engine = create_engine(clean_database)
    yield async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


@pytest.fixture
def files_dir(monkeypatch, tmp_path):
    """Les fichiers envoyés vont dans un dossier temporaire."""

    def get_project_path(self, project_id):
        path = tmp_path / str(project_id)
        path.mkdir(exist_ok=True)
        return str(path)

    monkeypatch.setattr(ProjectController, "get_project_path", get_project_path)
    return tmp_path


@pytest.fixture
def vector_db():
    """Un test peut choisir QDRANT avec parametrize."""
    return "PGVECTOR"


@pytest.fixture
def api(clean_database, files_dir, fake_ollama, vector_db, tmp_path, monkeypatch):
    """Application complète : vrai PostgreSQL de test + faux Ollama."""
    for key, value in {
        "POSTGRES_MAIN_DATABASE": clean_database,
        "GENERATION_BACKEND": "OLLAMA",
        "EMBEDDING_BACKEND": "OLLAMA",
        "OLLAMA_API_URL": "http://ollama",
        "EMBEDDING_MODEL_SIZE": str(VECTOR_SIZE),
        "VECTOR_DB_BACKEND": vector_db,
        "VECTOR_DB_PATH": str(tmp_path / "qdrant"),
        "PRIMARY_LANG": "fr",
        "DEFAULT_LANG": "fr",
    }.items():
        monkeypatch.setenv(key, value)

    with TestClient(app) as test_client:
        app.state.generation_client.client = fake_ollama.http_client
        app.state.embedding_client.client = fake_ollama.http_client
        yield test_client
