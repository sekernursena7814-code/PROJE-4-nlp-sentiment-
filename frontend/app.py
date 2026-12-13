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

from backend.model.sentiment import SentimentService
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


@st.cache_resource(max_entries=1)
def get_local_service() -> SentimentService:
    return SentimentService()


def analyze_review(text: str, backend_url: str, api_key: str) -> SentimentPrediction:
    if backend_url and api_key:
        return SentimentAPIClient(backend_url, api_key).predict(text)

    result = get_local_service().predict(text)
    return SentimentPrediction(label=result.label, score=result.score)


def render_app() -> None:
    st.set_page_config(
        page_title="Müşteri yorum analizi",
        page_icon=":material/analytics:",
        layout="centered",
    )
    intro, character = st.columns([1.35, 0.85], vertical_alignment="center")
    with intro:
        st.badge("AI destekli analiz", icon=":material/auto_awesome:", color="violet")
        st.title("Yorumların duygusunu keşfet")
        st.markdown(
            "Müşteri geri bildirimlerini **saniyeler içinde** anlamlı içgörülere dönüştür."
        )
        st.caption("Türkçe ve çok dilli yorumlarda pozitif, nötr veya negatif duygu analizi.")
    with character:
        st.html(
            """
            <style>
            .sentiment-robot {
                position: relative;
                width: min(100%, 300px);
                height: 280px;
                margin: 0 auto;
            }
            .robot-halo {
                position: absolute;
                top: 20px;
                left: 50%;
                width: 238px;
                height: 238px;
                transform: translateX(-50%);
                border-radius: 50%;
                background: linear-gradient(145deg, #F1E9FF, #DDF9F7);
            }
            .robot-bob {
                position: absolute;
                inset: 0;
                animation: robot-float 3.4s ease-in-out infinite;
            }
            .robot-antenna {
                position: absolute;
                top: 19px;
                left: calc(50% - 3px);
                width: 6px;
                height: 39px;
                border-radius: 6px;
                background: #7551D6;
                transform-origin: center bottom;
                animation: antenna-wiggle 2.4s ease-in-out infinite;
            }
            .robot-antenna span {
                position: absolute;
                top: -11px;
                left: -7px;
                width: 20px;
                height: 20px;
                border: 5px solid #FFF6FC;
                border-radius: 50%;
                background: #FF79B8;
                box-shadow: 0 0 0 3px #B18CFF;
            }
            .robot-hair {
                position: absolute;
                top: 49px;
                left: calc(50% - 68px);
                width: 136px;
                height: 122px;
                border-radius: 54% 54% 42% 42%;
                background: linear-gradient(145deg, #B18CFF, #7451D9);
                box-shadow: 0 8px 18px #7451D933;
            }
            .robot-hair::before {
                position: absolute;
                top: 4px;
                left: 13px;
                width: 104px;
                height: 47px;
                border-radius: 52% 54% 35% 20%;
                background: #B18CFF;
                content: "";
                transform: rotate(-7deg);
            }
            .robot-ear {
                position: absolute;
                z-index: 1;
                top: 111px;
                width: 25px;
                height: 37px;
                border: 5px solid #7655D7;
                border-radius: 12px;
                background: #F8FBFF;
            }
            .robot-ear::after {
                position: absolute;
                top: 9px;
                left: 5px;
                width: 5px;
                height: 10px;
                border-radius: 4px;
                background: #64D8CD;
                content: "";
            }
            .robot-ear.left { left: calc(50% - 75px); }
            .robot-ear.right { right: calc(50% - 75px); }
            .robot-face {
                position: absolute;
                z-index: 2;
                top: 70px;
                left: calc(50% - 53px);
                width: 106px;
                height: 105px;
                overflow: hidden;
                border: 3px solid #9A75E7;
                border-radius: 48% 48% 45% 45%;
                background: linear-gradient(145deg, #FFE7D7, #FFC9B8);
            }
            .robot-bangs {
                position: absolute;
                top: -13px;
                left: -3px;
                width: 112px;
                height: 39px;
                border-radius: 0 0 48% 25%;
                background: #B18CFF;
                transform: rotate(-5deg);
            }
            .robot-eyes {
                position: absolute;
                top: 48px;
                left: 24px;
                display: flex;
                gap: 29px;
            }
            .robot-eyes span {
                width: 8px;
                height: 11px;
                border-radius: 50%;
                background: #654A8C;
            }
            .robot-cheeks {
                position: absolute;
                top: 68px;
                left: 15px;
                width: 70px;
                display: flex;
                justify-content: space-between;
            }
            .robot-cheeks span {
                width: 11px;
                height: 7px;
                border-radius: 50%;
                background: #F38AA5;
                opacity: .7;
            }
            .robot-smile {
                position: absolute;
                top: 65px;
                left: 43px;
                width: 19px;
                height: 11px;
                border-bottom: 3px solid #D96584;
                border-radius: 50%;
            }
            .robot-neck {
                position: absolute;
                top: 164px;
                left: calc(50% - 15px);
                width: 30px;
                height: 25px;
                background: #B8AAEB;
            }
            .robot-body {
                position: absolute;
                top: 174px;
                left: calc(50% - 58px);
                width: 116px;
                height: 91px;
                border: 4px solid #B8AAEB;
                border-radius: 35px 35px 31px 31px;
                background: linear-gradient(145deg, #FCFCFF, #DDD5FF);
                box-shadow: 0 9px 16px #7451D922;
            }
            .robot-core {
                position: absolute;
                top: 16px;
                left: 35px;
                display: grid;
                width: 40px;
                height: 40px;
                place-items: center;
                border: 5px solid #BDF7EA;
                border-radius: 50%;
                background: linear-gradient(145deg, #64E8D2, #23B9C9);
                color: white;
                font-size: 19px;
            }
            .robot-body::after {
                position: absolute;
                bottom: 11px;
                left: 33px;
                width: 42px;
                height: 5px;
                border-radius: 5px;
                background: #9D8ADE;
                content: "";
            }
            .robot-arm {
                position: absolute;
                z-index: 0;
                top: 200px;
                width: 51px;
                height: 17px;
                border-radius: 14px;
                background: #B18CFF;
            }
            .robot-arm.left {
                left: calc(50% - 97px);
                transform: rotate(28deg);
            }
            .robot-arm.right {
                right: calc(50% - 97px);
                transform: rotate(-40deg);
                transform-origin: left center;
                animation: robot-wave 1.8s ease-in-out infinite;
            }
            .robot-hand {
                position: absolute;
                top: -3px;
                right: -9px;
                width: 22px;
                height: 22px;
                border: 3px solid white;
                border-radius: 50%;
                background: #FFB84D;
            }
            .robot-sparkle {
                position: absolute;
                z-index: 3;
                color: #FF79B8;
                font-size: 28px;
                animation: sparkle-pop 2.1s ease-in-out infinite;
            }
            .robot-sparkle.left {
                top: 83px;
                left: 21px;
                color: #FFB84D;
                font-size: 23px;
            }
            .robot-sparkle.right {
                top: 86px;
                right: 12px;
            }
            .robot-sparkle.bottom {
                top: 183px;
                left: 42px;
                color: #23B9C9;
                animation-delay: .8s;
            }
            @keyframes robot-wave {
                0%, 100% { transform: rotate(-40deg); }
                50% { transform: rotate(-68deg); }
            }
            @keyframes sparkle-pop {
                0%, 100% { opacity: 0.5; transform: scale(0.82); }
                50% { opacity: 1; transform: scale(1.13); }
            }
            @keyframes robot-float {
                0%, 100% { transform: translateY(0); }
                50% { transform: translateY(-9px); }
            }
            @keyframes antenna-wiggle {
                0%, 100% { transform: rotate(-8deg); }
                50% { transform: rotate(9deg); }
            }
            @media (prefers-reduced-motion: reduce) {
                .sentiment-robot *,
                .sentiment-robot *::before,
                .sentiment-robot *::after {
                    animation: none !important;
                }
            }
            </style>
            <div class="sentiment-robot" role="img"
                 aria-label="Renkli, gülümseyen robot kızın hareketli çizimi">
              <div class="robot-halo"></div>
              <span class="robot-sparkle left">✦</span>
              <span class="robot-sparkle right">✦</span>
              <span class="robot-sparkle bottom">✦</span>
              <div class="robot-bob">
                <div class="robot-antenna"><span></span></div>
                <div class="robot-hair"></div>
                <div class="robot-ear left"></div>
                <div class="robot-ear right"></div>
                <div class="robot-face">
                  <div class="robot-bangs"></div>
                  <div class="robot-eyes"><span></span><span></span></div>
                  <div class="robot-cheeks"><span></span><span></span></div>
                  <div class="robot-smile"></div>
                </div>
                <div class="robot-neck"></div>
                <div class="robot-arm left"></div>
                <div class="robot-arm right"><span class="robot-hand"></span></div>
                <div class="robot-body"><div class="robot-core">✦</div></div>
              </div>
            </div>
            """
        )

    backend_url = config_value("BACKEND_URL")
    api_key = config_value("API_KEY")
    if bool(backend_url) != bool(api_key):
        st.warning(
            "BACKEND_URL ve API_KEY birlikte ayarlanmadı; bu oturumda yerel model kullanılacak.",
            title="Backend ayarı eksik",
        )

    with st.container(border=True):
        st.subheader("Hemen analiz et", icon=":material/chat:")
        st.caption("Yorumu yaz, robot arkadaşın duygu tonunu bulsun.")
        st.caption("Yerel DistilBERT kullanılır; API anahtarı gerekmez. İlk analizde model indirilebilir.")
        with st.form("sentiment_form", border=False):
            review = st.text_area(
                "Analiz edilecek müşteri yorumu",
                placeholder="Örneğin: Ürün hızlı ulaştı ve kalitesi beklentimin üzerindeydi.",
                max_chars=10_000,
                height=150,
                key="review_text",
            )
            submitted = st.form_submit_button(
                "Yorumu analiz et",
                type="primary",
                icon=":material/auto_awesome:",
                width="stretch",
                key="submit_review",
            )

    if submitted:
        if not review.strip():
            st.error("Analiz için bir müşteri yorumu yazın.")
        else:
            try:
                with st.spinner("Yorum analiz ediliyor..."):
                    result = analyze_review(review, backend_url, api_key)
            except SentimentAPIError as exc:
                st.error(str(exc), title="Analiz tamamlanamadı")
            except (OSError, RuntimeError, ValueError) as exc:
                st.error(
                    f"DistilBERT modeli yüklenemedi veya analiz edilemedi: {exc}",
                    title="Model hatası",
                )
            else:
                st.session_state["sentiment_result"] = result
                st.session_state["sentiment_review"] = review.strip()

    result = st.session_state.get("sentiment_result")
    if isinstance(result, SentimentPrediction):
        with st.container(border=True):
            st.subheader("Analiz sonucu", icon=":material/insights:")
            st.caption(st.session_state.get("sentiment_review", ""))
            sentiment_color = {
                "POZİTİF": "green",
                "NEGATİF": "red",
                "NÖTR": "blue",
            }[result.label]
            st.badge(
                f"Duygu: {result.label}",
                icon=":material/mood:",
                color=sentiment_color,
            )
            st.progress(result.score, text=f"Model güven skoru: %{result.score * 100:.1f}")

if __name__ == "__main__":
    render_app()
