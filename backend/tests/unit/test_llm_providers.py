from types import SimpleNamespace
from unittest.mock import MagicMock, create_autospec

import cohere
import httpx
import pytest

from src.stores import LLMProviderFactory
from src.stores.llm.providers import CoHereProvider, OllamaProvider, OpenAIProvider


@pytest.fixture
def ollama(fake_ollama):
    provider = OllamaProvider(api_url="http://ollama", default_input_max_characters=10)
    provider.client = fake_ollama.http_client
    provider.set_generation_model("gen")
    provider.set_embedding_model("emb", 64)
    return provider


# -------------------------------- Ollama --------------------------------


def test_ollama_generate_sends_history_then_prompt(ollama, fake_ollama):
    answer = ollama.generate_text(
        "ma question",
        chat_history=[ollama.constructor_prompt("consigne", "system")],
        max_output_tokens=50,
        temperature=0.0,
    )

    assert answer == fake_ollama.answer
    assert fake_ollama.chat_payloads == [
        {
            "model": "gen",
            "messages": [
                {"role": "system", "content": "consigne"},
                {"role": "user", "content": "ma question"},
            ],
            "stream": False,
            "options": {"num_predict": 50, "temperature": 0.0},
        }
    ]


def test_ollama_generate_without_history(ollama, fake_ollama):
    ollama.generate_text("ma question")

    assert fake_ollama.chat_payloads[0]["messages"] == [
        {"role": "user", "content": "ma question"}
    ]


def test_ollama_generate_returns_none_on_error(ollama, fake_ollama):
    fake_ollama.chat_status = 500
    assert ollama.generate_text("a") is None

    fake_ollama.chat_status = 200
    fake_ollama.answer = ""
    assert ollama.generate_text("a") is None


def test_ollama_server_unreachable(ollama):
    def refuse(request):
        raise httpx.ConnectError("refusé")

    ollama.client = httpx.Client(transport=httpx.MockTransport(refuse))

    assert ollama.generate_text("a") is None
    assert ollama.embed_text("a") is None


def test_ollama_embed_one_or_many_texts(ollama, fake_ollama):
    assert len(ollama.embed_text("a")) == 1
    assert len(ollama.embed_text(["a", "b"])) == 2
    assert fake_ollama.embed_payloads[1] == {"model": "emb", "input": ["a", "b"]}


def test_ollama_embed_rejects_wrong_count(ollama):
    def one_vector(request):
        return httpx.Response(200, json={"embeddings": [[1]]})

    ollama.client = httpx.Client(transport=httpx.MockTransport(one_vector))

    assert ollama.embed_text(["a", "b"]) is None


def test_ollama_without_model():
    provider = OllamaProvider(api_url="http://ollama")

    assert provider.generate_text("a") is None
    assert provider.embed_text("a") is None


def test_ollama_process_text_truncates(ollama):
    assert ollama.process_text("  0123456789abc") == "01234567"


# ------------------------------- Factory -------------------------------


def make_config(**values):
    config = {
        "OPENAI_API_KEY": "test",
        "OPENAI_API_URL": None,
        "COHERE_API_KEY": "test",
        "OLLAMA_API_URL": "http://ollama",
        "INPUT_DAFAULT_MAX_CHARACTERS": 100,
        "GENERATION_DAFAULT_MAX_TOKENS": 50,
        "GENERATION_DAFAULT_TEMPERATURE": 0.1,
    }
    return SimpleNamespace(**{**config, **values})


def test_factory_creates_ollama_and_cohere():
    factory = LLMProviderFactory(make_config())

    provider = factory.create("OLLAMA")
    assert isinstance(provider, OllamaProvider)
    assert provider.api_url == "http://ollama"
    assert provider.default_input_max_characters == 100
    assert isinstance(factory.create("COHERE"), CoHereProvider)


def test_factory_sends_configured_temperature_to_ollama(fake_ollama):
    config = make_config(GENERATION_DAFAULT_TEMPERATURE=0.3)
    provider = LLMProviderFactory(config).create("OLLAMA")
    provider.client = fake_ollama.http_client
    provider.set_generation_model("gen")

    provider.generate_text("ma question")

    assert fake_ollama.chat_payloads[0]["options"] == {"temperature": 0.3}


def test_factory_unknown_provider():
    assert LLMProviderFactory(make_config()).create("INCONNU") is None


# ---------------------------- OpenAI / CoHere ----------------------------

HISTORY = [{"role": "system", "content": "consigne"}]
LONG_PROMPT = "x" * 500  # plus long que INPUT_DAFAULT_MAX_CHARACTERS


def test_openai_generate():
    provider = LLMProviderFactory(make_config()).create("OPENAI")
    assert isinstance(provider, OpenAIProvider)
    provider.client = MagicMock()
    provider.client.chat.completions.create.return_value.choices = [
        SimpleNamespace(message=SimpleNamespace(content="réponse"))
    ]
    provider.set_generation_model("gen")
    history = [provider.constructor_prompt("consigne", "system")]

    assert provider.generate_text(LONG_PROMPT, chat_history=history) == "réponse"

    messages = provider.client.chat.completions.create.call_args.kwargs["messages"]
    assert messages == [*HISTORY, {"role": "user", "content": LONG_PROMPT}]
    assert history == HISTORY  # l'historique reçu n'est pas modifié


def test_openai_embed():
    provider = LLMProviderFactory(make_config()).create("OPENAI")
    provider.client = MagicMock()
    provider.client.embeddings.create.return_value.data = [
        SimpleNamespace(embedding=[0.1, 0.2])
    ]
    provider.set_embedding_model("emb", 2)

    assert provider.embed_text("a") == [[0.1, 0.2]]


def test_cohere_generate():
    provider = CoHereProvider(api_key="test")
    provider.client = create_autospec(cohere.ClientV2, instance=True)
    provider.client.chat.return_value.message.content = [SimpleNamespace(text="réponse")]
    provider.set_generation_model("gen")
    history = [provider.constructor_prompt("consigne", provider.enum.SYSTEM.value)]

    assert provider.generate_text(LONG_PROMPT, chat_history=history) == "réponse"
    assert provider.client.chat.call_args.kwargs["messages"] == [
        *HISTORY,
        {"role": "user", "content": LONG_PROMPT},
    ]


def test_cohere_embed():
    provider = CoHereProvider(api_key="test")
    provider.client = MagicMock()
    provider.client.embed.return_value.embeddings.float = [[0.1, 0.2]]

    assert provider.embed_text("a") is None  # pas de modèle
    provider.set_embedding_model("emb", 2)
    assert provider.embed_text("a", document_type="query") == [[0.1, 0.2]]
    assert provider.client.embed.call_args.kwargs["input_type"] == "search_query"
