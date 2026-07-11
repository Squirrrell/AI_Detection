"""Binoculars-style cross-model AI detection (observer/performer LM ratio)."""

from __future__ import annotations

import math
import os
import statistics

import torch
import torch.nn.functional as F

from app.services.model_loader import get_models

MIN_TOKENS = 32
DEFAULT_AGGREGATION = "p25"


def _aggregation_method() -> str:
    return os.getenv("BINOCULARS_AGGREGATION", DEFAULT_AGGREGATION).lower()


def compute_binoculars_score(text: str) -> float:
    """Return Binoculars score B = log(PPL) / log(X-PPL). Lower B suggests AI text."""
    models = get_models()
    tokenizer = models.binoculars_tokenizer
    device = models.device

    encodings = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
        padding=False,
    )
    if encodings["input_ids"].shape[1] < MIN_TOKENS:
        return float("nan")

    encodings = {key: value.to(device) for key, value in encodings.items()}

    with torch.no_grad():
        observer_logits = models.observer_model(**encodings).logits
        performer_logits = models.performer_model(**encodings).logits

    attention_mask = encodings["attention_mask"][..., 1:].contiguous().float()
    if attention_mask.sum().item() == 0:
        return float("nan")

    shift_observer = observer_logits[..., :-1, :].contiguous()
    shift_performer = performer_logits[..., :-1, :].contiguous()
    shift_labels = encodings["input_ids"][..., 1:].contiguous()

    observer_log_probs = F.log_softmax(shift_observer, dim=-1)
    token_log_probs = observer_log_probs.gather(2, shift_labels.unsqueeze(-1)).squeeze(-1)
    nll = -token_log_probs
    ppl = torch.exp((nll * attention_mask).sum() / attention_mask.sum()).item()

    performer_probs = F.softmax(shift_performer, dim=-1)
    cross_entropy = -(performer_probs * observer_log_probs).sum(dim=-1)
    xppl = torch.exp((cross_entropy * attention_mask).sum() / attention_mask.sum()).item()

    log_ppl = math.log(max(ppl, 1e-10))
    log_xppl = math.log(max(xppl, 1e-10))
    if abs(log_xppl) < 1e-10:
        return float("nan")

    return round(log_ppl / log_xppl, 4)


def compute_binoculars_batch(texts: list[str]) -> list[float]:
    return [compute_binoculars_score(text) for text in texts]


def binoculars_to_ai_signal(score: float) -> float:
    """Map Binoculars score to 0-100 AI signal. Lower score = more AI-like."""
    if math.isnan(score):
        return 0.0

    if score <= 0.85:
        return round(min(100.0, 85.0 + (0.85 - score) / 0.35 * 15.0), 2)
    if score <= 1.0:
        return round(max(0.0, 85.0 - (score - 0.85) / 0.15 * 70.0), 2)
    return round(max(0.0, 15.0 - (score - 1.0) / 0.2 * 15.0), 2)


def aggregate_binoculars_scores(scores: list[float], method: str | None = None) -> float:
    valid = [score for score in scores if not math.isnan(score)]
    if not valid:
        return float("nan")

    aggregation = (method or _aggregation_method()).lower()
    if aggregation == "median":
        return statistics.median(valid)
    if aggregation == "min":
        return min(valid)
    if aggregation == "mean":
        return statistics.mean(valid)

    quantile = 0.25 if aggregation == "p25" else 0.5
    sorted_scores = sorted(valid)
    index = _quantile_index(len(sorted_scores), quantile)
    return sorted_scores[index]


def _quantile_index(length: int, quantile: float) -> int:
    if length <= 1:
        return 0
    return min(length - 1, max(0, int((length - 1) * quantile)))


def cross_model_label(ai_signal: float) -> tuple[str, str]:
    if ai_signal >= 70:
        return "low", "Cross-model ratio suggests machine-generated phrasing"
    if ai_signal >= 40:
        return "medium", "Mixed cross-model predictability"
    return "high", "Less predictable to paired language models (more human-like)"


def build_cross_model_metric(chunks: list[str]) -> dict:
    chunk_scores = compute_binoculars_batch(chunks)
    aggregate_score = aggregate_binoculars_scores(chunk_scores)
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
        "chunk_scores": chunk_scores,
    }
