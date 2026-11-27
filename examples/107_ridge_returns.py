"""Can ridge regression beat a flat return forecast?

Does combining equity momentum, equity volatility and bond momentum predict the size and sign of SPY’s next daily return better than a simple guess?

Fit a scaler and a ridge regression on the earlier dates only. The fixed penalty shrinks the coefficients of correlated inputs.
Freeze the fit. Compare the model with a zero forecast and the training mean on exactly the same later sessions, in percentage points of return.

Increase the ridge penalty substantially. Which baseline does the prediction approach, and why is the intercept important?

Root mean squared error penalizes large misses more heavily than mean absolute error. Neither metric includes fills, costs or the size of a position.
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


def fetch():
    return q.adjusted("SPY", "TLT")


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
    for name, forecast in forecasts.items():
        error = test[ml.TARGET] - forecast
        scores.append(
            {
                "Forecast": name,
                "First test close": test.index[0],
                "Last outcome": test["Outcome date"].iloc[-1],
                "Test N": len(test),
                "MAE pp": error.abs().mean(),
                "RMSE pp": np.sqrt(error.pow(2).mean()),
            }
        )
    return pd.DataFrame(scores)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
