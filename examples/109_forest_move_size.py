r"""Forecast move size instead of direction

Can a shallow random forest anticipate how far SPY will move, without trying to call up or down?

Take the absolute value of the next daily return as the target. Fit an ensemble of shallow trees only on the earlier observations.
Compare forecasts with a trailing 20-day average absolute move on the same holdout dates. Score magnitude errors overall and for moves above a cutoff set using earlier outcomes.

Find the overall and large-move bias. Could errors on quiet days hide systematic
underestimation on the days that mattered most?

Absolute daily return is a noisy observed move, not implied volatility, a confidence bound or the annualized standard deviation. A good average forecast can still miss a large shock.

Theory
------
A 2% gain and a 2% loss give this model the same answer to learn: a move of size 2%. Each tree
groups similar past observations and predicts the average absolute next return in that group; the
forest combines those estimates. It can learn which days tend to be bumpy without learning whether
to buy or sell.

To grade size forecasts, a signed average error shows whether the model usually aims too high or too
low, but opposite errors can cancel. Mean absolute error (MAE) counts both misses by size. Neither
statistic is an option premium or an annualized volatility.

Before testing, freeze the 90th percentile of absolute training outcomes. Mark a test
move as large only if it exceeds that cutoff. Ties stay out; if there are no exceedances,
the conditional errors stay blank. Show the cutoff, its last available training outcome,
and the number of exceedances next to the error. For instance, forecasting 2% on two days
that realize 0% and 4% gives zero overall bias but −2 percentage points of bias on the
4% move if the training cutoff was 2%. The large-move slice uses realized outcomes and
can be read only afterward. It is a diagnostic for shock misses, not a live signal or
a forecast of the probability of a large move.

The mean and an upper quantile answer different questions. In the optional
synthetic case, the same information can precede a 1% absolute move with 90%
probability or a 5% move with 10% probability. For that distribution, the
conditional mean is 1.4%, and the smallest move with cumulative probability
at least 95% is 5%. To score a 95th-percentile forecast \(q\) against an
observed move \(a\), use pinball loss, with \(u=a-q\):
\[
L_{\tau}(u)=\max\{\tau u,(\tau-1)u\},\qquad \tau=0.95.
\]
Underprediction costs 19 times as much per percentage point as overprediction.
On this distribution, the mean wins under squared error (1.44 versus 14.40
squared percentage points), while the 95th percentile wins under pinball loss
(0.18 versus 0.36 percentage points). This is a comparison of forecast targets,
not two fitted models. The distribution puts mass at exactly 5%, so the
quantile can have zero strict exceedances even though its nominal tail is 5%.
That is not evidence of calibration on real data. The main forest still
forecasts an average move; its frozen training cutoff selects a retrospective
diagnostic slice and is not a conditional quantile forecast.

Run `uv run --offline --no-sync python examples/109_forest_move_size.py --quantile-case`
to compare both losses and the probability of a strictly larger move.

"""

import sys

import lab
import ml_input as ml
import numpy as np
import pandas as pd
import quant_input as q
from sklearn.ensemble import RandomForestRegressor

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


def quantile_case():
    """Score two targets on the same known synthetic absolute-move distribution."""
    distribution = pd.DataFrame(
        {
            "Absolute move %": [1.0, 5.0],
            "Probability": [0.90, 0.10],
        }
    )
    moves = distribution["Absolute move %"]
    weights = distribution["Probability"]
    tau = 0.95
    mean = np.average(moves, weights=weights)
    quantile = moves[weights.cumsum().ge(tau)].iloc[0]
    rows = []
    for name, estimate in [
        ("Conditional mean", mean),
        ("Conditional 95th percentile", quantile),
    ]:
        residual = moves - estimate
        loss = np.maximum(tau * residual, (tau - 1) * residual)
        rows.append(
            {
                "Target": name,
                "Forecast %": estimate,
                "Expected squared error pp^2": np.average(
                    residual.pow(2), weights=weights
                ),
                "Expected 95% pinball loss pp": np.average(loss, weights=weights),
                "Strict exceedance %": 100 * weights[moves.gt(estimate)].sum(),
            }
        )
    return distribution, pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--quantile-case"]:
        distribution, scores = quantile_case()
        print(
            "Original synthetic data: two possible outcomes under the same information."
        )
        print(distribution.to_string(index=False, float_format="{:.2f}".format))
        print()
        print(scores.to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
