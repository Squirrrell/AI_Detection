"""Document-level humanizer pattern aggregation."""

from __future__ import annotations

from collections import Counter

from app.humanizer_patterns import PATTERN_BY_ID, get_pattern_category
from app.schemas import HumanizerPatternSummary

CATEGORY_LABELS = {
    "content": "Content",
    "language": "Language",
    "style": "Style",
    "communication": "Communication",
    "filler": "Filler & hedging",
}


def build_humanizer_summary(humanizer_results: list[dict]) -> list[HumanizerPatternSummary]:
    counts: Counter[str] = Counter()

    for result in humanizer_results:
        if not result.get("flagged"):
            continue
        for pattern_id in result.get("pattern_ids", []):
            if pattern_id in ("bypass_tells", "invisible_unicode"):
                continue
            if pattern_id in PATTERN_BY_ID:
                counts[pattern_id] += 1

    summaries: list[HumanizerPatternSummary] = []
    for pattern_id, count in counts.most_common():
        meta = PATTERN_BY_ID[pattern_id]
        summaries.append(
            HumanizerPatternSummary(
                pattern_id=pattern_id,
                pattern_number=meta.number,
                name=meta.name,
                category=get_pattern_category(meta.number),
                count=count,
            )
        )

    return summaries
