from app.services.scorer import aggregate_ai_likelihood, build_response, merge_ensemble_probs


def test_aggregate_uses_custom_weights():
    score = aggregate_ai_likelihood(
        classifier_mean=80,
        perplexity_ai_signal=60,
        burstiness_ai_signal=40,
        humanizer_score=20,
        weights={
            "classifier": 1.0,
            "perplexity": 0.0,
            "burstiness": 0.0,
            "humanizer": 0.0,
        },
    )
    assert score == 80.0


def test_merge_ensemble_max():
    merged = merge_ensemble_probs([0.2, 0.7], [0.8, 0.3])
    assert merged == [0.8, 0.7]


def test_build_response_includes_new_fields():
    humanizer_results = [
        {
            "index": 0,
            "weight": 1.2,
            "flags": ["#4 Promotional language: 'vibrant'"],
            "pattern_ids": ["promotional_language"],
            "flagged": True,
        }
    ]
    response = build_response(
        sentences=["This vibrant town showcases innovation."],
        classifier_probs=[0.75],
        perplexities=[0.92],
        humanizer_results=humanizer_results,
        cross_model_metric={
            "score": 0.92,
            "label": "medium",
            "interpretation": "Mixed cross-model predictability",
            "ai_signal": 55.0,
        },
        burstiness_metric={
            "score": 0.25,
            "label": "low",
            "interpretation": "Uniform rhythm",
            "ai_signal": 75.0,
        },
        word_count=6,
        processing_ms=100,
        document_classifier_score=82.0,
        classifier_primary_score=75.0,
        classifier_secondary_score=82.0,
        classifier_aggregation="p90",
    )

    assert response.score_breakdown.classifier == 82.0
    assert response.score_breakdown.classifier_primary == 75.0
    assert response.score_breakdown.classifier_secondary == 82.0
    assert response.confidence.level in {"low", "medium", "high"}
    assert len(response.humanizer_summary) == 1
    assert response.humanizer_summary[0].pattern_id == "promotional_language"
