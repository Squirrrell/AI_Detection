from typing import Literal

from pydantic import BaseModel, Field


class DetectRequest(BaseModel):
    text: str = Field(..., min_length=1)


class MetricDetail(BaseModel):
    score: float
    label: Literal["low", "medium", "high"]
    interpretation: str


class SentenceResult(BaseModel):
    index: int
    text: str
    ai_probability: float
    perplexity: float
    flags: list[str]
    pattern_ids: list[str] = Field(default_factory=list)
    highlight: Literal["ai", "humanized", "none"]


class HumanizerPatternSummary(BaseModel):
    pattern_id: str
    pattern_number: int
    name: str
    category: Literal["content", "language", "style", "communication", "filler"]
    count: int


class ScoreBreakdown(BaseModel):
    classifier: float
    classifier_primary: float | None = None
    classifier_secondary: float | None = None
    classifier_aggregation: str = "p90"
    perplexity: float
    burstiness: float
    humanizer: float
    weights: dict[str, float]


class ConfidenceDetail(BaseModel):
    level: Literal["low", "medium", "high"]
    label: str
    signal_spread: float
    disclaimer: str


class DetectResponse(BaseModel):
    ai_likelihood: float
    perplexity: MetricDetail
    burstiness: MetricDetail
    humanizer_flags: list[int]
    humanizer_summary: list[HumanizerPatternSummary] = Field(default_factory=list)
    score_breakdown: ScoreBreakdown
    confidence: ConfidenceDetail
    sentences: list[SentenceResult]
    word_count: int
    processing_ms: int


class FileDetectResponse(DetectResponse):
    filename: str
    file_type: str
    extracted_preview: str


class HealthResponse(BaseModel):
    status: str
    models_loaded: bool
