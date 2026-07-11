"""Rule-based humanizer / AI-writing pattern matcher aligned with blader/humanizer."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.humanizer_patterns import (
    AI_VOCAB_WORDS,
    BYPASS_PATTERN,
    CLUSTER_ONLY_IDS,
    DESCRIPTOR_WORDS,
    INVISIBLE_UNICODE_PATTERN,
    INVISIBLE_UNICODE_RE,
    PATTERNS,
    HumanizerPattern,
)

EM_DASH_RE = re.compile(r"[—–]|(?:^|[^\w])--(?:[^\w]|$)")


@dataclass
class PatternHit:
    pattern_id: str
    pattern_number: int
    reason: str
    weight: float
    cluster_only: bool = False


@dataclass
class SentenceMatch:
    index: int
    hits: list[PatternHit] = field(default_factory=list)

    @property
    def raw_weight(self) -> float:
        return sum(h.weight for h in self.hits)

    @property
    def pattern_ids(self) -> list[str]:
        return [h.pattern_id for h in self.hits]

    @property
    def is_flagged(self) -> bool:
        return _is_flagged(self.hits)

    @property
    def effective_hits(self) -> list[PatternHit]:
        if not self.is_flagged:
            return []
        return self.hits

    @property
    def weight(self) -> float:
        return round(sum(h.weight for h in self.effective_hits), 2)

    @property
    def flags(self) -> list[str]:
        return [h.reason for h in self.effective_hits]


def _format_reason(pattern: HumanizerPattern, detail: str) -> str:
    return f"#{pattern.number} {pattern.name}: {detail}"


def _phrase_hit(pattern: HumanizerPattern, phrase: str) -> PatternHit:
    return PatternHit(
        pattern_id=pattern.id,
        pattern_number=pattern.number,
        reason=_format_reason(pattern, f"'{phrase}'"),
        weight=pattern.weight,
        cluster_only=pattern.cluster_only,
    )


def _regex_hit(pattern: HumanizerPattern, match: re.Match[str]) -> PatternHit:
    return PatternHit(
        pattern_id=pattern.id,
        pattern_number=pattern.number,
        reason=_format_reason(pattern, f"'{match.group(0).strip()}'"),
        weight=pattern.weight,
        cluster_only=pattern.cluster_only,
    )


def _match_phrases(text: str, pattern: HumanizerPattern) -> list[PatternHit]:
    hits: list[PatternHit] = []
    lower = text.lower()
    for phrase in pattern.phrases:
        if " " in phrase:
            if phrase in lower:
                hits.append(_phrase_hit(pattern, phrase))
        elif re.search(rf"\b{re.escape(phrase)}\b", lower):
            hits.append(_phrase_hit(pattern, phrase))
    return hits


def _match_regexes(text: str, pattern: HumanizerPattern) -> list[PatternHit]:
    hits: list[PatternHit] = []
    seen: set[str] = set()
    for regex in pattern.regexes:
        for match in regex.finditer(text):
            snippet = match.group(0).strip()
            if snippet in seen:
                continue
            seen.add(snippet)
            hits.append(_regex_hit(pattern, match))
    return hits


def _match_ai_vocab(text: str, pattern: HumanizerPattern) -> list[PatternHit]:
    hits: list[PatternHit] = []
    lower = text.lower()
    for word in AI_VOCAB_WORDS:
        if " " in word:
            if word in lower:
                hits.append(_phrase_hit(pattern, word))
        elif re.search(rf"\b{re.escape(word)}\b", lower):
            hits.append(_phrase_hit(pattern, word))
    return hits


def _match_synonym_cycle(sentences: list[str], index: int, pattern: HumanizerPattern) -> list[PatternHit]:
    window = sentences[max(0, index - 1) : index + 2]
    combined = " ".join(window).lower()
    found = [d for d in DESCRIPTOR_WORDS if d in combined]
    if len(found) >= 3:
        return [
            PatternHit(
                pattern_id=pattern.id,
                pattern_number=pattern.number,
                reason=_format_reason(
                    pattern,
                    "elegant variation across nearby sentences",
                ),
                weight=pattern.weight,
                cluster_only=pattern.cluster_only,
            )
        ]
    return []


def _match_pattern_on_text(
    text: str,
    pattern: HumanizerPattern,
    sentences: list[str] | None = None,
    index: int | None = None,
) -> list[PatternHit]:
    if pattern.id == "synonym_cycle":
        if sentences is None or index is None:
            return []
        return _match_synonym_cycle(sentences, index, pattern)
    if pattern.id == "ai_vocab":
        return _match_ai_vocab(text, pattern)

    hits: list[PatternHit] = []
    hits.extend(_match_phrases(text, pattern))
    hits.extend(_match_regexes(text, pattern))
    return hits


def _match_document_patterns(full_text: str) -> list[PatternHit]:
    hits: list[PatternHit] = []
    for pattern in PATTERNS:
        if pattern.scope != "document":
            continue
        if pattern.id == "boldface_overuse":
            bold_count = len(re.findall(r"\*\*[^*\n]{1,80}\*\*", full_text))
            if bold_count >= 3:
                hits.append(
                    PatternHit(
                        pattern_id=pattern.id,
                        pattern_number=pattern.number,
                        reason=_format_reason(
                            pattern,
                            f"{bold_count} boldface segments detected",
                        ),
                        weight=pattern.weight,
                        cluster_only=pattern.cluster_only,
                    )
                )
            continue
        hits.extend(_match_pattern_on_text(full_text, pattern))
    return hits


def _find_invisible_unicode(text: str) -> list[PatternHit]:
    if INVISIBLE_UNICODE_RE.search(text):
        return [
            PatternHit(
                pattern_id=INVISIBLE_UNICODE_PATTERN.id,
                pattern_number=0,
                reason=(
                    f"#{INVISIBLE_UNICODE_PATTERN.id}: "
                    "Invisible Unicode character (possible humanization bypass)"
                ),
                weight=INVISIBLE_UNICODE_PATTERN.weight,
                cluster_only=False,
            )
        ]
    return []


def _detect_bypass_tells(full_text: str, sentences: list[str]) -> list[PatternHit]:
    word_count = len(re.findall(r"\b\w+\b", full_text))
    has_dashes = bool(EM_DASH_RE.search(full_text))
    ai_vocab_count = sum(1 for w in AI_VOCAB_WORDS if w in full_text.lower())

    counts = [len(re.findall(r"\b\w+\b", s)) for s in sentences if s.strip()]
    alternation = False
    if len(counts) >= 4:
        diffs = [abs(counts[i] - counts[i + 1]) for i in range(len(counts) - 1)]
        alternation = sum(1 for d in diffs if d >= 8) >= len(diffs) // 2

    if word_count > 120 and not has_dashes and ai_vocab_count <= 1 and alternation:
        return [
            PatternHit(
                pattern_id=BYPASS_PATTERN.id,
                pattern_number=0,
                reason=(
                    f"#{BYPASS_PATTERN.id}: "
                    "scrubbed AI vocabulary with artificial rhythm"
                ),
                weight=BYPASS_PATTERN.weight,
                cluster_only=False,
            )
        ]
    return []


def _is_flagged(hits: list[PatternHit]) -> bool:
    if not hits:
        return False

    distinct_ids = {h.pattern_id for h in hits}
    non_cluster = [h for h in hits if h.pattern_id not in CLUSTER_ONLY_IDS]

    if any(h.weight >= 1.2 for h in non_cluster):
        return True
    if sum(h.weight for h in hits) >= 2.0:
        return True
    if len(distinct_ids) >= 2:
        return True
    return False


def match_sentence(sentences: list[str], index: int, full_text: str) -> SentenceMatch:
    text = sentences[index]
    hits: list[PatternHit] = []

    for pattern in PATTERNS:
        if pattern.scope != "sentence":
            continue
        hits.extend(_match_pattern_on_text(text, pattern, sentences, index))

    hits.extend(_find_invisible_unicode(text))

    if index == 0:
        hits.extend(_match_document_patterns(full_text))
        hits.extend(_detect_bypass_tells(full_text, sentences))

    return SentenceMatch(index=index, hits=hits)


def analyze_text(sentences: list[str], full_text: str) -> list[dict]:
    results: list[dict] = []
    for idx in range(len(sentences)):
        match = match_sentence(sentences, idx, full_text)
        results.append(
            {
                "index": idx,
                "weight": match.weight,
                "flags": match.flags,
                "pattern_ids": match.pattern_ids,
                "flagged": match.is_flagged,
            }
        )
    return results
