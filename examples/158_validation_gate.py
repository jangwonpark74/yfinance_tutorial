r"""Choose the entry threshold before the trading year

Can a trade threshold be selected without spending the final evaluation period?

Train a logistic forecast on early history. On a later calibration block compare three probability thresholds using the same opening-order and cash rules. Freeze the selected threshold and the classifier fitted on early history before evaluating 2025.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --gate-tie-case to distinguish accepted signals, filled trades and ending validation equity. What actually selects the gate when all three books tie?

Searching three thresholds still creates selection risk even when the test year is untouched. A simulated fill is not a broker transaction.

Theory
------
Making a forecast and deciding when to act on it are separate jobs. Train the model on the earliest
dates. Then try different entry thresholds on a later validation account using the actual simulated
fees, whole shares and unfilled orders. Pick the threshold there, before inspecting the evaluation
period, and leave it fixed. A threshold may win simply because it avoided one costly trade.

Read the score as distance from that chosen threshold: +0.02 means the estimated probability is two
percentage points above it. It does not mean the expected return is 2%.

The candidate order is 48%, 52%, then 56%. Among thresholds with the exact
highest ending validation equity, the first candidate is selected. This
resolves a tie deterministically; it does not mean the loosest gate earned more.
The entry test is strict: \(p_t>g\), where \(p_t\) is the probability of clearing
fees and \(g\) is the selected gate.

In the fictional audit the three thresholds accept three, two and one validation
signals, respectively. Every validation open is above the limit, so no orders
fill and all three books end at $10,000. The rule selects 48% by candidate order
alone. Only after selection, a separate fictional 50% forecast with an eligible
open illustrates why the tie still matters: 48% would enter, while 52% and 56%
would not. The holdout example does not choose the gate or provide evidence of
profitability. Report fill counts along with equity when evaluating a threshold.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr

CAPABILITY = ("yf.download + Validation gate", "SPY dated trade ledger", 3)
TERMS = {
    "Validation gate": "An entry threshold chosen using a separate historical validation block rather than final test outcomes.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Probability minus gate"
GATES = (0.48, 0.52, 0.56)


def fetch():
    return tr.bars("SPY")


def validation_audit(validation, probabilities):
    """Compare fixed candidate gates with separate validation accounts."""
    rows = []
    for gate in GATES:
        signals = probabilities > gate
        account = tr.account(validation, signals)
        rows.append(
            (
                gate,
                signals.sum(),
                account.Shares.gt(0).sum(),
                account["Equity USD"].iloc[-1],
            )
        )
    audit = pd.DataFrame(
        rows, columns=["Gate", "Accepted signals", "Fills", "Ending equity USD"]
    )
    first_best = int(np.argmax(audit["Ending equity USD"].to_numpy()))
    audit["Selected"] = audit.index == first_best
    return audit


def decide(train, features):
    fit, validation = tr.inner_split(train)
    p_valid = tr.classifier(fit, validation[tr.X])
    audit = validation_audit(validation, p_valid)
    gate = audit.loc[audit.Selected, "Gate"].item()
    p = tr.classifier(fit, features)
    return p - gate, p > gate


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def gate_tie_case():
    """Demonstrate a zero-fill validation tie on original teaching data."""
    validation = pd.DataFrame(
        {"Signal close USD": [100] * 3, "Open USD": [103] * 3, "Close USD": [104] * 3}
    )
    audit = validation_audit(validation, np.array([0.50, 0.54, 0.58]))
    # Separate holdout illustration: this quote never enters the selection function.
    holdout = pd.DataFrame(
        {"Signal close USD": [100], "Open USD": [100], "Close USD": [99]}
    )
    audit["Illustrative holdout shares"] = [
        tr.account(holdout, [0.50 > gate]).Shares.iloc[0] for gate in audit.Gate
    ]
    return audit.rename(columns={"Gate": "Gate %"}).assign(
        **{"Gate %": 100 * audit.Gate}
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--gate-tie-case"]:
        print("Original synthetic teaching data | exact validation tie, no fills")
        print(gate_tie_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
