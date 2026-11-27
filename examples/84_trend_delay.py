"""Measure the effect of a close-to-close execution delay

How sensitive is a trend illustration to when a closing signal can first be traded?

Read the saved adjusted closes for SPY in date order.
Compare two exposure conventions over the same post-warmup dates.

Locate a crossover and label the signal, hypothetical trade and earned-return dates by hand.

The first path assumes idealized execution at the signal close. Both omit costs and pay zero on cash.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + trend delay",
    "Measure the effect of a close-to-close execution delay",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    r = p.pct_change(fill_method=None)
    ma = p.rolling(50).mean()
    signal = p.gt(ma).where(ma.notna()).astype(float)
    out = pd.DataFrame(
        {"Idealized": r * signal.shift(1), "Delayed": r * signal.shift(2)}
    ).dropna()
    if out.empty:
        raise ValueError("need observations after the 50-session warm-up and two-close delay")
    wealth = 100 * (1 + out).cumprod()
    return wealth.iloc[
        sorted(set([*range(0, len(wealth), 21), len(wealth) - 1]))
    ].reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
