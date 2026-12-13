from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from frontend.client import SentimentAPIClient, SentimentAPIError, SentimentPrediction

load_dotenv(ROOT / ".env")


def config_value(name: str) -> str:
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        return str(st.secrets.get(name, "")).strip()
    except StreamlitSecretNotFoundError:
        return ""


def render_app() -> None:
    st.set_page_config(
        page_title="Müşteri yorum analizi",
        page_icon=":material/analytics:",
        layout="centered",
    )
    st.title("Müşteri yorum analizi")
    st.caption("DistilBERT ile müşteri yorumlarının duygu durumunu analiz edin.")

    backend_url = config_value("BACKEND_URL")
    api_key = config_value("API_KEY")

    with st.form("sentiment_form", border=True):
        review = st.text_area(
            "Analiz edilecek müşteri yorumu",
            placeholder="Örneğin: Ürün hızlı ulaştı ve kalitesi beklentimin üzerindeydi.",
            max_chars=10_000,
            height=180,
            key="review_text",
        )
        submitted = st.form_submit_button(
            "Yorumu analiz et",
            type="primary",
            icon=":material/psychology:",
            width="stretch",
            key="submit_review",
        )

    if submitted:
        if not review.strip():
            st.error("Analiz için bir müşteri yorumu yazın.")
        else:
            try:
                with st.spinner("Yorum analiz ediliyor..."):
                    result = SentimentAPIClient(backend_url, api_key).predict(review)
            except SentimentAPIError as exc:
                st.error(str(exc), title="Analiz tamamlanamadı")
            else:
                st.session_state["sentiment_result"] = result
                st.session_state["sentiment_review"] = review.strip()

    result = st.session_state.get("sentiment_result")
    if isinstance(result, SentimentPrediction):
        st.subheader("Analiz sonucu")
        st.caption(st.session_state.get("sentiment_review", ""))
        st.metric("Duygu", result.label)
        st.progress(result.score, text=f"Model güven skoru: %{result.score * 100:.1f}")

    if not backend_url or not api_key:
        st.info(
            "Başlamak için kök dizindeki `.env` dosyasında `BACKEND_URL` ve `API_KEY` "
            "değerlerini ayarlayın. Streamlit Community Cloud kullanırken bunları "
            "uygulamanın Secrets bölümüne ekleyin."
        )


if __name__ == "__main__":
    render_app()
