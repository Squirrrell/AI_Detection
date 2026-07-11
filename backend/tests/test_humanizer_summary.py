from app.humanizer_matcher import analyze_text
from app.services.humanizer_summary import build_humanizer_summary
from tests.fixtures.humanizer_before_examples import LISBON_BEFORE


def _sentences(text: str) -> list[str]:
    parts = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    return [f"{part}." for part in parts]


def test_build_humanizer_summary_counts_patterns():
    sentences = _sentences(LISBON_BEFORE)
    results = analyze_text(sentences, LISBON_BEFORE)
    summary = build_humanizer_summary(results)

    assert len(summary) >= 3
    assert all(item.count >= 1 for item in summary)
    assert summary[0].count >= summary[-1].count


def test_summary_categories_are_valid():
    sentences = _sentences(LISBON_BEFORE)
    results = analyze_text(sentences, LISBON_BEFORE)
    summary = build_humanizer_summary(results)

    valid = {"content", "language", "style", "communication", "filler"}
    assert all(item.category in valid for item in summary)


def test_unflagged_patterns_excluded():
    results = [
        {"flagged": False, "pattern_ids": ["promotional_language"], "weight": 0, "flags": []},
        {"flagged": True, "pattern_ids": ["ai_vocab"], "weight": 1.0, "flags": ["#7 AI vocabulary"]},
    ]
    summary = build_humanizer_summary(results)
    assert len(summary) == 1
    assert summary[0].pattern_id == "ai_vocab"
