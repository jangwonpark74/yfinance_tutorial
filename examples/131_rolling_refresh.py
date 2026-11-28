"""Refresh a Microsoft classifier every 21 sessions

What information is a repeatedly refitted classifier actually allowed to use?

At each block boundary take only the most recent 252 eligible labels and refit the classifier. Use the resulting probability throughout that block without updating its coefficients.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare Last fit outcome at the start and end of two adjacent blocks. Which data would have been unavailable to the earlier fit?

Refreshing more often increases estimation noise and does not guarantee a faster or more profitable response. A simulated fill is not a broker transaction.

Theory
------
Two clocks govern this forecast. At each 21-session refit the most recent 252 eligible
labeled sessions determine the coefficients; between refits new features change the
probability without changing those coefficients. Rolling the training window removes the
oldest data rather than merely adding new data. That can help when relationships drift, at
the cost of fewer observations than an expanding fit. A loss realized today cannot
retroactively change the probability used to trade today.
"""

import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Rolling fit", "MSFT dated trade ledger", 3)
TERMS = {
    "Rolling fit": "Retraining on a fixed-length trailing sample so old observations expire as new outcomes arrive.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Rolling probability"


def fetch():
    return tr.bars("MSFT")


def decide(train, features):
    recent = train.tail(252)
    p = tr.classifier(recent, features)
    return p, p > 0.50


def explore(frame):
    return tr.replay(frame, decide, SCORE, refit=21)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
