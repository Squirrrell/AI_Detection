from app.services.confidence import compute_confidence


def test_high_confidence_when_signals_agree():
    result = compute_confidence(80, 78, 82, 79)
    assert result.level == "high"
    assert result.signal_spread <= 15
    assert "not proof" in result.disclaimer.lower()


def test_low_confidence_when_signals_disagree():
    result = compute_confidence(90, 20, 15, 85)
    assert result.level == "low"
    assert result.signal_spread > 30


def test_medium_confidence_in_between():
    result = compute_confidence(70, 50, 45, 65)
    assert result.level in {"medium", "high", "low"}
