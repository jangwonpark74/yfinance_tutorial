r"""Distinguish training fit from holdout skill

Does yesterday’s return improve a one-step forecast relative to a frozen training mean?

Read the saved adjusted closes for SPY in date order.
Fit a simple lagged-return regression on the first chronological half and score both halves against one fixed baseline.

Contrast the frozen benchmark with a hindsight benchmark that knows the outcome mean. Which is usable before forecasting? Then run --leverage-case. Why can the same realized outcome give errors of 2.39 bp and 100 bp?

This prediction uses a prior close to forecast a later return. It does not model a trading fill or profit.

Theory
------
Before giving a forecasting model credit, ask what it beat. Here a simple rival predicts the average
return seen in training and keeps using it on later days. Both forecasts face the same later
outcomes. Square their errors so large misses count more, add them up, then calculate one minus the
model total divided by the rival total. This is relative \(R^2\).

If the model scores 12 units of squared error and the rival scores 10, relative skill is −0.20: the
model made 20% more squared error. A negative result is useful evidence. Letting the rival know the
later average would change the question.

For comparison, the hindsight column computes the usual centered \(R^2\) denominator
from each split’s realized mean. It is a valid descriptive normalization, not a
forecast benchmark when that mean is unknown at prediction time. If every test
return is the same, this denominator is zero and its score is blank, while the
frozen-mean comparison can still be defined if the frozen mean differs from that
constant outcome. Inspect the fit cutoff and outcome
dates before interpreting held-out errors. The time split is for this replay,
not a standing cut date across independently updated input histories.

In the optional fictional case, the first three outcomes are all zero. Their
predictor values are 0, 1 and 2; on the fourth session the predictor is 10 and
its outcome is 100 bp. The forecast fitted before the last outcome is known
is zero, so the actual-minus-forecast error is 100 bp. If you wrongly refit
using that outcome, the fitted residual shrinks to about 2.39 bp. The extreme
predictor has leverage \(h_{ii}=245/251\): the outcome can pull the fit toward
itself. For this full-rank ordinary least-squares fit, the error from deleting
that row is \(e_i/(1-h_{ii})\), again 100 bp. This equals the chronological
error here because the row is last; deleting an interior row can leave future
outcomes in the fit. Lab 126 uses later observations not used in fitting to
calibrate an error buffer, with the opposite sign convention.
"""

import sys

import lab
import numpy as np
import pandas as pd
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
    # Averaging identical nonzero floats can round away from their common value.
    baseline = train.y.iloc[0] if train.y.nunique() == 1 else train.y.mean()
    rows = []
    for name, d in [("Train", train), ("Test", pairs.iloc[cut:])]:
        err = d.y - (coef[0] + coef[1] * d.x)
        ref = d.y - baseline
        sse = err.pow(2).sum()
        denom = ref.pow(2).sum()
        hindsight = (d.y - d.y.mean()).pow(2).sum() if d.y.nunique() > 1 else 0.0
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
                "Hindsight-centered R2": (
                    1 - sse / hindsight if hindsight > 0 else np.nan
                ),
            }
        )
    return pd.DataFrame(rows)


def leverage_case():
    """Show actual-minus-prediction errors with and without last-outcome leakage."""
    design = np.column_stack([np.ones(4), [0, 1, 2, 10]])
    outcomes = np.array([0, 0, 0, 100])
    chronological = np.linalg.lstsq(design[:-1], outcomes[:-1], rcond=None)[0]
    full = np.linalg.lstsq(design, outcomes, rcond=None)[0]
    forecast, fitted = (design[-1] @ coef for coef in (chronological, full))
    # For an orthonormal basis Q, diag(Q Q.T) is the hat-matrix diagonal.
    q_basis, _ = np.linalg.qr(design)
    leverage = q_basis[-1] @ q_basis[-1]
    actual = outcomes[-1]
    residual = actual - fitted
    return pd.DataFrame(
        [
            ("Fit first three", False, actual, forecast, actual - forecast, None, None),
            (
                "Fit all four (hindsight)",
                True,
                actual,
                fitted,
                residual,
                leverage,
                residual / (1 - leverage),
            ),
        ],
        columns=[
            "Fit",
            "Saw last outcome?",
            "Actual bp",
            "Prediction bp",
            "Actual minus prediction bp",
            "In-fit leverage",
            "Deletion error bp",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--leverage-case"]:
        print(leverage_case().to_string(index=False, float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
