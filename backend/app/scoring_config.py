"""Configurable scoring weights for the AI likelihood blend."""

from __future__ import annotations

import os

DEFAULT_WEIGHTS = {
    "classifier": 0.55,
    "perplexity": 0.20,
    "burstiness": 0.10,
    "humanizer": 0.15,
}

_ENV_MAP = {
    "classifier": "WEIGHT_CLASSIFIER",
    "perplexity": "WEIGHT_PERPLEXITY",
    "burstiness": "WEIGHT_BURSTINESS",
    "humanizer": "WEIGHT_HUMANIZER",
}


def _parse_weight(name: str, default: float) -> float:
    raw = os.getenv(_ENV_MAP[name])
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def get_weights() -> dict[str, float]:
    weights = {key: _parse_weight(key, default) for key, default in DEFAULT_WEIGHTS.items()}
    total = sum(weights.values())
    if total <= 0:
        return dict(DEFAULT_WEIGHTS)
    if abs(total - 1.0) > 0.01:
        weights = {key: value / total for key, value in weights.items()}
    return weights
