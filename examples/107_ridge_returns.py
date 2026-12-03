r"""Can ridge regression beat a flat return forecast?

Does combining equity momentum, equity volatility and bond momentum predict the size and sign of SPY’s next daily return better than a simple guess?

Fit a scaler and a ridge regression on the earlier dates only. The fixed penalty shrinks the coefficients of correlated inputs.
Freeze the fit. Compare the model with zero and the training mean on identical later sessions. OOS R2 vs zero measures the percentage reduction in squared error: negative means the model did worse than forecasting no change.

Start with the paired squared-error gain and its interval. Then run --duplicate-case. Did the copied input add information, or did keeping alpha fixed change the penalty on the existing signal?

Root mean squared error penalizes large misses more heavily than mean absolute error. An interval spanning zero is inconclusive, not proof that the forecasts are equivalent. Neither metric includes fills, costs or the size of a position.

Theory
------
Two indicators can tell nearly the same story. An ordinary fitted line can give one a huge positive
weight and the other a huge negative weight: they mostly cancel in the training data but can produce
wild forecasts when the indicators diverge. Ridge regression charges a penalty for large squared
weights as well as for squared forecast errors. It accepts some error in fitting the past to make
the forecast less sensitive to small changes.

Compare errors on later dates against predicting zero and predicting the training mean. Lower
root-mean-square error (RMSE) means a closer forecast on that measure. The answer being predicted
here runs from one adjusted close to the next. An investor buying at the open cannot earn a move
that happened overnight.

On each test date, subtract ridge squared error from baseline squared error.
Average these paired differences in squared percentage points (\(\mathrm{pp}^2\)). Positive
means ridge lost less. Do not subtract RMSEs or resample errors independently.
A 95% circular block-bootstrap interval resamples contiguous five-session
blocks of these differences, wrapping at the end, to preserve some short-run
dependence. It conditions on the frozen fit and this holdout; it does not
account for a different training window, a regime change or choosing among
many models. Five sessions is a fixed teaching choice, not a calibrated
dependence length. This exercise reports an interval only with at least ten
complete blocks (50 paired dates); a shorter sample still gets a point
estimate. That reporting floor does not guarantee coverage.

The optional case uses four fictional training rows and the same two later rows for
each fit. At alpha 4, one feature produces slope 1 and later mean squared error 1.
Two identical copies split the fitted slope, giving two weights of \(\tfrac23\) and an error
of \(\tfrac49\). For combined slope b, equal splitting minimizes the squared-coefficient
penalty at \(\tfrac{b^2}{2}\) instead of \(b^2\). The copy added no information; it weakened the penalty
on the same signal. Alpha 8 restores the one-feature penalty in this isolated case.
Doubling alpha in a larger model would also change shrinkage on other features, so
this is not a general correction. In real comparisons, choose feature sets and penalties
on earlier validation data, leaving the final holdout untouched.
"""

import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import lab
import ml_input as ml
import quant_input as q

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
            "OOS R2 vs zero %": 100 * (1 - error.pow(2).mean() / zero_mse) if zero_mse > 0 else np.nan,
        }
        if name != "Ridge":
            row.update(paired_gain(error.pow(2) - ridge_loss))
        scores.append(row)
    result = pd.DataFrame(scores)
    result["Complete 5-session blocks"] = result["Complete 5-session blocks"].astype("Int64")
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
        rows.append((label, alpha, slopes[0], slopes[1] if copies == 2 else np.nan,
                     slopes.sum(), *predictions, np.mean((y_later - predictions)**2)))
    return pd.DataFrame(rows, columns=[
        "Case", "Alpha", "First slope", "Copy slope", "Combined slope",
        "Prediction at -1", "Prediction at +1", "Holdout MSE",
    ])


if __name__ == "__main__":
    if sys.argv[1:] == ["--duplicate-case"]:
        print(duplicate_case().to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    else:
        lab.run(__file__, fetch, explore)
