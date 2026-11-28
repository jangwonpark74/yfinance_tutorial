"""Choose the entry threshold before the trading year

Can a trade threshold be selected without spending the final evaluation period?

Train a logistic forecast on early history. On a later calibration block compare three probability thresholds using the same opening-order and cash rules. Freeze the winning threshold and the original classifier before evaluating 2025.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare the selected rule against a fixed 50% gate. Why must the choice not use the 2025 ending balance?

Searching three thresholds still creates selection risk even when the test year is untouched. A simulated fill is not a broker transaction.

Theory
------
A classifier and its entry gate solve different problems. Fitting the classifier estimates
probabilities; testing gates on an earlier validation account chooses where participation
paid after fees, whole-share sizing and skipped fills. A threshold can win by avoiding one
large loss even if it changes few classifications. The reported score is probability minus
the selected gate: +0.02 means two probability points above the boundary, not a 2% expected
return. The chosen gate must stay fixed on the evaluation dates.
"""

import numpy as np
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Validation gate", "SPY dated trade ledger", 3)
TERMS = {
    "Validation gate": "An entry threshold chosen using a separate historical validation block rather than final test outcomes.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Probability minus gate"


def fetch():
    return tr.bars("SPY")


def decide(train, features):
    fit, validation = tr.inner_split(train)
    p_valid = tr.classifier(fit, validation[tr.X])
    gates = [0.48, 0.52, 0.56]
    wealth = [
        tr.account(validation, p_valid > gate)["Equity USD"].iloc[-1] for gate in gates
    ]
    gate = gates[int(np.argmax(wealth))]
    p = tr.classifier(fit, features)
    return p - gate, p > gate


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
