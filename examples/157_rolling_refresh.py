"""Refresh a Microsoft classifier every 21 sessions

What information is a repeatedly refitted classifier actually allowed to use?

At each 21-observation block boundary take only the most recent 252 eligible labels and refit the classifier. Use the resulting probability throughout that block without updating its coefficients.
Translate the score into a cash allocation after the signal close. Replay the next observed bar using the published USD open and close.

Compare Last fit outcome at the start and end of two adjacent blocks. Which data would have been unavailable to the earlier fit? Run --calendar-case to see when a gap in the bar dates blocks the replay.

Refreshing more often increases estimation noise and does not guarantee a faster or more profitable response. A simulated fill is not a broker transaction.

Theory
------
New prices arrive more often than this model goes back to school. At a refit, take the most recent
252 eligible sessions whose outcomes are known. Train the model and leave its weights unchanged for
the next 21 evaluation observations. Tomorrow's inputs can change tomorrow's forecast even though
the model hasn't been fitted again.

At the next refit some old outcomes drop out as newer ones enter. That may help if the market
relationship changes, but it also throws away observations. Today's loss can inform a later fit; it
can't change the probability used for today's trade.

Suppose the only fee-clearing outcome rolls out of the 252-row window.
The window is still full, but it now has only one label: did not clear fees.
A return exactly at the hurdle belongs to that group, too. At 5 basis
points per side, a $19.99 open and $20.01 close earn two cents per share
before fees and pay exactly two cents in fees. The classifier treats
machine rounding at that boundary as a tie, not a win. A $20.02 close
still clears fees. This replay stops rather than presenting an unfitted classifier as a zero probability
or silently carrying forward last block's model. Check both the date range
and the two outcome counts before interpreting a fitted probability.

By default, 21 means 21 observed evaluation bars. The data alone do not show whether
an absent date was an exchange closure or a missing observation. Shifting across a
missing scheduled bar would link the current signal to a later open and misstate the
one-session design. For research on local inputs, pass expected_sessions to explore
(or to the shared trade_replay.replay function): provide the complete independent list
of ISO session dates for the full input period, including the training window. The
guard refuses missing or unexpected bars before building features, labels or model fits.
It does not fetch a calendar, infer closures, or prove intraday data completeness.

In the fictional case the file has Tuesday and Thursday bars. If Wednesday was closed,
the same two dates match the schedule. If Wednesday was a trading session, the guard
withholds the replay. This checks dates only; two bars do not suffice to fit the model.
"""

import sys

import lab
import pandas as pd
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


def explore(frame, *, expected_sessions=None):
    return tr.replay(
        frame, decide, SCORE, refit=21, expected_sessions=expected_sessions
    )


def calendar_case():
    """One fictional gap, two calendars; check dates without attempting to fit."""
    observed = ["2025-01-07", "2025-01-09"]
    bars = pd.DataFrame({"Date": observed})
    rows = []
    for scenario, schedule in (
        ("Wednesday closed", observed),
        ("Wednesday scheduled", ["2025-01-07", "2025-01-08", "2025-01-09"]),
    ):
        try:
            tr.require_session_schedule(bars, schedule)
        except ValueError as error:
            rows.append((scenario, "Refused", str(error)))
        else:
            rows.append((scenario, "Dates match", "Calendar check only"))
    return pd.DataFrame(rows, columns=["Fictional calendar", "Date check", "Detail"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--calendar-case"]:
        print("Original synthetic teaching data | no fitted model or execution")
        print(calendar_case().to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
