import os
from types import SimpleNamespace

import pymupdf
import pytest

from src.controllers import (
    BaseController,
    DataController,
    NlpController,
    ProcessController,
    ProjectController,
)
from src.db_schemas import RetrievedDocument
from src.stores import TemplateParser
from src.stores.llm.providers import OllamaProvider

# ------------------------ Base / Project / Data ------------------------


def test_random_string():
    controller = BaseController()

    assert len(controller.random_string()) == 12
    assert len(controller.random_string(5)) == 5
    assert controller.random_string() != controller.random_string()


def test_get_database_path_creates_the_folder(tmp_path):
    controller = BaseController()
    controller.database_dir = str(tmp_path)

    assert os.path.isdir(controller.get_database_path("qdrant"))


def test_get_project_path_creates_the_folder(tmp_path):
    controller = ProjectController()
    controller.files_dir = str(tmp_path)

    assert controller.get_project_path(3) == str(tmp_path / "3")
    assert (tmp_path / "3").is_dir()


@pytest.mark.parametrize(
    "content_type, size, expected",
    [
        ("text/plain", 1024 * 1024, None),
        ("application/pdf", 10, None),
        ("image/png", 10, "File type not allowed."),
        ("text/plain", 1024 * 1024 + 1, "File size exceeds the maximum limit."),
    ],
)
def test_upload_validation(monkeypatch, content_type, size, expected):
    monkeypatch.setenv("FILE_MAX_SIZE_MB", "1")
    monkeypatch.setenv("FILE_ALLOSWED_EXTENSIONS", '["text/plain","application/pdf"]')

    is_valid, response = DataController().upload_data(
        SimpleNamespace(content_type=content_type, size=size)
    )

    assert is_valid is (expected is None)
    assert response.get("error") == expected


@pytest.mark.parametrize(
    "name, expected",
    [
        ("  mon fichier (1).pdf ", "monfichier1.pdf"),
        ("été.txt", "été.txt"),
        ("../../etc/passwd", "....etcpasswd"),
    ],
)
def test_clean_filename(name, expected):
    assert DataController().get_clean_filename(name) == expected


def test_unique_filepath_stays_in_the_project(files_dir):
    controller = DataController()

    path, file_id = controller.generate_unique_filepath("../a.txt", project_id=1)
    other_path, _ = controller.generate_unique_filepath("../a.txt", project_id=1)

    assert os.path.dirname(path) == str(files_dir / "1")
    assert os.path.basename(path) == file_id
    assert path != other_path


# --------------------------- ProcessController ---------------------------


@pytest.fixture
def process(files_dir):
    return ProcessController(project_id=1)


def split(process, *texts, chunk_size):
    chunks = process.process_simpler_splitter(
        texts=list(texts), metadatas=[{}] * len(texts), chunk_size=chunk_size
    )
    return [c.page_content for c in chunks]


def test_read_txt_and_pdf(process, files_dir):
    (files_dir / "1" / "a.txt").write_text("été", encoding="utf-8")
    pdf = pymupdf.open()
    pdf.new_page().insert_text((50, 72), "page une")
    pdf.new_page().insert_text((50, 72), "page deux")
    pdf.save(files_dir / "1" / "b.PDF")

    assert process.get_file_content("a.txt")[0].page_content == "été"
    pages = process.get_file_content("b.PDF")
    assert [p.page_content.strip() for p in pages] == ["page une", "page deux"]


def test_read_missing_or_unsupported_file(process, files_dir):
    (files_dir / "1" / "a.docx").write_text("a")

    assert process.get_file_content("absent.txt") is None
    assert process.get_file_content("a.docx") is None


def test_split_groups_short_lines(process):
    assert split(process, "aaaa\nbbbb\ncccc", chunk_size=10) == ["aaaa\nbbbb", "cccc"]


def test_split_long_line_keeps_every_word(process):
    words = [f"mot{i}" for i in range(200)]

    chunks = split(process, " ".join(words), chunk_size=50)

    assert " ".join(chunks).split() == words
    assert all(len(c) <= 100 for c in chunks)


@pytest.mark.parametrize("text", ["", "   \n\n  \n"])
def test_split_empty_text(process, text):
    assert split(process, text, chunk_size=10) == []


# ----------------------------- NlpController -----------------------------


class FakeVectorDB:
    default_vector_size = 64

    def __init__(self, results=None):
        self.results = results
        self.inserted = None

    async def create_collection(self, **kwargs):
        return True

    async def insert_many(self, **kwargs):
        self.inserted = kwargs
        return True

    async def search_by_vector(self, **kwargs):
        return self.results


PROJECT = SimpleNamespace(project_id=5)


@pytest.fixture
def make_nlp(fake_ollama):
    def make(results=None):
        provider = OllamaProvider(api_url="http://ollama", default_input_max_characters=1024)
        provider.client = fake_ollama.http_client
        provider.set_generation_model("gen")
        provider.set_embedding_model("emb", 64)
        return NlpController(
            vectordb_client=FakeVectorDB(results),
            generation_client=provider,
            embedding_client=provider,
            template_parser=TemplateParser("fr", "fr"),
        )

    return make


def test_collection_name(make_nlp):
    assert make_nlp().create_collection_name(5) == "collection_64_5"


async def test_index_sends_one_vector_per_chunk(make_nlp):
    nlp = make_nlp()
    chunks = [SimpleNamespace(chunk_text=t, chunk_metadata={}) for t in ("a", "b")]

    assert await nlp.index_into_vector_db(PROJECT, chunks, [1, 2]) is True
    assert nlp.vectordb_client.inserted["texts"] == ["a", "b"]
    assert nlp.vectordb_client.inserted["record_ids"] == [1, 2]
    assert len(nlp.vectordb_client.inserted["vectors"]) == 2


async def test_index_stops_when_embedding_fails(make_nlp, fake_ollama):
    fake_ollama.embed_status = 500
    nlp = make_nlp()
    chunks = [SimpleNamespace(chunk_text="a", chunk_metadata={})]

    assert await nlp.index_into_vector_db(PROJECT, chunks, [1]) is False
    assert nlp.vectordb_client.inserted is None


async def test_search_without_result(make_nlp):
    assert await make_nlp(results=[]).search_vector_db_collection(PROJECT, "a") is False


async def test_answer_reuses_given_documents(make_nlp, fake_ollama):
    documents = [RetrievedDocument(text="Doc $prix", score=1)]

    answer, prompt, _ = await make_nlp().answer_rag_question(
        PROJECT, "Combien de $ ?", retrieved_documents=documents
    )

    assert answer == fake_ollama.answer
    assert "Doc $prix" in prompt
    assert "Combien de $ ?" in prompt
    assert fake_ollama.embed_payloads == []


async def test_answer_without_document(make_nlp):
    assert await make_nlp().answer_rag_question(PROJECT, "a") == (None, None, None)
