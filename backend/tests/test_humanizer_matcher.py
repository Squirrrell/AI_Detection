import pytest

from app.humanizer_matcher import analyze_text, match_sentence
from tests.fixtures.humanizer_before_examples import (
    BEFORE_EXAMPLES,
    CLEAN_EM_DASH_ONLY,
    CLUSTER_SENTENCE,
    LISBON_BEFORE,
)


def _sentences(text: str) -> list[str]:
    parts = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    if not parts:
        return [text]
    return [f"{part}." for part in parts]


DOCUMENT_LEVEL_PATTERN_IDS = frozenset(
    {
        "boldface_overuse",
        "inline_header_list",
        "title_case_heading",
        "fragmented_header",
        "staccato_drama",
        "emoji",
    }
)


def _prepare_example(pattern_id: str, before_text: str) -> tuple[list[str], str]:
    if pattern_id in DOCUMENT_LEVEL_PATTERN_IDS:
        return [before_text], before_text
    sentences = _sentences(before_text)
    return sentences, " ".join(sentences)


@pytest.mark.parametrize("pattern_id,before_text", BEFORE_EXAMPLES.items())
def test_detects_skill_before_example(pattern_id: str, before_text: str):
    sentences, full_text = _prepare_example(pattern_id, before_text)

    results = analyze_text(sentences, full_text)
    all_pattern_ids = {
        pid for result in results for pid in result["pattern_ids"]
    }

    assert pattern_id in all_pattern_ids, (
        f"Expected pattern '{pattern_id}' in {all_pattern_ids} for: {before_text[:80]!r}..."
    )


def test_invisible_unicode_detection():
    text = "This text has a hidden\u200bcharacter inside it for bypass."
    sentences = [text]
    result = match_sentence(sentences, 0, text)
    assert any(h.pattern_id == "invisible_unicode" for h in result.hits)
    assert result.is_flagged


def test_cluster_only_em_dash_not_flagged_alone():
    sentences = [CLEAN_EM_DASH_ONLY]
    result = match_sentence(sentences, 0, CLEAN_EM_DASH_ONLY)
    assert any(h.pattern_id == "em_dash" for h in result.hits)
    assert not result.is_flagged
    assert result.flags == []


def test_cluster_triggers_with_multiple_tells():
    sentences = [CLUSTER_SENTENCE]
    result = match_sentence(sentences, 0, CLUSTER_SENTENCE)
    assert result.is_flagged
    assert len({h.pattern_id for h in result.hits}) >= 2


def test_lisbon_before_produces_multiple_patterns():
    sentences = _sentences(LISBON_BEFORE)
    results = analyze_text(sentences, LISBON_BEFORE)
    all_pattern_ids = {pid for r in results for pid in r["pattern_ids"]}
    assert len(all_pattern_ids) >= 8


def test_analyze_text_returns_pattern_ids():
    sentences = [
        "Let's dive in and explore the vibrant tapestry of innovation.",
        "Additionally, this underscores the pivotal role of technology.",
    ]
    results = analyze_text(sentences, " ".join(sentences))
    assert len(results) == 2
    assert results[0]["pattern_ids"]
    assert results[0]["flags"]
    assert results[0]["flagged"] is True


def test_significance_inflation_weight_when_flagged():
    text = "This stands as a testament to the evolving landscape of science."
    sentences = [text]
    result = match_sentence(sentences, 0, text)
    assert result.is_flagged
    assert result.weight >= 2.0
