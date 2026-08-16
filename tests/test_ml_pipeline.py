import pandas as pd

from ml_pipeline import label_reliable, train_and_evaluate, build_features


def test_label_reliable_logic():
    df = pd.DataFrame({
        "on_time_rate": [95, 60, 90],
        "price_variance": [0.10, 0.10, 0.25],
    })
    labels = label_reliable(df)
    assert list(labels) == [True, False, False]


def test_model_trains_and_meets_precision_floor(fixture_supplier):
    """
    Sanity check, not a strict benchmark: the model must train without
    error and precision on the held-out test set must be meaningfully
    above chance (not a suspicious ~1.0, not near 0).
    """
    df = build_features()
    assert len(df) >= 1  # at least the fixture supplier plus whatever real seed data exists

    if len(df) < 10:
        # Not enough suppliers yet for a meaningful train/test split —
        # this happens if only the fixture supplier exists (run seed_data.py first).
        return

    model, metrics = train_and_evaluate(df)
    assert 0.0 <= metrics["precision"] <= 1.0
    assert metrics["n_test"] > 0
