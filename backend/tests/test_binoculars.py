from app.services.binoculars import (
    aggregate_binoculars_scores,
    binoculars_to_ai_signal,
    cross_model_label,
)


def test_binoculars_to_ai_signal_low_score_is_high_ai():
    assert binoculars_to_ai_signal(0.80) >= 85.0
    assert binoculars_to_ai_signal(0.85) == 85.0


def test_binoculars_to_ai_signal_threshold_region():
    signal = binoculars_to_ai_signal(0.90)
    assert 55 <= signal <= 65


def test_binoculars_to_ai_signal_high_score_is_low_ai():
    assert binoculars_to_ai_signal(1.05) <= 15.0


def test_binoculars_to_ai_signal_nan():
    assert binoculars_to_ai_signal(float("nan")) == 0.0


def test_aggregate_binoculars_p25():
    scores = [0.82, 0.90, 0.98, 1.05]
    assert aggregate_binoculars_scores(scores, method="p25") == 0.82


def test_cross_model_label():
    label, interpretation = cross_model_label(75.0)
    assert label == "low"
    assert "machine-generated" in interpretation.lower()
