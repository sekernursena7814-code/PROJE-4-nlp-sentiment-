import pytest
import requests

from frontend.client import SentimentAPIClient, SentimentAPIError


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self.payload = payload

    def json(self):
        return self.payload


def test_client_sends_api_key_and_returns_prediction(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return FakeResponse(200, {"label": "NEGATİF", "score": 0.82})

    monkeypatch.setattr(requests, "post", fake_post)
    client = SentimentAPIClient("https://api.example.test/", "secret")

    result = client.predict("Kargo geç ulaştı.")

    assert captured["url"] == "https://api.example.test/predict"
    assert captured["headers"] == {"X-API-Key": "secret"}
    assert result.label == "NEGATİF"
    assert result.score == pytest.approx(0.82)


def test_client_rejects_invalid_api_key(monkeypatch):
    monkeypatch.setattr(
        requests,
        "post",
        lambda *_args, **_kwargs: FakeResponse(401, {"detail": "unauthorized"}),
    )

    with pytest.raises(SentimentAPIError, match="API anahtarı"):
        SentimentAPIClient("https://api.example.test", "wrong").predict("Yorum")


def test_client_reports_connection_failure(monkeypatch):
    def fail_to_connect(*_args, **_kwargs):
        raise requests.ConnectionError("private connection detail")

    monkeypatch.setattr(requests, "post", fail_to_connect)

    with pytest.raises(SentimentAPIError, match="bağlanılamadı") as error:
        SentimentAPIClient("https://api.example.test", "secret").predict("Yorum")

    assert "private connection detail" not in str(error.value)
