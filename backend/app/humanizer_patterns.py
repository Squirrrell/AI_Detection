"""Pattern registry aligned with blader/humanizer SKILL.md v2.8.2."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

SKILL_VERSION = "2.8.2"

PatternScope = Literal["sentence", "document"]
PatternCategory = Literal["content", "language", "style", "communication", "filler"]


@dataclass(frozen=True)
class HumanizerPattern:
    number: int
    id: str
    name: str
    weight: float
    phrases: tuple[str, ...] = ()
    regexes: tuple[re.Pattern[str], ...] = ()
    scope: PatternScope = "sentence"
    cluster_only: bool = False


def _rx(pattern: str, flags: int = re.IGNORECASE) -> re.Pattern[str]:
    return re.compile(pattern, flags)


# Synonym-cycling descriptor groups (pattern #11)
DESCRIPTOR_WORDS: frozenset[str] = frozenset(
    {
        "protagonist",
        "main character",
        "central figure",
        "hero",
        "lead",
        "individual",
        "person",
        "subject",
        "entity",
        "element",
        "component",
        "aspect",
        "factor",
        "feature",
        "characteristic",
    }
)

AI_VOCAB_WORDS: frozenset[str] = frozenset(
    {
        "actually",
        "additionally",
        "align with",
        "crucial",
        "delve",
        "emphasizing",
        "enduring",
        "enhance",
        "fostering",
        "garner",
        "highlight",
        "interplay",
        "intricate",
        "intricacies",
        "key",
        "landscape",
        "pivotal",
        "showcase",
        "tapestry",
        "testament",
        "underscore",
        "valuable",
        "vibrant",
    }
)

INVISIBLE_UNICODE_RE = _rx(r"[\u200B-\u200D\uFEFF\u2060]")

PATTERNS: tuple[HumanizerPattern, ...] = (
    HumanizerPattern(
        number=1,
        id="significance_inflation",
        name="Significance inflation",
        weight=1.2,
        phrases=(
            "stands as",
            "serves as",
            "is a testament",
            "testament to",
            "underscores",
            "highlights its importance",
            "highlights its significance",
            "reflects broader",
            "symbolizing",
            "symbolizing its",
            "contributing to the",
            "setting the stage for",
            "marking a pivotal",
            "shaping the",
            "represents a shift",
            "key turning point",
            "evolving landscape",
            "focal point",
            "indelible mark",
            "deeply rooted",
            "vital role",
            "significant role",
            "crucial role",
            "pivotal role",
            "key role",
            "key moment",
            "broader movement",
            "enduring legacy",
            "lasting impact",
        ),
    ),
    HumanizerPattern(
        number=2,
        id="notability_name_dropping",
        name="Notability name-dropping",
        weight=1.2,
        phrases=(
            "independent coverage",
            "local media outlets",
            "regional media outlets",
            "national media outlets",
            "written by a leading expert",
            "active social media presence",
            "widely cited in",
            "has been cited in",
            "cited in the new york times",
            "cited in the bbc",
        ),
        regexes=(
            _rx(
                r"\bcited in .{5,80}(?:,\s*.{3,40}){1,4}(?:,\s*and\s+.{3,40})?\b"
            ),
        ),
    ),
    HumanizerPattern(
        number=3,
        id="ing_analysis",
        name="Superficial -ing analyses",
        weight=0.9,
        regexes=(
            _rx(
                r"\b(highlighting|underscoring|emphasizing|ensuring|reflecting|"
                r"symbolizing|contributing to|cultivating|fostering|encompassing|showcasing)\b"
            ),
        ),
    ),
    HumanizerPattern(
        number=4,
        id="promotional_language",
        name="Promotional language",
        weight=1.2,
        phrases=(
            "boasts a",
            "vibrant",
            "rich cultural heritage",
            "rich history",
            "profound",
            "enhancing its",
            "showcasing",
            "exemplifies",
            "commitment to",
            "natural beauty",
            "nestled",
            "in the heart of",
            "groundbreaking",
            "renowned",
            "breathtaking",
            "must-visit",
            "must-see",
            "stunning",
            "simply divine",
            "unforgettable",
            "iconic",
            "beloved national treasure",
            "panoramic views",
        ),
    ),
    HumanizerPattern(
        number=5,
        id="vague_attributions",
        name="Vague attributions",
        weight=1.2,
        phrases=(
            "industry reports",
            "observers have cited",
            "experts argue",
            "experts believe",
            "some critics argue",
            "several sources",
            "several publications",
            "it is widely believed",
            "many believe",
            "plays a crucial role",
        ),
    ),
    HumanizerPattern(
        number=6,
        id="formulaic_challenges",
        name="Formulaic challenges",
        weight=1.2,
        phrases=(
            "despite its",
            "faces several challenges",
            "faces challenges typical",
            "despite these challenges",
            "challenges and legacy",
            "future outlook",
            "continues to thrive",
            "continues to grow",
            "challenges and future prospects",
        ),
    ),
    HumanizerPattern(
        number=7,
        id="ai_vocab",
        name="AI vocabulary",
        weight=1.0,
        phrases=tuple(sorted(AI_VOCAB_WORDS)),
    ),
    HumanizerPattern(
        number=8,
        id="copula_avoidance",
        name="Copula avoidance",
        weight=0.8,
        regexes=(
            _rx(
                r"\b(serves as|stands as|marks|represents|boasts|offers|functions as)\b"
            ),
            _rx(r"\bfeatures\s+(?:a|an|the|\d)\b"),
        ),
    ),
    HumanizerPattern(
        number=9,
        id="negative_parallel",
        name="Negative parallelisms",
        weight=1.0,
        regexes=(
            _rx(r"\bnot only\b.+\bbut\b"),
            _rx(r"\bit'?s not (?:just|only)\b"),
            _rx(r",\s*no\s+\w+(?:\s+\w+){0,3}\s*[.!?]?$"),
        ),
    ),
    HumanizerPattern(
        number=10,
        id="rule_of_three",
        name="Rule of three",
        weight=1.0,
        regexes=(
            _rx(
                r"\b(?:\w[\w'-]*(?:\s+\w[\w'-]*)?),\s+"
                r"(?:\w[\w'-]*(?:\s+\w[\w'-]*)?),\s+and\s+"
                r"(?:\w[\w'-]*(?:\s+\w[\w'-]*)?)\b"
            ),
        ),
    ),
    HumanizerPattern(
        number=11,
        id="synonym_cycle",
        name="Synonym cycling",
        weight=1.3,
    ),
    HumanizerPattern(
        number=12,
        id="false_range",
        name="False range",
        weight=1.0,
        regexes=(
            _rx(
                r"\bfrom (?!(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b)"
                r"(?!.*\bto \d+\b)[^.,;]{3,70}\bto\b[^.,;]{3,70}\b"
            ),
        ),
    ),
    HumanizerPattern(
        number=13,
        id="subjectless_fragment",
        name="Subjectless fragment",
        weight=0.9,
        phrases=(
            "no configuration file needed",
            "the results are preserved automatically",
            "not required",
            "automatically preserved",
        ),
        regexes=(
            _rx(r"^(?:No configuration|Without configuration|Automatically)\b", re.MULTILINE),
        ),
    ),
    HumanizerPattern(
        number=14,
        id="em_dash",
        name="Em/en dash overuse",
        weight=0.5,
        cluster_only=True,
        regexes=(
            _rx(r"[—–]|(?:^|[^\w])--(?:[^\w]|$)"),
        ),
    ),
    HumanizerPattern(
        number=15,
        id="boldface_overuse",
        name="Boldface overuse",
        weight=1.0,
        scope="document",
        regexes=(_rx(r"\*\*[^*\n]{1,80}\*\*"),),
    ),
    HumanizerPattern(
        number=16,
        id="inline_header_list",
        name="Inline-header list",
        weight=1.1,
        scope="document",
        regexes=(
            _rx(r"(?:^|\n)\s*[-*]\s+\*\*[^:]+:\*\*"),
        ),
    ),
    HumanizerPattern(
        number=17,
        id="title_case_heading",
        name="Title Case heading",
        weight=0.9,
        scope="document",
        regexes=(
            _rx(r"^#{1,6}\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+){2,}\s*$", re.MULTILINE),
        ),
    ),
    HumanizerPattern(
        number=18,
        id="emoji",
        name="Emoji decoration",
        weight=1.0,
        scope="document",
        regexes=(
            _rx(
                r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF]"
            ),
        ),
    ),
    HumanizerPattern(
        number=19,
        id="curly_quotes",
        name="Curly quotation marks",
        weight=0.4,
        cluster_only=True,
        regexes=(_rx(r"[\u201c\u201d\u2018\u2019]"),),
    ),
    HumanizerPattern(
        number=20,
        id="chatbot_artifact",
        name="Chatbot artifact",
        weight=1.3,
        phrases=(
            "i hope this helps",
            "of course!",
            "certainly!",
            "you're absolutely right",
            "would you like",
            "want me to",
            "want me to give examples",
            "should i continue",
            "let me know",
            "here is a",
            "here is an overview",
            "feel free to ask",
        ),
    ),
    HumanizerPattern(
        number=21,
        id="cutoff_disclaimer",
        name="Cutoff / gap-fill disclaimer",
        weight=1.2,
        phrases=(
            "as of my last",
            "up to my last training",
            "while specific details are limited",
            "while specific details are scarce",
            "based on available information",
            "not publicly available",
            "maintains a low profile",
            "keeps personal details private",
            "prefers to stay out of the spotlight",
            "it is believed that",
            "likely grew up",
            "likely studied",
            "not extensively documented",
            "readily available sources",
        ),
    ),
    HumanizerPattern(
        number=22,
        id="sycophantic_tone",
        name="Sycophantic tone",
        weight=1.2,
        phrases=(
            "great question",
            "excellent point",
            "that's an excellent",
            "that's a great",
            "you're absolutely right",
            "you make a great point",
        ),
    ),
    HumanizerPattern(
        number=23,
        id="filler_phrase",
        name="Filler phrase",
        weight=1.0,
        phrases=(
            "in order to",
            "due to the fact that",
            "at this point in time",
            "in the event that",
            "has the ability to",
            "it is important to note that",
            "for the purpose of",
            "in terms of",
        ),
    ),
    HumanizerPattern(
        number=24,
        id="excessive_hedging",
        name="Excessive hedging",
        weight=1.0,
        regexes=(
            _rx(
                r"\b(could|might|may|potentially|possibly)\b.{0,40}\b(could|might|may|potentially|possibly)\b"
            ),
        ),
    ),
    HumanizerPattern(
        number=25,
        id="generic_conclusion",
        name="Generic positive conclusion",
        weight=1.1,
        phrases=(
            "future looks bright",
            "exciting times lie ahead",
            "step in the right direction",
            "journey toward excellence",
            "memories to last a lifetime",
            "promises memories",
            "continues their journey",
            "place to fall in love with",
        ),
    ),
    HumanizerPattern(
        number=26,
        id="hyphenated_pairs",
        name="Hyphenated word pair overuse",
        weight=0.9,
        regexes=(
            _rx(
                r"\b(is|are|was|were|becomes|became|remains)\s+(?:\w+-){1,2}\w+\b"
            ),
        ),
    ),
    HumanizerPattern(
        number=27,
        id="persuasive_authority",
        name="Persuasive authority trope",
        weight=1.0,
        phrases=(
            "the real question is",
            "at its core",
            "in reality",
            "what really matters",
            "fundamentally",
            "the deeper issue",
            "the heart of the matter",
        ),
    ),
    HumanizerPattern(
        number=28,
        id="signposting",
        name="Signposting announcement",
        weight=1.1,
        phrases=(
            "let's dive in",
            "let's dive into",
            "let's explore",
            "let's break this down",
            "here's what you need to know",
            "now let's look at",
            "without further ado",
            "let me tell you",
        ),
    ),
    HumanizerPattern(
        number=29,
        id="fragmented_header",
        name="Fragmented header",
        weight=0.9,
        scope="document",
        regexes=(
            _rx(
                r"^#{1,6}\s+.+\n\n[A-Z][^\n.]{1,40}\.\s*\n\n",
                re.MULTILINE,
            ),
        ),
    ),
    HumanizerPattern(
        number=30,
        id="diff_anchored",
        name="Diff-anchored writing",
        weight=1.1,
        phrases=(
            "was added to replace",
            "was added to",
            "was replaced",
            "previously used to",
            "instead of iterating",
            "previous approach of",
            "replaces the previous",
        ),
    ),
    HumanizerPattern(
        number=31,
        id="staccato_drama",
        name="Staccato dramatic fragments",
        weight=1.1,
        scope="document",
        regexes=(
            _rx(
                r"(?:\b[A-Z][^.!?]{0,50}[.!?]\s*){2,}(?:No |Not |Never )",
                re.MULTILINE,
            ),
        ),
    ),
    HumanizerPattern(
        number=32,
        id="aphorism_formula",
        name="Aphorism formula",
        weight=1.0,
        regexes=(
            _rx(r"\b\w+\s+is the \w+ of \w+\b"),
            _rx(r"\bis not a \w+ but a \w+\b"),
            _rx(r"\bthe language of\b"),
            _rx(r"\bthe currency of\b"),
            _rx(r"\bthe architecture of\b"),
            _rx(r"\bbecomes a trap\b"),
        ),
    ),
    HumanizerPattern(
        number=33,
        id="rhetorical_opener",
        name="Conversational rhetorical opener",
        weight=1.0,
        regexes=(
            _rx(r"^(?:Honestly\?|Look,|Here's the thing|Let's be honest|Real talk)(?:\s|$)"),
        ),
    ),
)

PATTERN_BY_ID: dict[str, HumanizerPattern] = {p.id: p for p in PATTERNS}
CLUSTER_ONLY_IDS: frozenset[str] = frozenset(
    p.id for p in PATTERNS if p.cluster_only
)

# Extra high-weight signals (not in the 33-pattern SKILL list)
BYPASS_PATTERN = HumanizerPattern(
    number=0,
    id="bypass_tells",
    name="Humanization bypass tells",
    weight=2.0,
)
INVISIBLE_UNICODE_PATTERN = HumanizerPattern(
    number=0,
    id="invisible_unicode",
    name="Invisible Unicode bypass",
    weight=2.5,
)


def get_pattern_category(number: int) -> PatternCategory:
    if 1 <= number <= 6:
        return "content"
    if 7 <= number <= 13:
        return "language"
    if 20 <= number <= 22:
        return "communication"
    if 23 <= number <= 25:
        return "filler"
    return "style"


def get_pattern_meta(pattern_id: str) -> HumanizerPattern | None:
    return PATTERN_BY_ID.get(pattern_id)
