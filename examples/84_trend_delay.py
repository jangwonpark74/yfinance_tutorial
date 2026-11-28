"""Measure the effect of a close-to-close execution delay

How sensitive is a trend illustration to when a closing signal can first be traded?

Read the saved adjusted closes for SPY in date order.
Compare two exposure conventions over the same post-warmup dates.

Locate a crossover and label the signal, hypothetical trade and earned-return dates by hand.

The first path assumes idealized execution at the signal close. Both omit costs and pay zero on cash.

Theory
------
Label each return by the close at which it ends. For the return ending Wednesday, the
idealized rule uses Tuesday’s closing signal; the delayed rule uses Monday’s, leaving
Tuesday’s close for execution. They differ on this interval only if those signals disagree.
This lets a reader locate exactly which price moves were gained or missed by waiting.
Multiplying Wednesday’s return by Wednesday’s signal instead would let that return help
decide whether to count itself.

The ledger keeps every row where the exposures disagree, in addition to the
regular wealth snapshots. Its execution reference close is the start of the return
interval, not proof that a trade occurred on that date. The idealized and delayed
columns show which earlier closes supplied the two decisions. The interval
effect subtracts the delayed return from the idealized return on that row; it is
not the difference between the two compounded account balances.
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
    close_dates = p.index.to_series()
    out = pd.DataFrame({
        "Asset return %": 100 * r,
        "Idealized exposure": signal.shift(1),
        "Delayed exposure": signal.shift(2),
        "Idealized signal close": close_dates.shift(1),
        "Delayed signal close": close_dates.shift(2),
        "Execution reference close": close_dates.shift(1),
    }).dropna()
    if out.empty:
        raise ValueError("need observations after the 50-session warm-up and two-close delay")
    held_now = r.loc[out.index] * out["Idealized exposure"]
    held_later = r.loc[out.index] * out["Delayed exposure"]
    out["Idealized"] = 100 * (1 + held_now).cumprod()
    out["Delayed"] = 100 * (1 + held_later).cumprod()
    out["Idealized less delayed pp"] = 100 * (held_now - held_later)
    disagreements = out["Idealized exposure"].ne(out["Delayed exposure"])
    keep = set(out.index[::21]) | set(out.index[disagreements]) | {out.index[-1]}
    return out.loc[sorted(keep)].reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
