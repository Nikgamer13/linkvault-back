from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_link_detects_github():
    response = client.post(
        "/links",
        json={
            "title": "FastAPI",
            "url": "https://github.com/fastapi/fastapi",
            "description": "Framework Python",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["domain"] == "github.com"
    assert data["resource_type"] == "repositorio"
    assert "github" in data["tags"]
