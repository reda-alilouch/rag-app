import pytest
from pydantic import ValidationError

from src.helpers.config import Settings, get_settings
from src.schemas import ProcessRequest, PushRequest, SearchRequest


def test_environment_overrides_env_file(monkeypatch):
    monkeypatch.setenv("FILE_MAX_SIZE_MB", "42")

    assert get_settings().FILE_MAX_SIZE_MB == 42


def test_env_example_is_complete(monkeypatch):
    """Un nouveau développeur peut copier .env.example et démarrer."""
    for name in Settings.model_fields:
        monkeypatch.delenv(name, raising=False)

    settings = Settings(_env_file=".env.example")

    assert settings.VECTOR_DB_BACKEND == "PGVECTOR"
    assert settings.GENERATION_BACKEND == "OLLAMA"


def test_invalid_value_is_rejected(monkeypatch):
    monkeypatch.setenv("FILE_MAX_SIZE_MB", "beaucoup")

    with pytest.raises(ValidationError):
        get_settings()


def test_request_defaults():
    assert ProcessRequest().model_dump() == {
        "file_id": None,
        "chunk_size": 500,
        "overlap_size": 20,
        "do_reset": False,
    }
    assert PushRequest().do_reset is False
    assert SearchRequest(text="a").limit == 10
