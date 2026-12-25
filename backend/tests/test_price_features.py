import os
import sys

import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ml.price_pipeline import FEATURE_COLS, engineer_features, generate_synthetic_price_history


def test_price_features_do_not_use_the_target():
    data = generate_synthetic_price_history(100)
    original = engineer_features(data)
    changed = data.copy()
    changed.loc[80, "price"] *= 10
    modified = engineer_features(changed)
    date = pd.to_datetime(data.loc[80, "date"])
    before = original.loc[pd.to_datetime(original["date"]) == date, FEATURE_COLS]
    after = modified.loc[pd.to_datetime(modified["date"]) == date, FEATURE_COLS]
    assert before.reset_index(drop=True).equals(after.reset_index(drop=True))
