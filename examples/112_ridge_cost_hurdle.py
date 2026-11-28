"""Trade only when a ridge forecast clears costs

Does a forecast of a positive SPY session still warrant a trade after entry and exit costs?

Standardize the six trailing features and shrink the regression coefficients. Compare predicted next-session basis points with the exact two-sided fee hurdle, not zero.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Find the first filled ticket and multiply shares by the open-to-close change. How much of the gross gain or loss is explained by costs?

Small return forecasts are sensitive to even modest execution costs. A simulated fill is not a broker transaction.

Theory
------
For a filled share bought at O with fee rate f, the entry costs O(1 + f) and a sale at C
yields C(1 − f). Breaking even requires C/O = (1 + f)/(1 − f). At 5 bp per side the gross
session return must exceed about 10.005 bp to make a profit, slightly more than adding the
two quoted rates. Ridge forecasts that daytime return, not the overnight gap. Passing the
hurdle justifies a simulated order; it guarantees neither a fill nor that the realized return
will cover costs.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Ridge regression", "SPY dated trade ledger", 3)
TERMS = {
    "Ridge regression": "A linear return model that penalizes large squared coefficients to reduce sensitivity to noisy data.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Forecast bp"


def fetch():
    return tr.bars("SPY")


def decide(train, features):
    model = make_pipeline(StandardScaler(), Ridge(alpha=50))
    model.fit(train[tr.X], train[tr.Y])
    bp = model.predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
