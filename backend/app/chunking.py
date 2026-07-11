"""Token-aware text chunking for document-level detection."""

from __future__ import annotations

import os

from app.services.model_loader import clean_text, get_models

DEFAULT_MAX_TOKENS = 384
DEFAULT_OVERLAP = 64
MIN_CHUNK_TOKENS = 32


def _chunk_settings() -> tuple[int, int]:
    try:
        max_tokens = int(os.getenv("CHUNK_MAX_TOKENS", DEFAULT_MAX_TOKENS))
    except ValueError:
        max_tokens = DEFAULT_MAX_TOKENS
    try:
        overlap = int(os.getenv("CHUNK_OVERLAP", DEFAULT_OVERLAP))
    except ValueError:
        overlap = DEFAULT_OVERLAP
    return max(64, max_tokens), max(0, min(overlap, max_tokens // 2))


def split_text_chunks(
    text: str,
    max_tokens: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    """Split text into overlapping token chunks for classifiers and Binoculars."""
    models = get_models()
    tokenizer = models.binoculars_tokenizer
    cleaned = clean_text(text)
    if not cleaned:
        return []

    chunk_max, chunk_overlap = _chunk_settings()
    if max_tokens is not None:
        chunk_max = max(64, max_tokens)
    if overlap is not None:
        chunk_overlap = max(0, min(overlap, chunk_max // 2))

    token_ids = tokenizer.encode(cleaned, add_special_tokens=False)
    if len(token_ids) <= chunk_max:
        return [cleaned]

    chunks: list[str] = []
    step = max(1, chunk_max - chunk_overlap)
    for start in range(0, len(token_ids), step):
        end = start + chunk_max
        chunk_ids = token_ids[start:end]
        if len(chunk_ids) < MIN_CHUNK_TOKENS:
            break
        chunk_text = tokenizer.decode(chunk_ids, skip_special_tokens=True).strip()
        if chunk_text:
            chunks.append(chunk_text)
        if end >= len(token_ids):
            break

    return chunks if chunks else [cleaned]
