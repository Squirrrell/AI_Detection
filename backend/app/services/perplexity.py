"""Cross-model metric facade (Binoculars replaces legacy GPT-2 perplexity)."""

from __future__ import annotations

import math

from app.services.binoculars import (
    aggregate_binoculars_scores,
    binoculars_to_ai_signal,
    build_cross_model_metric,
    compute_binoculars_batch,
    compute_binoculars_score,
    cross_model_label,
)

__all__ = [
    "aggregate_binoculars_scores",
    "binoculars_to_ai_signal",
    "build_cross_model_metric",
    "build_perplexity_metric",
    "compute_binoculars_batch",
    "compute_binoculars_score",
    "compute_perplexities",
]


def compute_perplexities(sentences: list[str]) -> list[float]:
    """Per-sentence Binoculars scores for sentence-level display."""
    scores = compute_binoculars_batch(sentences)
    fallback = aggregate_binoculars_scores(scores)
    if math.isnan(fallback):
        fallback = 1.0

    results: list[float] = []
    for score in scores:
        if math.isnan(score):
            results.append(round(fallback, 4))
        else:
            results.append(round(score, 4))
    return results


def build_perplexity_metric(perplexities: list[float]) -> dict:
    """Backward-compatible wrapper around cross-model Binoculars metric."""
    valid = [score for score in perplexities if not math.isnan(score)]
    aggregate_score = aggregate_binoculars_scores(valid) if valid else float("nan")
    if math.isnan(aggregate_score):
        aggregate_score = 1.0
        ai_signal = 0.0
    else:
        ai_signal = binoculars_to_ai_signal(aggregate_score)

    label, interpretation = cross_model_label(ai_signal)
    return {
        "score": round(aggregate_score, 4),
        "label": label,
        "interpretation": interpretation,
        "ai_signal": ai_signal,
    }
