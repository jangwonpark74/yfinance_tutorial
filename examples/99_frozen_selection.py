"""Select a lookback before opening the holdout

What happens when a trend lookback is selected once in training and then frozen?

Read the saved adjusted closes for SPY in date order.
Compare three prespecified lookbacks on identical selection dates through a fixed June 2024 cutoff. Evaluate only the winner on later observations.

Append a later test price or change the first test price. Check that the selection dates, chosen lookback and selection return stay fixed.

This is one illustrative split with frictionless execution and zero cash yield. Repeated redesign after viewing the holdout is not out-of-sample research.

Theory
------
Selecting the best of several noisy rules tends to select some luck along with any signal.
All three lookbacks therefore compete on dates for which even the slowest rule has warmed up,
and only the selection period chooses the winner. The later return asks what happened to that
single frozen choice relative to passive ownership. Switching to the best-looking test
lookback after reading the table would turn the holdout into another selection period.
The cutoff is a fixed classroom calendar choice, not a function of the file length.
Compare the compounded wealth of each rule using the original price ratios. A round trip
that returns to its starting price is exactly flat. If rules tie, choose the shortest lookback.
A fraction-based split would move when observations are appended and could silently
feed old holdout dates back into selection. The cutoff is inclusive, and a weekend or
holiday does not need a price row. Appending observations does not protect against
revisions to the original selection prices; retain the original input for that audit.
A missing trading session can change a moving average, the execution lag, and
even the winning lookback without moving the cutoff. Pass an independent
`expected_sessions` calendar to `explore` to check the full tape before comparing
rules. Without it, windows and lags count observed rows, not scheduled sessions.
"""

from fractions import Fraction

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + frozen selection",
    "Select a lookback before opening the holdout",
    3,
)


def fetch():
    return q.adjusted("SPY")


SELECTION_END = "2024-06-30"


def selection_wealth(previous, current, held):
    """Compound exact price ratios on invested dates; cash earns zero."""
    wealth = Fraction(1)
    for before, after in zip(previous[held], current[held], strict=True):
        wealth *= Fraction(float(after)) / Fraction(float(before))
    return wealth


def explore(frame, *, expected_sessions=None):
    if expected_sessions is not None:
        lab.require_session_schedule(frame, expected_sessions)
    p = q.prices(frame)["SPY"]
    r = p.pct_change(fill_method=None)
    candidates = {}
    positions = {}
    for n in (20, 50, 100):
        ma = p.rolling(n).mean()
        held = p.gt(ma).where(ma.notna()).astype(float).shift(2)
        positions[n] = held
        candidates[n] = held * r
    panel = pd.DataFrame(candidates).dropna()
    in_selection = panel.index <= SELECTION_END
    train, test = panel.loc[in_selection], panel.loc[~in_selection]
    if len(train) < 2 or test.empty:
        raise ValueError(
            "need two common post-warmup selection rows and a row after the fixed cutoff"
        )
    previous = p.shift().loc[train.index]
    current = p.loc[train.index]
    wealth = {
        n: selection_wealth(previous, current, held.loc[train.index].eq(1))
        for n, held in positions.items()
    }
    selected = max(wealth, key=lambda n: (wealth[n], -n))
    rows = []
    for label, d in [("Selection", train), ("Untouched test", test)]:
        gross = 100 * ((1 + d[selected]).prod() - 1)
        buy = 100 * ((1 + r.loc[d.index]).prod() - 1)
        rows.append(
            {
                "Period": label,
                "Lookback": int(selected),
                "Selection cutoff": SELECTION_END,
                "Observations": len(d),
                "Start": d.index[0],
                "End": d.index[-1],
                "Rule return %": gross,
                "Passive return %": buy,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
