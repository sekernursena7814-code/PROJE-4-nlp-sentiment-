from __future__ import annotations

import math
import os
from dataclasses import dataclass
from threading import Lock
from typing import Any, Callable, Literal

SentimentLabel = Literal["POZİTİF", "NEGATİF", "NÖTR"]
LABELS: dict[str, SentimentLabel] = {
    "positive": "POZİTİF",
    "negative": "NEGATİF",
    "neutral": "NÖTR",
}
DEFAULT_MODEL = "lxyuan/distilbert-base-multilingual-cased-sentiments-student"
Classifier = Callable[..., list[dict[str, Any]]]


@dataclass(frozen=True)
class SentimentResult:
    label: SentimentLabel
    score: float


class SentimentService:
    def __init__(
        self,
        model_name: str | None = None,
        classifier: Classifier | None = None,
    ) -> None:
        self.model_name = model_name or os.getenv("MODEL_NAME", DEFAULT_MODEL)
        self._classifier = classifier
        self._load_lock = Lock()

    def _get_classifier(self) -> Classifier:
        if self._classifier is None:
            with self._load_lock:
                if self._classifier is None:
                    try:
                        from transformers import pipeline

                        self._classifier = pipeline(
                            "text-classification",
                            model=self.model_name,
                            tokenizer=self.model_name,
                            device=-1,
                        )
                    except (OSError, RuntimeError, ValueError) as exc:
                        raise RuntimeError(
                            f"Could not load sentiment model '{self.model_name}'."
                        ) from exc
        return self._classifier

    def predict(self, text: str) -> SentimentResult:
        normalized = text.strip()
        if not normalized:
            raise ValueError("Analiz edilecek metin boş olamaz.")

        predictions = self._get_classifier()(
            normalized,
            truncation=True,
            max_length=512,
        )
        if not predictions:
            raise RuntimeError("Model, metin için tahmin döndürmedi.")

        prediction = predictions[0]
        raw_label = str(prediction.get("label", "")).lower()
        label = LABELS.get(raw_label)
        if label is None:
            raise RuntimeError(f"Model bilinmeyen bir duygu etiketi döndürdü: {raw_label}")

        score = float(prediction.get("score", float("nan")))
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise RuntimeError("Model geçersiz bir güven skoru döndürdü.")
        return SentimentResult(label=label, score=score)
