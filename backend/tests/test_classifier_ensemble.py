from app.services.scorer import aggregate_classifier_scores, merge_ensemble_probs


def test_merge_ensemble_mean(monkeypatch):
    monkeypatch.setenv("CLASSIFIER_ENSEMBLE", "mean")
    merged = merge_ensemble_probs([0.2, 0.4], [0.8, 0.0])
    assert merged == [0.5, 0.2]


def test_aggregate_classifier_p90():
    scores = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    assert aggregate_classifier_scores(scores, method="p90") == 90.0


def test_aggregate_classifier_max():
    scores = [0.12, 0.88, 0.44]
    assert aggregate_classifier_scores(scores, method="max") == 88.0
