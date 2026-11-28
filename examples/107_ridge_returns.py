"""Can ridge regression beat a flat return forecast?

Does combining equity momentum, equity volatility and bond momentum predict the size and sign of SPY’s next daily return better than a simple guess?

Fit a scaler and a ridge regression on the earlier dates only. The fixed penalty shrinks the coefficients of correlated inputs.
Freeze the fit. Compare the model with zero and the training mean on identical later sessions. OOS R2 vs zero measures the percentage reduction in squared error: negative means the model did worse than forecasting no change.

Start with the paired squared-error gain and its interval. Does the interval rule out zero? Then increase the ridge penalty substantially. Which baseline does the prediction approach?

Root mean squared error penalizes large misses more heavily than mean absolute error. An interval spanning zero is inconclusive, not proof that the forecasts are equivalent. Neither metric includes fills, costs or the size of a position.

Theory
------
Ridge chooses coefficients to minimize squared forecast errors plus a penalty proportional to
the sum of squared slopes. When two standardized inputs tell much the same story, a large
positive slope and a large offsetting negative slope can fit the past but pay a high penalty.
Shrinking them can stabilize predictions at the cost of some bias. Here the target is the
next adjusted close-to-close return. A smaller RMSE than zero or the training mean is
evidence about forecast error, not profit available to an opening buyer.

On each test date, subtract ridge squared error from baseline squared error.
Average these paired differences in squared percentage points (pp²). Positive
means ridge lost less. Do not subtract RMSEs or resample errors independently.
A 95% circular block-bootstrap interval resamples contiguous five-session
blocks of these differences, wrapping at the end, to preserve some short-run
dependence. It conditions on the frozen fit and this holdout; it does not
account for a different training window, a regime change or choosing among
many models. Five sessions is a fixed teaching choice, not a calibrated
dependence length. This exercise reports an interval only with at least ten
complete blocks (50 paired dates); a shorter sample still gets a point
estimate. That reporting floor does not guarantee coverage.
"""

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


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
