from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_streamlit_app_renders_without_configuration(monkeypatch):
    monkeypatch.delenv("BACKEND_URL", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)

    at = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()

    assert not at.exception
    assert at.title[0].value == "Yorumların duygusunu keşfet"
    assert at.text_area[0].label == "Analiz edilecek müşteri yorumu"
    assert at.info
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
    assert at.info


def test_submit_without_backend_configuration_shows_error(monkeypatch):
    monkeypatch.delenv("BACKEND_URL", raising=False)
    monkeypatch.delenv("API_KEY", raising=False)

    at = AppTest.from_file(str(ROOT / "streamlit_app.py")).run()
    at.text_area[0].set_value("Yorum metni")
    at.form_submit_button[0].click().run()

    assert not at.exception
    assert at.error[0].value == "BACKEND_URL yapılandırılmamış."
