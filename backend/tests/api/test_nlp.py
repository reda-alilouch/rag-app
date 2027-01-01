import pytest

CONTRAT = "Le prix mensuel du contrat est de 450 euros."
RECETTE = "La cuisson du couscous dure 90 minutes."


def add_document(api, project_id, *texts):
    for text in texts:
        api.post(
            f"/api/v1/data/upload/{project_id}",
            files={"file": ("a.txt", text.encode(), "text/plain")},
        )
    api.post(f"/api/v1/data/process/{project_id}", json={})


def push(api, project_id=5, **body):
    return api.post(f"/api/v1/nlp/index/push/{project_id}", json=body)


def search(api, text, project_id=5, **body):
    return api.post(
        f"/api/v1/nlp/index/search/{project_id}", json={"text": text, **body}
    )


def answer(api, text, project_id=5, **body):
    return api.post(
        f"/api/v1/nlp/index/answer/{project_id}", json={"text": text, **body}
    )


@pytest.fixture
def indexed(api):
    add_document(api, 5, CONTRAT, RECETTE)
    assert push(api).status_code == 200
    return api


# --------------------------------- push ---------------------------------


def test_push_indexes_all_chunks(api):
    add_document(api, 5, CONTRAT, RECETTE)

    response = push(api)

    assert response.status_code == 200
    assert response.json() == {
        "message": "insert into vector success",
        "inserted items count": 2,
    }


def test_push_handles_more_than_one_page(api):
    # ChunkModel lit les chunks par pages de 50
    lines = "\n".join(f"ligne numero {i}" for i in range(120))
    api.post("/api/v1/data/upload/5", files={"file": ("a.txt", lines, "text/plain")})
    api.post("/api/v1/data/process/5", json={"chunk_size": 15})

    count = push(api).json()["inserted items count"]
    info = api.get("/api/v1/nlp/index/info/5").json()

    assert count > 100
    assert info["collection info"]["record_count"] == count


def test_push_do_reset_does_not_duplicate(indexed):
    push(indexed, do_reset=True)

    info = indexed.get("/api/v1/nlp/index/info/5").json()
    assert info["collection info"]["record_count"] == 2


def test_push_project_without_chunks(api):
    assert push(api).json()["inserted items count"] == 0


def test_push_reports_embedding_failure(api, fake_ollama):
    add_document(api, 5, CONTRAT)
    fake_ollama.embed_status = 500

    response = push(api)

    assert response.status_code == 400
    assert response.json() == {"message": "insert into vector error"}


def test_push_requires_a_body(api):
    assert api.post("/api/v1/nlp/index/push/5").status_code == 422


# --------------------------------- info ---------------------------------


def test_info_describes_the_collection(indexed):
    response = indexed.get("/api/v1/nlp/index/info/5")

    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "vectordb collection retrieved"
    assert body["collection info"]["record_count"] == 2
    assert body["collection info"]["table_info"]["tablename"] == "collection_64_5"


def test_info_of_a_project_never_indexed(api):
    response = api.get("/api/v1/nlp/index/info/5")

    assert response.status_code == 200
    assert response.json()["collection info"] is None


# -------------------------------- search --------------------------------


@pytest.mark.parametrize(
    "question, expected",
    [("prix mensuel du contrat", CONTRAT), ("cuisson du couscous", RECETTE)],
)
def test_search_returns_the_best_chunk_first(indexed, question, expected):
    response = search(indexed, question)

    assert response.status_code == 200
    results = response.json()["results"]
    assert next(r["text"] for r in results) == expected
    assert results[0]["score"] > results[1]["score"]


def test_search_respects_limit(indexed):
    assert len(search(indexed, "prix", limit=1).json()["results"]) == 1


def test_search_does_not_mix_projects(indexed):
    add_document(indexed, 6, "Autre document.")
    push(indexed, 6)

    results = search(indexed, "prix mensuel", project_id=6).json()["results"]

    assert [r["text"] for r in results] == ["Autre document."]


def test_search_project_never_indexed(api):
    response = search(api, "prix")

    assert response.status_code == 400
    assert response.json() == {"message": "vectordb search error"}


def test_search_reports_embedding_failure(indexed, fake_ollama):
    fake_ollama.embed_status = 500

    assert search(indexed, "prix").status_code == 400


def test_search_requires_text(api):
    assert api.post("/api/v1/nlp/index/search/5", json={}).status_code == 422


# -------------------------------- answer --------------------------------


def test_answer_sends_documents_and_question_to_the_model(indexed, fake_ollama):
    fake_ollama.answer = "450 euros"

    response = answer(indexed, "Quel est le prix mensuel du contrat ?", limit=1)

    assert response.status_code == 200
    body = response.json()
    assert body["message"] == "rag answer success"
    assert body["answer"] == "450 euros"
    assert body["chat_history"][0]["role"] == "system"

    user_message = fake_ollama.chat_payloads[0]["messages"][-1]
    assert user_message == {"role": "user", "content": body["full_prompt"]}
    assert CONTRAT in user_message["content"]
    assert RECETTE not in user_message["content"]
    assert "Quel est le prix mensuel du contrat ?" in user_message["content"]


def test_answer_project_never_indexed(api, fake_ollama):
    response = answer(api, "prix")

    assert response.status_code == 400
    assert response.json() == {"message": "rag answer error"}
    assert fake_ollama.chat_payloads == []


def test_answer_reports_model_failure(indexed, fake_ollama):
    fake_ollama.chat_status = 500

    assert answer(indexed, "prix").status_code == 400


def test_answer_requires_text(api):
    assert api.post("/api/v1/nlp/index/answer/5", json={}).status_code == 422
