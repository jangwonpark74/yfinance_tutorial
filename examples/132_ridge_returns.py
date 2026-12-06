r"""Can ridge regression beat a flat return forecast?

Can three market signals forecast SPY’s next daily return better than guessing zero?

Train ridge on earlier dates, then freeze it. On the same later dates, compare its misses with two simple guesses: zero and the average return from training.

Start with RMSE: lower is better, and large misses count more. Then check the paired gain interval. If it includes zero, the test does not tell us which forecast is better.

These scores measure forecast errors. They do not tell you how much a trade would earn.

Theory
------
When two signals usually move together, a model can give one a large positive weight and the
other a large negative weight. They nearly cancel on the training dates, but a small gap between
them later can produce a big forecast. Ridge penalizes large squared weights, accepting a less
exact fit to the past to make the forecast less sensitive to that gap.

Here the model predicts SPY’s return from one adjusted close to the next. A lower root mean
squared error (RMSE) means smaller misses on that measure, not a trading profit: someone buying
at the next open cannot earn the part of the move that happened overnight.

To compare fairly, score both forecasts on each test date. Subtract ridge’s squared
error from the simple guess’s squared error, then average. A positive gain favors ridge.
The 95% circular block-bootstrap interval resamples five days at a time so nearby
days can stay together. It needs at least 50 paired dates here; shorter samples still
get a point estimate. This classroom rule does not guarantee coverage.

Optional: run `--duplicate-case` to see why copying a column can change a ridge fit.
Two identical columns add no information, but the model can share the weight between
them and pay a smaller penalty. For combined weight \(b\), the penalty becomes
\(\tfrac{b^2}{2}\) instead of \(b^2\). In this small example, raising alpha from 4 to 8
restores the original penalty. That is not a general fix for duplicated inputs.
"""

import sys

import lab
import ml_input as ml
import numpy as np
import pandas as pd
import quant_input as q
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Ridge", "Holdout return errors versus two baselines", 3)
BLOCK_LENGTH = 5
MIN_COMPLETE_BLOCKS = 10


def fetch():
    return q.adjusted("SPY", "TLT")


def paired_gain(differences):
    """Describe baseline-minus-ridge squared-error differences in date order."""
    values = np.asarray(differences, dtype=float)
    if values.ndim != 1 or not values.size or not np.isfinite(values).all():
        raise ValueError("need a finite squared-error difference for every paired date")
    complete = len(values) // BLOCK_LENGTH
    low = high = np.nan
    reading = f"Fewer than {MIN_COMPLETE_BLOCKS} complete blocks"
    if complete >= MIN_COMPLETE_BLOCKS:
        low, high = q.paired_interval(values, block=BLOCK_LENGTH)
        if low > 0:
            reading = "Interval above zero"
        elif high < 0:
            reading = "Interval below zero"
        else:
            reading = "Inconclusive (includes zero)"
    return {
        "Ridge MSE gain pp²": values.mean(),
        "Gain 95% low pp²": low,
        "Gain 95% high pp²": high,
        "Complete 5-session blocks": complete,
        "Paired comparison": reading,
    }


def explore(frame):
    train, test = ml.split(ml.dataset(frame))
    model = make_pipeline(StandardScaler(), Ridge(alpha=10))
    model.fit(train[ml.FEATURES], train[ml.TARGET])
    forecasts = {
        "Zero": 0.0,
        "Training mean": train[ml.TARGET].mean(),
        "Ridge": model.predict(test[ml.FEATURES]),
    }
    scores = []
    target = test[ml.TARGET]
    zero_mse = target.pow(2).mean()
    ridge_loss = (target - forecasts["Ridge"]).pow(2)
    for name, forecast in forecasts.items():
        error = target - forecast
        row = {
            "Forecast": name,
            "First test close": test.index[0],
            "Last outcome": test["Outcome date"].iloc[-1],
            "Test N": len(test),
            "MAE pp": error.abs().mean(),
            "RMSE pp": np.sqrt(error.pow(2).mean()),
            "OOS R2 vs zero %": (
                100 * (1 - error.pow(2).mean() / zero_mse) if zero_mse > 0 else np.nan
            ),
        }
        if name != "Ridge":
            row.update(paired_gain(error.pow(2) - ridge_loss))
        scores.append(row)
    result = pd.DataFrame(scores)
    result["Complete 5-session blocks"] = result["Complete 5-session blocks"].astype(
        "Int64"
    )
    return result


def duplicate_case():
    """Score fixed-alpha and penalty-matched comparisons on the same fictional outcomes."""
    earlier = np.array([[-1.0], [1.0], [-1.0], [1.0]])
    later = np.array([[-1.0], [1.0]])
    y_train = 2 * earlier[:, 0]
    y_later = 2 * later[:, 0]
    rows = []
    for label, copies, alpha in (
        ("One feature", 1, 4),
        ("Two copies, same alpha", 2, 4),
        ("Two copies, matched penalty", 2, 8),
    ):
        model = make_pipeline(StandardScaler(), Ridge(alpha=alpha))
        model.fit(np.repeat(earlier, copies, axis=1), y_train)
        predictions = model.predict(np.repeat(later, copies, axis=1))
        slopes = model.named_steps["ridge"].coef_
        rows.append(
            (
                label,
                alpha,
                slopes[0],
                slopes[1] if copies == 2 else np.nan,
                slopes.sum(),
                *predictions,
                np.mean((y_later - predictions) ** 2),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Alpha",
            "First slope",
            "Copy slope",
            "Combined slope",
            "Prediction at -1",
            "Prediction at +1",
            "Holdout MSE",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--duplicate-case"]:
        print(
            duplicate_case().to_string(index=False, float_format=lambda x: f"{x:.4f}")
        )
    else:
        lab.run(__file__, fetch, explore)
