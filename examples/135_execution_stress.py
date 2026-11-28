"""Audit an ensemble at two execution costs

Does a seemingly usable SPY signal survive when the same decisions face more expensive fills?

Refit a ridge forecast and a shallow boosting forecast every 63 sessions. Average their predictions equally, apply the base-cost entry gate once, then replay the resulting allocations at both 5 and 15 bp per side.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Export the ledger and reconcile the final base and stressed equity. Which differences come from per-share costs and which from buying fewer whole shares later?

The stress test holds the signal fixed, not the number of shares. Neither cost level represents an observed broker fill or a fitted market-impact model.

Theory
------
The two accounts use the same averaged model forecasts and requested fractions, including the
entry gate calculated at the base fee. Only execution fees change. This isolates the stress
of charging more for an unchanged policy; it does not ask which policy would be optimal at
the higher fee. A new fee affects both current buying power and accumulated cash.
Consequently the whole-share counts can diverge, and tripling the per-side fee need not
triple the final dollar drag.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import GradientBoostingRegressor
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Cost stress test", "SPY dated trade ledger", 3)
TERMS = {
    "Cost stress test": "Replaying the same decisions at a less favorable transaction-cost assumption to assess sensitivity.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Blend bp"


def fetch():
    return tr.bars("SPY")


def decide(train, features):
    linear = make_pipeline(StandardScaler(), Ridge(alpha=50)).fit(
        train[tr.X], train[tr.Y]
    )
    boost = GradientBoostingRegressor(
        n_estimators=40, max_depth=2, min_samples_leaf=25, random_state=7
    ).fit(train[tr.X], train[tr.Y])
    bp = (linear.predict(features) + boost.predict(features)) / 2
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE, refit=63, stress=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
