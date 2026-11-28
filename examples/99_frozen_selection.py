"""Select a lookback before opening the holdout

What happens when a trend lookback is selected once in training and then frozen?

Read the saved adjusted closes for SPY in date order.
Compare three prespecified lookbacks on identical training dates and evaluate only the selected one on the holdout.

Change only the final test price. Check that the selected lookback and training return stay fixed.

This is one illustrative split with frictionless execution and zero cash yield. Repeated redesign after viewing the holdout is not out-of-sample research.

Theory
------
Selecting the best of several noisy rules tends to select some luck along with any signal.
All three lookbacks therefore compete on dates for which even the slowest rule has warmed up,
and only the selection period chooses the winner. The later return asks what happened to that
single frozen choice relative to passive ownership. Switching to the best-looking test
lookback after reading the table would turn the holdout into another selection period.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + frozen selection",
    "Select a lookback before opening the holdout",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    r = p.pct_change(fill_method=None)
    candidates = {}
    for n in (20, 50, 100):
        ma = p.rolling(n).mean()
        held = p.gt(ma).where(ma.notna()).astype(float).shift(2)
        candidates[n] = held * r
    panel = pd.DataFrame(candidates).dropna()
    if len(panel) < 3:
        raise ValueError("need at least three common post-warmup observations for selection and holdout")
    split = len(panel) * 2 // 3
    train = panel.iloc[:split]
    test = panel.iloc[split:]
    selected = (1 + train).prod().idxmax()
    rows = []
    for label, d in [("Selection", train), ("Untouched test", test)]:
        gross = 100 * ((1 + d[selected]).prod() - 1)
        buy = 100 * ((1 + r.loc[d.index]).prod() - 1)
        rows.append(
            {
                "Period": label,
                "Lookback": int(selected),
                "Start": d.index[0],
                "End": d.index[-1],
                "Rule return %": gross,
                "Passive return %": buy,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
