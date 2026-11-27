"""Turn a probability into a position budget

Must a probability model always choose between all cash and a fully invested account?

Estimate the chance of beating fees. Map probability above 50% into a graded budget: 55% permits a quarter allocation, and 70% or higher permits the full budget.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare a 25% allocation with the resulting fraction of capital actually spent. What do whole shares and the opening limit change?

The scaling rule is a teaching assumption, not a calibrated utility optimum. These are simulated fills on historical bars, not broker transactions.
"""

import numpy as np
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Probability sizing", "MSFT dated trade ledger", 3)
TERMS = {
    "Probability sizing": "A mapping from a forecast probability into the fraction of cash made available to an order.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Success probability"


def fetch():
    return tr.bars("MSFT")


def decide(train, features):
    p = tr.classifier(train, features)
    allocation = np.clip((p - 0.50) / 0.20, 0, 1)
    return p, allocation


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
