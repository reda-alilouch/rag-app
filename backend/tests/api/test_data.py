import pymupdf

UPLOAD = "/api/v1/data/upload/5"
PROCESS = "/api/v1/data/process/5"


def upload(api, content=b"Bonjour tout le monde.", name="a.txt", content_type="text/plain"):
    return api.post(UPLOAD, files={"file": (name, content, content_type)})


def make_pdf(text):
    pdf = pymupdf.open()
    pdf.new_page().insert_text((50, 72), text)
    return pdf.tobytes()


# ------------------------------- upload -------------------------------


def test_upload_saves_the_file(api, files_dir):
    response = upload(api, name="mon fichier.txt")

    assert response.status_code == 200
    (saved,) = (files_dir / "5").iterdir()
    # file_id est le nom à donner ensuite à /data/process
    assert response.json() == {
        "message": "File uploaded successfully.",
        "file_id": saved.name,
    }
    assert saved.name.endswith("_monfichier.txt")
    assert saved.read_bytes() == b"Bonjour tout le monde."


def test_upload_rejects_unsupported_type(api):
    response = upload(api, name="a.png", content_type="image/png")

    assert response.status_code == 400
    assert response.json() == {"error": "File type not allowed."}


def test_upload_rejects_too_big_file(api, monkeypatch):
    monkeypatch.setenv("FILE_MAX_SIZE_MB", "1")

    response = upload(api, b"a" * (1024 * 1024 + 1))

    assert response.status_code == 400
    assert response.json() == {"error": "File size exceeds the maximum limit."}


def test_upload_requires_a_file(api):
    assert api.post(UPLOAD).status_code == 422


def test_upload_requires_a_numeric_project_id(api):
    response = api.post(
        "/api/v1/data/upload/abc", files={"file": ("a.txt", b"a", "text/plain")}
    )

    assert response.status_code == 422


# ------------------------------- process -------------------------------


def test_process_txt_and_pdf(api):
    upload(api)
    upload(api, make_pdf("Texte du PDF"), "b.pdf", "application/pdf")

    response = api.post(PROCESS, json={})

    assert response.status_code == 200
    assert response.json() == {
        "message": "processing success",
        "inserted_chunks": 2,
        "no_files": 2,
    }


def test_process_uses_chunk_size(api):
    upload(api, b"premiere ligne\ndeuxieme ligne\ntroisieme ligne")

    response = api.post(PROCESS, json={"chunk_size": 10})

    assert response.json()["inserted_chunks"] > 1


def test_process_without_file(api):
    response = api.post(PROCESS, json={})

    assert response.status_code == 400
    assert response.json() == {"message": "files not found"}


def test_process_file_without_text(api):
    upload(api, b"")

    response = api.post(PROCESS, json={})

    assert response.status_code == 400
    assert response.json()["error"] == "processing failed"


def test_process_ignores_a_file_deleted_from_disk(api, files_dir):
    upload(api)
    for file in (files_dir / "5").iterdir():
        file.unlink()

    response = api.post(PROCESS, json={})

    assert response.status_code == 200
    assert response.json()["no_files"] == 0


def test_process_do_reset_replaces_old_chunks(api):
    upload(api)
    api.post(PROCESS, json={})
    api.post(PROCESS, json={"do_reset": True})

    response = api.post("/api/v1/nlp/index/push/5", json={})

    assert response.json()["inserted items count"] == 1


def test_process_with_unknown_file_id(api):
    response = api.post(PROCESS, json={"file_id": "inconnu"})

    assert response.status_code == 400
    assert response.json() == {"message": "not file found with this id"}


def test_process_only_the_requested_file(api):
    file_id = upload(api).json()["file_id"]
    upload(api, name="b.txt")

    response = api.post(PROCESS, json={"file_id": file_id})

    assert response.status_code == 200
    assert response.json()["no_files"] == 1


def test_process_requires_a_body(api):
    assert api.post(PROCESS).status_code == 422
