import pytest
from fastapi.testclient import TestClient

from backend.app import app, get_sentiment_service
from backend.model.sentiment import SentimentResult


class StubSentimentService:
    def predict(self, text: str) -> SentimentResult:
        return SentimentResult(label="POZİTİF", score=0.93)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("API_KEY", "test-api-key")
    app.dependency_overrides[get_sentiment_service] = StubSentimentService
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_health_is_public(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_requires_valid_api_key(client):
    missing_key = client.post("/predict", json={"text": "Güzel ürün."})
    invalid_key = client.post(
        "/predict",
        json={"text": "Güzel ürün."},
        headers={"X-API-Key": "wrong-key"},
    )

    assert missing_key.status_code == 401
    assert invalid_key.status_code == 401


def test_predict_returns_sentiment_with_valid_api_key(client):
    response = client.post(
        "/predict",
        json={"text": "Güzel ürün."},
        headers={"X-API-Key": "test-api-key"},
    )

    assert response.status_code == 200
    assert response.json() == {"label": "POZİTİF", "score": 0.93}


def test_predict_rejects_blank_text(client):
    response = client.post(
        "/predict",
        json={"text": "   "},
        headers={"X-API-Key": "test-api-key"},
    )

    assert response.status_code == 422


def test_predict_reports_missing_server_key(client, monkeypatch):
    monkeypatch.delenv("API_KEY")

    response = client.post(
        "/predict",
        json={"text": "Güzel ürün."},
        headers={"X-API-Key": "test-api-key"},
    )

    assert response.status_code == 503
