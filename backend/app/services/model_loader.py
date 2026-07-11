import logging
import os
import re
import unicodedata
from dataclasses import dataclass

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline

logger = logging.getLogger(__name__)

DEFAULT_DETECTOR_MODEL = "fakespot-ai/roberta-base-ai-text-detection-v1"
DEFAULT_SECONDARY_DETECTOR_MODEL = "openai-community/roberta-base-openai-detector"
DEFAULT_BINOCULARS_OBSERVER = "HuggingFaceTB/SmolLM2-360M-Instruct"
DEFAULT_BINOCULARS_PERFORMER = "HuggingFaceTB/SmolLM2-360M"

AI_LABELS = frozenset(
    {
        "FAKE",
        "AI",
        "LABEL_1",
        "AI-GENERATED",
        "GENERATED",
        "MACHINE",
    }
)
HUMAN_LABELS = frozenset(
    {
        "REAL",
        "HUMAN",
        "LABEL_0",
        "HUMAN-WRITTEN",
        "ORIGINAL",
    }
)


@dataclass
class ModelBundle:
    device: str
    detector_model: str
    secondary_detector_model: str
    classifier_pipeline: object
    secondary_classifier_pipeline: object | None
    binoculars_observer_model: str
    binoculars_performer_model: str
    observer_model: AutoModelForCausalLM
    performer_model: AutoModelForCausalLM
    binoculars_tokenizer: AutoTokenizer

    @property
    def roberta_pipeline(self) -> object:
        """Backward-compatible alias."""
        return self.classifier_pipeline


_models: ModelBundle | None = None


def get_detector_model_name() -> str:
    return os.getenv("DETECTOR_MODEL", DEFAULT_DETECTOR_MODEL)


def get_secondary_detector_model_name() -> str | None:
    raw = os.getenv("SECONDARY_DETECTOR_MODEL", DEFAULT_SECONDARY_DETECTOR_MODEL)
    return raw.strip() or None


def get_binoculars_observer_name() -> str:
    return os.getenv("BINOCULARS_OBSERVER", DEFAULT_BINOCULARS_OBSERVER)


def get_binoculars_performer_name() -> str:
    return os.getenv("BINOCULARS_PERFORMER", DEFAULT_BINOCULARS_PERFORMER)


def clean_text(text: str) -> str:
    """Normalize text before classification (Fakespot-style preprocessing)."""
    if not text:
        return text

    cleaned = unicodedata.normalize("NFKC", text)
    cleaned = cleaned.replace("\u2018", "'").replace("\u2019", "'")
    cleaned = cleaned.replace("\u201c", '"').replace("\u201d", '"')
    cleaned = cleaned.replace("\u2013", "-").replace("\u2014", "-")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def ai_probability_from_result(label: str, score: float) -> float:
    """Map classifier label/score to P(AI-generated)."""
    normalized = label.upper().strip()
    clamped = max(0.0, min(1.0, float(score)))

    if normalized in AI_LABELS or "AI" in normalized or normalized == "FAKE":
        return round(clamped, 4)
    if normalized in HUMAN_LABELS or "HUMAN" in normalized or normalized == "REAL":
        return round(1.0 - clamped, 4)

    return round(clamped, 4)


def get_device() -> str:
    requested = os.getenv("DEVICE", "cuda")
    if requested == "cuda" and torch.cuda.is_available():
        return "cuda"
    if requested == "cuda":
        logger.warning("DEVICE=cuda requested but CUDA is not available; falling back to CPU.")
    return "cpu"


def _load_causal_lm(model_name: str, device: str) -> AutoModelForCausalLM:
    model = AutoModelForCausalLM.from_pretrained(model_name)
    model.eval()
    model.to(device)
    return model


def load_models() -> ModelBundle:
    global _models
    if _models is not None:
        return _models

    device = get_device()
    if device == "cuda":
        logger.info("Using GPU: %s", torch.cuda.get_device_name(0))
    else:
        logger.info("Using CPU for inference")

    detector_model = get_detector_model_name()
    secondary_detector_model = get_secondary_detector_model_name()
    observer_name = get_binoculars_observer_name()
    performer_name = get_binoculars_performer_name()

    classifier_pipeline = pipeline(
        "text-classification",
        model=detector_model,
        device=0 if device == "cuda" else -1,
        truncation=True,
        max_length=512,
    )

    secondary_classifier_pipeline = None
    if secondary_detector_model:
        secondary_classifier_pipeline = pipeline(
            "text-classification",
            model=secondary_detector_model,
            device=0 if device == "cuda" else -1,
            truncation=True,
            max_length=512,
        )

    binoculars_tokenizer = AutoTokenizer.from_pretrained(observer_name)
    if binoculars_tokenizer.pad_token is None:
        binoculars_tokenizer.pad_token = binoculars_tokenizer.eos_token

    observer_model = _load_causal_lm(observer_name, device)
    performer_model = _load_causal_lm(performer_name, device)

    _models = ModelBundle(
        device=device,
        detector_model=detector_model,
        secondary_detector_model=secondary_detector_model or "",
        classifier_pipeline=classifier_pipeline,
        secondary_classifier_pipeline=secondary_classifier_pipeline,
        binoculars_observer_model=observer_name,
        binoculars_performer_model=performer_name,
        observer_model=observer_model,
        performer_model=performer_model,
        binoculars_tokenizer=binoculars_tokenizer,
    )
    return _models


def get_models() -> ModelBundle:
    if _models is None:
        raise RuntimeError("Models not loaded. Call load_models() at startup.")
    return _models


def models_loaded() -> bool:
    return _models is not None
