#!/usr/bin/env python3
"""Calibrate scoring weights from a labeled CSV dataset.

CSV format: text,label  (label: 0=human, 1=AI)

Usage:
  python scripts/calibrate_weights.py path/to/data.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.chunking import split_text_chunks
from app.humanizer_matcher import analyze_text
from app.routers.detect import split_sentences
from app.services.binoculars import build_cross_model_metric
from app.services.burstiness import build_burstiness_metric
from app.services.scorer import aggregate_classifier_scores, classify_ensemble_batch


def extract_features(text: str) -> list[float] | None:
    sentences = split_sentences(text)
    chunks = split_text_chunks(text)
    if len(sentences) < 2 or not chunks:
        return None

    chunk_primary, chunk_secondary, _ = classify_ensemble_batch(chunks)
    from app.services.scorer import merge_ensemble_probs

    chunk_ensemble = merge_ensemble_probs(chunk_primary, chunk_secondary)
    humanizer_results = analyze_text(sentences, text)
    cross_model_metric = build_cross_model_metric(chunks)
    burstiness_metric = build_burstiness_metric(sentences)

    classifier_mean = aggregate_classifier_scores(chunk_ensemble, method="p90")
    humanizer_score = min(
        100.0,
        sum(result["weight"] for result in humanizer_results) / max(len(sentences), 1) * 25,
    )

    return [
        classifier_mean,
        cross_model_metric["ai_signal"],
        burstiness_metric["ai_signal"],
        humanizer_score,
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Calibrate scoring weights from CSV")
    parser.add_argument("csv_path", type=Path, help="CSV with columns: text,label")
    args = parser.parse_args()

    try:
        from sklearn.linear_model import LogisticRegression
    except ImportError:
        print("Install scikit-learn: pip install scikit-learn", file=sys.stderr)
        sys.exit(1)

    from app.services.model_loader import load_models

    load_models()

    rows: list[tuple[list[float], int]] = []
    with args.csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            text = row.get("text", "").strip()
            label_raw = row.get("label", "").strip()
            if not text or label_raw not in {"0", "1"}:
                continue
            features = extract_features(text)
            if features is None:
                continue
            rows.append((features, int(label_raw)))

    if len(rows) < 10:
        print(f"Need at least 10 valid rows, got {len(rows)}", file=sys.stderr)
        sys.exit(1)

    x = [row[0] for row in rows]
    y = [row[1] for row in rows]

    model = LogisticRegression(max_iter=1000)
    model.fit(x, y)

    coefs = model.coef_[0]
    total = sum(abs(coef) for coef in coefs) or 1.0
    weights = {
        "classifier": abs(coefs[0]) / total,
        "perplexity": abs(coefs[1]) / total,
        "burstiness": abs(coefs[2]) / total,
        "humanizer": abs(coefs[3]) / total,
    }

    print("# Recommended weights (paste into .env or docker-compose)")
    print(f"WEIGHT_CLASSIFIER={weights['classifier']:.4f}")
    print(f"WEIGHT_PERPLEXITY={weights['perplexity']:.4f}")
    print(f"WEIGHT_BURSTINESS={weights['burstiness']:.4f}")
    print(f"WEIGHT_HUMANIZER={weights['humanizer']:.4f}")
    print(f"\n# Trained on {len(rows)} samples, accuracy={model.score(x, y):.3f}")


if __name__ == "__main__":
    main()
