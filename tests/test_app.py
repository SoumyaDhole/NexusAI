from pathlib import Path

from fastapi.testclient import TestClient
from pytest import MonkeyPatch

from nexusai.config import Settings
from nexusai.main import create_app


def test_application_starts_with_supplied_settings() -> None:
    settings = Settings(app_name="NexusAI Test", environment="test")
    app = create_app(settings)
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "NexusAI Test"
    assert app.state.settings is settings


def test_health_endpoint() -> None:
    with TestClient(create_app(Settings(environment="test"))) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_application_reads_environment_over_dotenv(
    monkeypatch: MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(
        "NEXUSAI_APP_NAME=Dotenv name\nNEXUSAI_ENVIRONMENT=test\n", encoding="utf-8"
    )
    monkeypatch.delenv("NEXUSAI_ENVIRONMENT", raising=False)
    monkeypatch.setenv("NEXUSAI_APP_NAME", "Environment name")

    app = create_app()

    assert app.title == "Environment name"
    assert app.state.settings.environment == "test"
