"""Downweight outliers in an NVIDIA return forecast

Should a few exceptional NVIDIA sessions dictate the next entry decision?

Fit Huber regression: small residuals receive a squared-error penalty but large residuals enter approximately linearly. Keep those large days in the ledger.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline outlier case and compare the orders from Huber and ordinary least squares.
Why can the robust model still lose the full amount on a filled test trade?

Robust fitting is not downside protection; it can also downweight informative jumps. A simulated fill is not a broker transaction.

Theory
------
Should one extreme day determine the line used to forecast all the others? Huber regression still
counts a big mistake, but limits its influence while fitting the model. Small errors are squared;
beyond a threshold tied to the estimated error scale, the penalty grows in a straight line. Doubling
a very large miss no longer costs four times as much in the fit.

That helps if the day was unrepresentative, but can hide a genuine change in the market. The
protection is for the fitted line, not the investor: if an actual simulated trade loses heavily, the
ledger records the full loss.

Run python examples/114_robust_entry.py --outlier-case for a controlled comparison.
Both methods see the same feature dates, training-only scaling and fee hurdle.
Change only one earlier outcome, not its features. Both methods order in the clean
case; with the outlier, ordinary least squares drops below the hurdle and Huber still orders.
Both cases then replay exactly the same invented losing test day. Any filled order suffers
the same gross move and both fees. This does not claim robust fitting always preserves the
right signal, handles high-leverage input outliers, or improves trading performance.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import HuberRegressor, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Huber loss", "NVDA dated trade ledger", 3)
TERMS = {
    "Huber loss": "A loss that reduces the leverage of large prediction errors without deleting the observations.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Forecast bp"


def fetch():
    return tr.bars("NVDA")


def fit_and_decide(train, features, estimator):
    model = make_pipeline(StandardScaler(), estimator)
    model.fit(train[tr.X], train[tr.Y])
    bp = model.predict(features)
    return bp, bp > tr.HURDLE


def decide(train, features):
    return fit_and_decide(train, features, HuberRegressor(epsilon=1.35, max_iter=1000))


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def outlier_case():
    """Original synthetic teaching data; no live inputs."""
    x = pd.Series(range(-20, 21), dtype=float)
    clean = pd.DataFrame(0.0, index=x.index, columns=tr.X)
    clean[tr.X[0]] = x
    clean[tr.Y] = 12 + 0.2 * x + x.mod(5).sub(2)
    shocked = clean.copy()
    shocked.loc[shocked.index[-1], tr.Y] = -400
    query = pd.DataFrame(0.0, index=[0], columns=tr.X)
    query[tr.X[0]] = 15.0
    day = pd.DataFrame(
        {"Signal close USD": [100.0], "Open USD": [100.0], "Close USD": [98.0]}
    )

    def ordinary_least_squares(train, features):
        return fit_and_decide(train, features, LinearRegression())

    rows = []
    for name, train in (("Clean", clean), ("Outlier", shocked)):
        for method, decision in (("Huber", decide), ("OLS", ordinary_least_squares)):
            forecast, order = decision(train, query)
            ledger = tr.account(day, order).iloc[0]
            rows.append(
                {
                    "Training": name,
                    "Method": method,
                    SCORE: forecast[0],
                    "Order": "Yes" if order[0] else "No",
                    "Shares": int(ledger["Shares"]),
                    **{
                        key: ledger[key]
                        for key in ("Gross USD", "Costs USD", "Net USD")
                    },
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--outlier-case"]:
        print(f"Original synthetic teaching data | fee hurdle {tr.HURDLE:.3f} bp")
        print(outlier_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
