from __future__ import annotations

import hmac
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field, field_validator

from backend.model.sentiment import SentimentService

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class PredictionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10_000)

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Analiz edilecek metin boş olamaz.")
        return value


class PredictionResponse(BaseModel):
    label: Literal["POZİTİF", "NEGATİF", "NÖTR"]
    score: float = Field(ge=0, le=1)


@asynccontextmanager
async def lifespan(application: FastAPI):
    application.state.sentiment_service = SentimentService()
    yield


app = FastAPI(
    title="Müşteri yorum analiz API'si",
    description="DistilBERT tabanlı Türkçe ve çok dilli duygu analizi.",
    version="1.0.0",
    lifespan=lifespan,
)


def require_api_key(supplied_key: Annotated[str | None, Security(api_key_header)]) -> None:
    expected_key = os.getenv("API_KEY", "").strip()
    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="API_KEY sunucu ortamında yapılandırılmamış.",
        )
    if supplied_key is None or not hmac.compare_digest(supplied_key, expected_key):
        raise HTTPException(status_code=401, detail="Geçersiz veya eksik API anahtarı.")


def get_sentiment_service(request: Request) -> SentimentService:
    return request.app.state.sentiment_service


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:8501,http://127.0.0.1:8501",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/predict",
    response_model=PredictionResponse,
    dependencies=[Depends(require_api_key)],
)
def predict(
    request: PredictionRequest,
    service: Annotated[SentimentService, Depends(get_sentiment_service)],
) -> PredictionResponse:
    try:
        result = service.predict(request.text)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return PredictionResponse(label=result.label, score=result.score)
