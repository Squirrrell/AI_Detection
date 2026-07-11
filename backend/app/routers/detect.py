import asyncio
import re
import time

import nltk
from fastapi import APIRouter, HTTPException, Request, UploadFile

from app.chunking import split_text_chunks
from app.humanizer_matcher import analyze_text
from app.schemas import DetectRequest, DetectResponse, FileDetectResponse
from app.services.binoculars import build_cross_model_metric
from app.services.burstiness import build_burstiness_metric
from app.services.file_parser import build_preview, extract_text, file_type_label, get_extension
from app.services.perplexity import compute_perplexities
from app.services.scorer import (
    _aggregation_method,
    aggregate_classifier_scores,
    build_response,
    classify_ensemble_batch,
    merge_ensemble_probs,
)

router = APIRouter(prefix="/api", tags=["detection"])

MIN_WORDS = 150


def count_words(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def split_sentences(text: str) -> list[str]:
    try:
        sentences = nltk.sent_tokenize(text.strip())
    except LookupError:
        nltk.download("punkt_tab", quiet=True)
        sentences = nltk.sent_tokenize(text.strip())
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def run_detection(text: str) -> DetectResponse:
    word_count = count_words(text)
    if word_count < MIN_WORDS:
        raise HTTPException(
            status_code=422,
            detail=f"Text must contain at least {MIN_WORDS} words (got {word_count}).",
        )

    start = time.perf_counter()
    sentences = split_sentences(text)
    chunks = split_text_chunks(text)

    if not sentences:
        raise HTTPException(status_code=422, detail="Could not extract any sentences from the text.")

    chunk_primary, chunk_secondary, _chunk_ensemble = classify_ensemble_batch(chunks)
    _sentence_primary, _sentence_secondary, sentence_ensemble = classify_ensemble_batch(sentences)

    cross_model_scores = compute_perplexities(sentences)
    cross_model_metric = build_cross_model_metric(chunks)
    humanizer_results = analyze_text(sentences, text)
    burstiness_metric = build_burstiness_metric(sentences)

    aggregation = _aggregation_method()
    document_classifier_score = aggregate_classifier_scores(
        merge_ensemble_from_parts(chunk_primary, chunk_secondary),
        method=aggregation,
    )
    classifier_primary_score = aggregate_classifier_scores(chunk_primary, method=aggregation)
    classifier_secondary_score = (
        aggregate_classifier_scores(chunk_secondary, method=aggregation)
        if chunk_secondary
        else None
    )

    processing_ms = int((time.perf_counter() - start) * 1000)

    return build_response(
        sentences=sentences,
        classifier_probs=sentence_ensemble,
        perplexities=cross_model_scores,
        humanizer_results=humanizer_results,
        cross_model_metric=cross_model_metric,
        burstiness_metric=burstiness_metric,
        word_count=word_count,
        processing_ms=processing_ms,
        document_classifier_score=document_classifier_score,
        classifier_primary_score=classifier_primary_score,
        classifier_secondary_score=classifier_secondary_score,
        classifier_aggregation=aggregation,
    )


def merge_ensemble_from_parts(primary: list[float], secondary: list[float]) -> list[float]:
    if not secondary:
        return primary
    return merge_ensemble_probs(primary, secondary)


@router.post("/detect", response_model=DetectResponse)
async def detect(request: DetectRequest, req: Request) -> DetectResponse:
    if not getattr(req.app.state, "models_ready", False):
        raise HTTPException(status_code=503, detail="Models are still loading. Please retry shortly.")

    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, run_detection, request.text)


def run_file_detection(filename: str | None, content: bytes) -> FileDetectResponse:
    try:
        text = extract_text(filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    result = run_detection(text)
    ext = get_extension(filename)

    return FileDetectResponse(
        **result.model_dump(),
        filename=filename or "document",
        file_type=file_type_label(ext),
        extracted_preview=build_preview(text),
    )


@router.post("/detect/file", response_model=FileDetectResponse)
async def detect_file(file: UploadFile, req: Request) -> FileDetectResponse:
    if not getattr(req.app.state, "models_ready", False):
        raise HTTPException(status_code=503, detail="Models are still loading. Please retry shortly.")

    content = await file.read()
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, run_file_detection, file.filename, content)
