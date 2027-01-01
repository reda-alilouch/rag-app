import pytest

from src.stores import TemplateParser


@pytest.mark.parametrize("language", ["ar", "en", "fr"])
def test_every_language_has_the_rag_prompts(language):
    parser = TemplateParser(language, "en")

    assert parser.language == language
    assert parser.get("rag", "system_prompt")
    document = parser.get("rag", "document_prompt", {"doc_num": 3, "chunk_text": "CONTENU"})
    assert "3" in document
    assert "CONTENU" in document
    assert "QUESTION" in parser.get("rag", "footer_prompt", {"query": "QUESTION"})


def test_unknown_language_uses_the_default():
    assert TemplateParser("xx", "fr").language == "fr"


def test_unknown_group_or_empty_key():
    parser = TemplateParser("fr", "fr")

    assert parser.get("inconnu", "system_prompt") is None
    assert parser.get("rag", "") is None


def test_no_language_uses_the_default():
    assert TemplateParser(None, "fr").language == "fr"
