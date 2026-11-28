"""Forecast move size instead of direction

Can a shallow random forest anticipate how far SPY will move, without trying to call up or down?

Take the absolute value of the next daily return as the target. Fit an ensemble of shallow trees only on the earlier observations.
Compare forecasts with a trailing 20-day average absolute move on the same holdout dates. Score magnitude errors overall and for moves above a cutoff set using earlier outcomes.

Find the overall and large-move bias. Could errors on quiet days hide systematic
underestimation on the days that mattered most?

Absolute daily return is a noisy observed move, not implied volatility, a confidence bound or the annualized standard deviation. A good average forecast can still miss a large shock.

Theory
------
A conditional average of absolute returns answers “how large might the move be?”, not “which
way will it go?” A −2% and a +2% day supply the same 2% training target. A forest’s leaf
averages can learn that some input combinations precede larger moves without learning
anything about their signs. Across test days, mean overprediction and underprediction can
cancel in bias; MAE cannot cancel that way. Neither statistic is an option price or an
annualized volatility.

Before testing, freeze the 90th percentile of absolute training outcomes. Mark a test
move as large only if it exceeds that cutoff. Ties stay out; if there are no exceedances,
the conditional errors stay blank. Show the cutoff, its last available training outcome,
and the number of exceedances next to the error. For instance, forecasting 2% on two days
that realize 0% and 4% gives zero overall bias but −2 percentage points of bias on the
4% move if the training cutoff was 2%. The large-move slice uses realized outcomes and
can be read only afterward. It is a diagnostic for shock misses, not a live signal or
a forecast of the probability of a large move.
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
    large_cutoff = train[ml.TARGET].abs().quantile(0.90)
    large = realized.gt(large_cutoff)
    rows = []
    for name, predicted in [
        ("Trailing 20", test["Trailing abs %"]),
        ("Forest", forest.predict(test[ml.FEATURES])),
    ]:
        error = predicted - realized
        tail_error = error.loc[large]
        rows.append(
            {
                "Forecast": name,
                "Test N": len(test),
                "Mean predicted %": predicted.mean(),
                "Mean observed %": realized.mean(),
                "Bias pp": error.mean(),
                "MAE pp": error.abs().mean(),
                "Last training outcome": train["Outcome date"].max(),
                "Large move cutoff %": large_cutoff,
                "Large moves N": len(tail_error),
                "Large move bias pp": tail_error.mean(),
                "Large move MAE pp": tail_error.abs().mean(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
