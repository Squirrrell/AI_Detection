import re
import statistics


def sentence_word_counts(sentences: list[str]) -> list[int]:
    return [len(re.findall(r"\b\w+\b", s)) for s in sentences if s.strip()]


def compute_burstiness(sentences: list[str]) -> float:
    counts = sentence_word_counts(sentences)
    if len(counts) < 2:
        return 0.0

    mean_count = statistics.mean(counts)
    if mean_count == 0:
        return 0.0

    stdev = statistics.stdev(counts)
    return round(stdev / mean_count, 3)


def burstiness_to_ai_signal(burstiness: float) -> float:
    """Low burstiness (uniform rhythm) suggests AI-generated text."""
    clamped = max(0.0, min(1.0, burstiness))
    normalized = 1.0 - clamped
    return round(normalized * 100, 2)


def burstiness_label(score: float) -> tuple[str, str]:
    if score < 0.3:
        return "low", "Uniform sentence rhythm"
    if score < 0.6:
        return "medium", "Moderate sentence length variation"
    return "high", "High variation in sentence structure"


def build_burstiness_metric(sentences: list[str]) -> dict:
    score = compute_burstiness(sentences)
    ai_signal = burstiness_to_ai_signal(score)
    label, interpretation = burstiness_label(score)
    return {
        "score": score,
        "label": label,
        "interpretation": interpretation,
        "ai_signal": ai_signal,
    }
