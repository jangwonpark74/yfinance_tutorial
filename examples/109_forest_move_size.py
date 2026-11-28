"""Forecast move size instead of direction

Can a shallow random forest anticipate how far SPY will move, without trying to call up or down?

Take the absolute value of the next daily return as the target. Fit an ensemble of shallow trees only on the earlier observations.
Compare forecasts with a trailing 20-day average absolute move on the same holdout dates. Score the magnitude errors and check whether the forecasts are too high or too low on average.

Set the maximum tree depth to one before testing on a different period. What flexibility do you lose, and why might a smaller tree be useful here?

Absolute daily return is a noisy observed move, not implied volatility, a confidence bound or the annualized standard deviation. A good average forecast can still miss a large shock.

Theory
------
A conditional average of absolute returns answers “how large might the move be?”, not “which
way will it go?” A −2% and a +2% day supply the same 2% training target. A forest’s leaf
averages can learn that some input combinations precede larger moves without learning
anything about their signs. Across test days, mean overprediction and underprediction can
cancel in bias; MAE cannot cancel that way. Neither statistic is an option price or an
annualized volatility.
"""

import pandas as pd
from sklearn.ensemble import RandomForestRegressor

import lab
import ml_input as ml
import quant_input as q

CAPABILITY = (
    "yf.download + RandomForestRegressor",
    "Move-size forecasts versus a trailing baseline",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    train, test = ml.split(ml.dataset(frame))
    forest = RandomForestRegressor(
        n_estimators=80, max_depth=3, min_samples_leaf=12, random_state=7, n_jobs=1
    )
    forest.fit(train[ml.FEATURES], train[ml.TARGET].abs())
    realized = test[ml.TARGET].abs()
    rows = []
    for name, predicted in [
        ("Trailing 20", test["Trailing abs %"]),
        ("Forest", forest.predict(test[ml.FEATURES])),
    ]:
        error = predicted - realized
        rows.append(
            {
                "Forecast": name,
                "Test N": len(test),
                "Mean predicted %": predicted.mean(),
                "Mean observed %": realized.mean(),
                "Bias pp": error.mean(),
                "MAE pp": error.abs().mean(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
