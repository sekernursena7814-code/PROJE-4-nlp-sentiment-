from __future__ import annotations

import math
from dataclasses import dataclass

import requests


class SentimentAPIError(Exception):
    pass


@dataclass(frozen=True)
class SentimentPrediction:
    label: str
    score: float


class SentimentAPIClient:
    def __init__(self, base_url: str, api_key: str, timeout: tuple[float, float] = (5, 120)):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def predict(self, text: str) -> SentimentPrediction:
        if not self.base_url:
            raise SentimentAPIError("BACKEND_URL yapılandırılmamış.")
        if not self.api_key:
            raise SentimentAPIError("API_KEY yapılandırılmamış.")

        try:
            response = requests.post(
                f"{self.base_url}/predict",
                json={"text": text},
                headers={"X-API-Key": self.api_key},
                timeout=self.timeout,
                allow_redirects=False,
            )
        except requests.RequestException as exc:
            raise SentimentAPIError(
                "Analiz API'sine bağlanılamadı. Backend adresini ve servis durumunu kontrol edin."
            ) from exc

        if response.status_code == 401:
            raise SentimentAPIError("API anahtarı geçersiz veya eksik.")
        if response.status_code >= 400:
            raise SentimentAPIError(f"Analiz API'si HTTP {response.status_code} hatası döndürdü.")
        if not 200 <= response.status_code < 300:
            raise SentimentAPIError(f"Analiz API'sinden beklenmeyen HTTP {response.status_code} yanıtı alındı.")

        try:
            payload = response.json()
            label = payload["label"]
            score = float(payload["score"])
        except (ValueError, KeyError, TypeError) as exc:
            raise SentimentAPIError("Analiz API'si beklenen yanıt biçimini döndürmedi.") from exc

        if label not in {"POZİTİF", "NEGATİF", "NÖTR"}:
            raise SentimentAPIError("Analiz API'si tanınmayan bir duygu etiketi döndürdü.")
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise SentimentAPIError("Analiz API'si geçersiz bir güven skoru döndürdü.")
        return SentimentPrediction(label=label, score=score)
