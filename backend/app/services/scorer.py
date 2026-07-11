from __future__ import annotations

import os
from app.schemas import (
    DetectResponse,
    MetricDetail,
    ScoreBreakdown,
    SentenceResult,
)
from app.scoring_config import get_weights
from app.services.confidence import compute_confidence
from app.services.humanizer_summary import build_humanizer_summary
from app.services.model_loader import ai_probability_from_result, clean_text, get_models


def _ensemble_mode() -> str:
    return os.getenv("CLASSIFIER_ENSEMBLE", "max").lower()


def _aggregation_method() -> str:
    return os.getenv("CLASSIFIER_AGGREGATION", "p90").lower()


def _run_classifier_batch(texts: list[str], pipeline: object) -> list[float]:
    batch_size = 32
    probabilities: list[float] = []

    for index in range(0, len(texts), batch_size):
        batch = [clean_text(text) for text in texts[index : index + batch_size]]
        results = pipeline(batch)
        if isinstance(results, dict):
            results = [results]
        for result in results:
            probabilities.append(
                ai_probability_from_result(result["label"], result["score"])
            )

    return probabilities


def classify_classifier_batch(sentences: list[str]) -> list[float]:
    models = get_models()
    return _run_classifier_batch(sentences, models.classifier_pipeline)


def classify_primary_batch(texts: list[str]) -> list[float]:
    models = get_models()
    return _run_classifier_batch(texts, models.classifier_pipeline)


def classify_secondary_batch(texts: list[str]) -> list[float]:
    models = get_models()
    if models.secondary_classifier_pipeline is None:
        return []
    return _run_classifier_batch(texts, models.secondary_classifier_pipeline)


def merge_ensemble_probs(primary: list[float], secondary: list[float]) -> list[float]:
    if not secondary:
        return primary

    mode = _ensemble_mode()
    merged: list[float] = []
    for primary_prob, secondary_prob in zip(primary, secondary):
        if mode == "mean":
            merged.append(round((primary_prob + secondary_prob) / 2, 4))
        else:
            merged.append(round(max(primary_prob, secondary_prob), 4))
    return merged


def aggregate_classifier_scores(scores: list[float], method: str | None = None) -> float:
    if not scores:
        return 0.0

    percentages = [score * 100 for score in scores]
    aggregation = (method or _aggregation_method()).lower()

    if aggregation == "max":
        return round(max(percentages), 1)
    if aggregation == "mean":
        return round(sum(percentages) / len(percentages), 1)

    sorted_percentages = sorted(percentages)
    index = _quantile_index(len(sorted_percentages), 0.9)
    return round(sorted_percentages[index], 1)


def _quantile_index(length: int, quantile: float) -> int:
    if length <= 1:
        return 0
    return min(length - 1, max(0, int((length - 1) * quantile)))


def classify_ensemble_batch(texts: list[str]) -> tuple[list[float], list[float], list[float]]:
    primary = classify_primary_batch(texts)
    secondary = classify_secondary_batch(texts)
    ensemble = merge_ensemble_probs(primary, secondary)
    return primary, secondary, ensemble


def classify_roberta_batch(sentences: list[str]) -> list[float]:
    """Backward-compatible alias."""
    _, _, ensemble = classify_ensemble_batch(sentences)
    return ensemble


def determine_highlight(
    ai_probability: float,
    humanizer_weight: float,
    has_humanizer_flags: bool,
) -> str:
    if has_humanizer_flags and humanizer_weight >= 2.0:
        return "humanized"
    if ai_probability >= 0.65:
        return "ai"
    if has_humanizer_flags and ai_probability >= 0.45:
        return "humanized"
    return "none"


def aggregate_ai_likelihood(
    classifier_mean: float,
    perplexity_ai_signal: float,
    burstiness_ai_signal: float,
    humanizer_score: float,
    weights: dict[str, float] | None = None,
) -> float:
    weights = weights or get_weights()
    score = (
        weights["classifier"] * classifier_mean
        + weights["perplexity"] * perplexity_ai_signal
        + weights["burstiness"] * burstiness_ai_signal
        + weights["humanizer"] * humanizer_score
    )
    return round(max(0.0, min(100.0, score)), 1)


def build_response(
    sentences: list[str],
    classifier_probs: list[float],
    perplexities: list[float],
    humanizer_results: list[dict],
    cross_model_metric: dict,
    burstiness_metric: dict,
    word_count: int,
    processing_ms: int,
    document_classifier_score: float,
    classifier_primary_score: float | None = None,
    classifier_secondary_score: float | None = None,
    classifier_aggregation: str = "p90",
) -> DetectResponse:
    humanizer_flags: list[int] = []
    sentence_results: list[SentenceResult] = []

    for index, text in enumerate(sentences):
        hum = humanizer_results[index]
        weight = hum["weight"]
        flags = hum["flags"]
        if flags:
            humanizer_flags.append(index)

        highlight = determine_highlight(
            classifier_probs[index],
            weight,
            bool(flags),
        )

        sentence_results.append(
            SentenceResult(
                index=index,
                text=text,
                ai_probability=classifier_probs[index],
                perplexity=perplexities[index],
                flags=flags,
                pattern_ids=hum.get("pattern_ids", []),
                highlight=highlight,
            )
        )

    humanizer_doc_score = min(
        100.0,
        sum(result["weight"] for result in humanizer_results) / max(len(sentences), 1) * 25,
    )

    weights = get_weights()
    cross_model_signal = cross_model_metric["ai_signal"]
    burstiness_signal = burstiness_metric["ai_signal"]

    score_breakdown = ScoreBreakdown(
        classifier=round(document_classifier_score, 1),
        classifier_primary=classifier_primary_score,
        classifier_secondary=classifier_secondary_score,
        classifier_aggregation=classifier_aggregation,
        perplexity=round(cross_model_signal, 1),
        burstiness=round(burstiness_signal, 1),
        humanizer=round(humanizer_doc_score, 1),
        weights=weights,
    )

    confidence = compute_confidence(
        document_classifier_score,
        cross_model_signal,
        burstiness_signal,
        humanizer_doc_score,
    )

    ai_likelihood = aggregate_ai_likelihood(
        document_classifier_score,
        cross_model_signal,
        burstiness_signal,
        humanizer_doc_score,
        weights,
    )

    return DetectResponse(
        ai_likelihood=ai_likelihood,
        perplexity=MetricDetail(
            score=cross_model_metric["score"],
            label=cross_model_metric["label"],
            interpretation=cross_model_metric["interpretation"],
        ),
        burstiness=MetricDetail(
            score=burstiness_metric["score"],
            label=burstiness_metric["label"],
            interpretation=burstiness_metric["interpretation"],
        ),
        humanizer_flags=sorted(set(humanizer_flags)),
        humanizer_summary=build_humanizer_summary(humanizer_results),
        score_breakdown=score_breakdown,
        confidence=confidence,
        sentences=sentence_results,
        word_count=word_count,
        processing_ms=processing_ms,
    )
