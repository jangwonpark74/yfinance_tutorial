"""Distinguish training fit from holdout skill

Does yesterday’s return improve a one-step forecast relative to a frozen training mean?

Read the saved adjusted closes for SPY in date order.
Fit a simple lagged-return regression on the first chronological half and score both halves against one fixed baseline.

Replace the chronological split with a random one. What information about future regimes can leak into training?

This prediction uses a prior close to forecast a later return. It does not model a trading fill or profit.

Theory
------
Predicting tomorrow with a fitted intercept and slope on today’s return must improve on
something available at the time. Here the rival always predicts the training mean, including
on later dates; it does not get to know the test mean. Relative R² is one minus the ratio of
the model’s squared errors to that rival’s on the same rows. If the model’s sum were 12
against the rival’s 10, the score would be −0.20: a valid forecast result, not a broken
regression.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + forecast holdout",
    "Distinguish training fit from holdout skill",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    r = q.returns(frame)["SPY"]
    pairs = pd.DataFrame({"y": r, "x": r.shift()}).dropna()
    cut = len(pairs) // 2
    train = pairs.iloc[:cut]
    if len(train) < 2 or len(pairs) == cut:
        raise ValueError("need at least two training pairs and a nonempty holdout")
    X = np.column_stack([np.ones(len(train)), train.x])
    coef, _, rank, _ = np.linalg.lstsq(X, train.y, rcond=None)
    if rank < X.shape[1]:
        raise ValueError("lagged-return regression needs varied training predictors")
    baseline = train.y.mean()
    rows = []
    for name, d in [("Train", train), ("Test", pairs.iloc[cut:])]:
        err = d.y - (coef[0] + coef[1] * d.x)
        ref = d.y - baseline
        denom = ref.pow(2).sum()
        rows.append(
            {
                "Split": name,
                "N": len(d),
                "RMSE bp": 1e4 * np.sqrt(err.pow(2).mean()),
                "Baseline RMSE bp": 1e4 * np.sqrt(ref.pow(2).mean()),
                "Relative R2": 1 - err.pow(2).sum() / denom if denom > 0 else np.nan,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
