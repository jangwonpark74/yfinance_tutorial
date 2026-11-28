"""Separate win frequency from payoff size

Could Apple rise more often than it falls and still have a negative expected payoff?

Fit a logistic model for a positive session, then estimate the average up and non-up outcomes separately from training. Weight each payoff by its predicted probability before deducting costs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Keep the probabilities fixed but halve the average gain in the formula. Find a previously accepted ticket that disappears.

Conditional payoff sizes are held constant within each sign; large losses can be underestimated. A simulated fill is not a broker transaction.

Theory
------
For a return R, its conditional mean splits into probability of a gain times average gain
plus probability of a non-gain times average non-gain. This lab lets the probability depend
on the features but takes both payoff sizes from training history. A 60% chance of +20 bp and
a 40% chance of −60 bp imply −12 bp before fees. The classifier can favor an up day while the
payoff calculation correctly declines the trade; the sign label here means above zero, not
above the fee hurdle.
"""

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Payoff asymmetry", "AAPL dated trade ledger", 3)
TERMS = {
    "Payoff asymmetry": "The difference between the typical size of a winning and losing outcome.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Expected gross bp"


def fetch():
    return tr.bars("AAPL")


def decide(train, features):
    up = train[tr.Y] > 0
    model = make_pipeline(StandardScaler(), LogisticRegression()).fit(train[tr.X], up)
    p = model.predict_proba(features)[:, 1]
    bp = p * train.loc[up, tr.Y].mean() + (1 - p) * train.loc[~up, tr.Y].mean()
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
