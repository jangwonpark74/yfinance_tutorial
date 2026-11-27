"""Feature dates, outcome dates and time-ordered splits for the financial ML labs."""

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import quant_input as q

FEATURES = ["SPY 1d %", "SPY 5d %", "SPY 20d vol %", "TLT 5d %"]
TARGET = "Next SPY %"


def dataset(frame):
    prices = q.prices(frame)
    daily = 100 * prices.SPY.pct_change(fill_method=None)
    rows = pd.DataFrame(
        {
            "SPY 1d %": daily,
            "SPY 5d %": 100 * prices.SPY.pct_change(5, fill_method=None),
            "SPY 20d vol %": daily.rolling(20).std(),
            "TLT 5d %": 100 * prices.TLT.pct_change(5, fill_method=None),
            "Trailing abs %": daily.abs().rolling(20).mean(),
            TARGET: daily.shift(-1),
            "Outcome date": prices.index.to_series().shift(-1),
        }
    )
    # Drop only the rolling warm-up and final unlabeled day; q.prices rejects input gaps.
    return rows.dropna()


def split(rows, start=None, size=None):
    """Default: last quarter of eligible feature dates. Purge boundary-touching labels."""
    start = 3 * len(rows) // 4 if start is None else start
    test = rows.iloc[start:] if size is None else rows.iloc[start : start + size]
    if test.empty:
        raise ValueError("need a nonempty chronological test window")
    train = rows.loc[rows["Outcome date"] < test.index[0]]
    if len(train) < 20:
        raise ValueError("need at least 20 training rows with known outcomes")
    return train, test


def up_probability(train, test):
    up = train[TARGET].gt(0)
    if up.nunique() != 2:
        raise ValueError(
            "logistic regression needs both up and non-up training outcomes"
        )
    model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=500))
    model.fit(train[FEATURES], up)
    return pd.Series(model.predict_proba(test[FEATURES])[:, 1], index=test.index)
