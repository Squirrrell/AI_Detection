"""Signal-agreement confidence for AI likelihood estimates."""

from __future__ import annotations

from app.schemas import ConfidenceDetail

DISCLAIMER = (
    "Heuristic estimate based on statistical signals — not proof of authorship."
)

HIGH_SPREAD_MAX = 15.0
MEDIUM_SPREAD_MAX = 30.0


def compute_confidence(
    classifier: float,
    perplexity: float,
    burstiness: float,
    humanizer: float,
) -> ConfidenceDetail:
    signals = [classifier, perplexity, burstiness, humanizer]
    spread = round(max(signals) - min(signals), 1)

    if spread <= HIGH_SPREAD_MAX:
        level = "high"
        label = "High confidence"
    elif spread <= MEDIUM_SPREAD_MAX:
        level = "medium"
        label = "Medium confidence"
    else:
        level = "low"
        label = "Low confidence"

    return ConfidenceDetail(
        level=level,
        label=label,
        signal_spread=spread,
        disclaimer=DISCLAIMER,
    )
