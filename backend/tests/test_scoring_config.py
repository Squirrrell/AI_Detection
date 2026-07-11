import os

from app.scoring_config import DEFAULT_WEIGHTS, get_weights


def test_default_weights_sum_to_one(monkeypatch):
    for key in DEFAULT_WEIGHTS:
        monkeypatch.delenv(f"WEIGHT_{key.upper()}", raising=False)
    monkeypatch.delenv("WEIGHT_CLASSIFIER", raising=False)
    monkeypatch.delenv("WEIGHT_PERPLEXITY", raising=False)
    monkeypatch.delenv("WEIGHT_BURSTINESS", raising=False)
    monkeypatch.delenv("WEIGHT_HUMANIZER", raising=False)

    weights = get_weights()
    assert abs(sum(weights.values()) - 1.0) < 0.01
    assert weights["classifier"] == 0.55


def test_env_weights_override(monkeypatch):
    monkeypatch.setenv("WEIGHT_CLASSIFIER", "0.5")
    monkeypatch.setenv("WEIGHT_PERPLEXITY", "0.3")
    monkeypatch.setenv("WEIGHT_BURSTINESS", "0.1")
    monkeypatch.setenv("WEIGHT_HUMANIZER", "0.1")

    weights = get_weights()
    assert abs(weights["classifier"] - 0.5) < 0.01
