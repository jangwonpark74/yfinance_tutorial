r"""Distinguish training fit from holdout skill

Does yesterday’s return improve a one-step forecast relative to a frozen training mean?

Read the saved adjusted closes for SPY in date order.
Fit a simple lagged-return regression on the first chronological half and score both halves against one fixed baseline.

Contrast the frozen benchmark with a hindsight benchmark that knows the outcome mean. Which is usable before forecasting?

This prediction uses a prior close to forecast a later return. It does not model a trading fill or profit.

Theory
------
Predicting tomorrow with a fitted intercept and slope on today’s return must improve on
something available at the time. Here the rival always predicts the training mean, including
on later dates; it does not get to know the test mean. Relative \(R^2\) is one minus the ratio of
the model’s squared errors to that rival’s on the same rows. If the model’s sum were 12
against the rival’s 10, the score would be −0.20: a valid forecast result, not a broken
regression.

For comparison, the hindsight column computes the usual centered \(R^2\) denominator
from each split’s realized mean. It is a valid descriptive normalization, not a
forecast benchmark when that mean is unknown at prediction time. If every test
return is the same, this denominator is zero and its score is blank, while the
frozen-mean comparison can still be defined. Inspect the fit cutoff and outcome
dates before interpreting held-out errors. The time split is for this replay,
not a standing cut date across independently updated input histories.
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
        sse = err.pow(2).sum()
        denom = ref.pow(2).sum()
        hindsight = (d.y - d.y.mean()).pow(2).sum()
        rows.append(
            {
                "Split": name,
                "N": len(d),
                "RMSE bp": 1e4 * np.sqrt(err.pow(2).mean()),
                "Baseline RMSE bp": 1e4 * np.sqrt(ref.pow(2).mean()),
                "Relative R2": 1 - sse / denom if denom > 0 else np.nan,
                "Fit cutoff": train.index[-1],
                "Outcome start": d.index[0],
                "Outcome end": d.index[-1],
                "Frozen benchmark bp": 1e4 * baseline,
                "Hindsight-centered R2": 1 - sse / hindsight if hindsight > 0 else np.nan,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
