import pytest

from backend.model.sentiment import SentimentService


@pytest.mark.parametrize(
    ("model_label", "expected_label"),
    [
        ("positive", "POZİTİF"),
        ("negative", "NEGATİF"),
        ("neutral", "NÖTR"),
    ],
)
def test_predict_maps_model_labels(model_label, expected_label):
    service = SentimentService(
        classifier=lambda *_args, **_kwargs: [{"label": model_label, "score": 0.91}]
    )

    result = service.predict("Örnek müşteri yorumu")

    assert result.label == expected_label
    assert result.score == pytest.approx(0.91)


def test_predict_rejects_blank_text_without_loading_model():
    service = SentimentService()

    with pytest.raises(ValueError, match="boş"):
        service.predict("  \n")


def test_predict_surfaces_unknown_model_labels():
    service = SentimentService(
        classifier=lambda *_args, **_kwargs: [{"label": "LABEL_0", "score": 0.8}]
    )

    with pytest.raises(RuntimeError, match="bilinmeyen"):
        service.predict("Örnek müşteri yorumu")
