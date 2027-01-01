import pytest


def test_welcome_message(client, monkeypatch):
    monkeypatch.setenv("APP_NAME", "RagTest")
    monkeypatch.setenv("APP_VERSION", "9.9")

    response = client.get("/api/v1/")

    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to RagTest v9.9!"}


def test_all_endpoints_are_registered(client):
    paths = client.get("/openapi.json").json()["paths"]

    assert {(path, method) for path, methods in paths.items() for method in methods} == {
        ("/api/v1/", "get"),
        ("/api/v1/chat/", "post"),
        ("/api/v1/data/upload/{project_id}", "post"),
        ("/api/v1/data/process/{project_id}", "post"),
        ("/api/v1/nlp/index/push/{project_id}", "post"),
        ("/api/v1/nlp/index/info/{project_id}", "get"),
        ("/api/v1/nlp/index/search/{project_id}", "post"),
        ("/api/v1/nlp/index/answer/{project_id}", "post"),
    }


@pytest.mark.parametrize(
    "origin, allowed",
    [("http://localhost:3000", "http://localhost:3000"), ("http://autre.test", None)],
)
def test_cors_only_allows_the_frontend(client, origin, allowed):
    response = client.options(
        "/api/v1/chat/",
        headers={"Origin": origin, "Access-Control-Request-Method": "POST"},
    )

    assert response.headers.get("access-control-allow-origin") == allowed
