from pathlib import Path
from types import SimpleNamespace

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_streamlit_app_renders_without_configuration(monkeypatch):
    monkeypatch.delenv("BACKEND_URL", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)

    at = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()

    assert not at.exception
    assert at.title[0].value == "Yorumların duygusunu keşfet"
    assert at.text_area[0].label == "Analiz edilecek müşteri yorumu"
    assert not at.info
    assert not at.warning
    illustration = at.html[0].value
    assert 'aria-label="Renkli, gülümseyen robot kızın hareketli çizimi"' in illustration
    assert "@media (prefers-reduced-motion: reduce)" in illustration
    assert "robot-float" in illustration


def test_frontend_entrypoint_renders_without_configuration(monkeypatch):
    monkeypatch.delenv("BACKEND_URL", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)

    at = AppTest.from_file(str(ROOT / "frontend" / "app.py")).run()

    assert not at.exception
    assert at.title[0].value == "Yorumların duygusunu keşfet"
    assert not at.info


def test_submit_without_backend_configuration_uses_local_model(monkeypatch):
    monkeypatch.delenv("BACKEND_URL", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.setattr(
        "frontend.app.get_local_service",
        lambda: SimpleNamespace(
            predict=lambda _text: SimpleNamespace(label="POZİTİF", score=0.93)
        ),
    )

    at = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()
    at.text_area[0].set_value("Yorum metni")
    at.form_submit_button[0].click().run()

    assert not at.exception
    assert not at.error
    assert at.session_state["sentiment_result"].label == "POZİTİF"
    assert at.progress[0].value == 93
