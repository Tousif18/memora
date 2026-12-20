from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_health_endpoint_returns_ok() -> None:
    client = TestClient(create_app(Settings()))

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_application_uses_supplied_settings() -> None:
    settings = Settings(
        app_name="Memora Test API",
        environment="test",
        api_version="9.9.9",
    )
    client = TestClient(create_app(settings))

    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Memora Test API"
    assert response.json()["info"]["version"] == "9.9.9"
