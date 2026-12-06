r"""Measure the effect of a close-to-close execution delay

How sensitive is a trend illustration to when a closing signal can first be traded?

Read the saved adjusted closes for SPY in date order.
Compare two exposure conventions over the same post-warmup dates.

Locate a crossover and label the signal, hypothetical trade and earned-return dates by hand.

The first path assumes idealized execution at the signal close. Both omit costs and pay zero on cash.

Theory
------
Draw three closes in order: Monday, Tuesday, Wednesday. The return labeled Wednesday runs from
Tuesday's close to Wednesday's close. The idealized rule assigns it using Tuesday's closing signal;
the delayed rule uses Monday's, allowing Tuesday's close for execution. If the two signals agree,
that return counts the same way in both accounts. If they differ, you can point to the exact gain or
loss affected by waiting. Using Wednesday's signal would let the move itself help decide whether the
account owned it.

The ledger keeps every row where the exposures disagree, in addition to the
regular wealth snapshots. Its execution reference close is the start of the return
interval, not proof that a trade occurred on that date. The idealized and delayed
columns show which earlier closes supplied the two decisions. The interval
effect subtracts the delayed return from the idealized return on that row; it is
not the difference between the two compounded account balances.

**Worked case: delayed entry and delayed exit are separate effects.** Run `--delay-case`.
A three-close moving average makes the timing visible on seven synthetic prices:
100, 100, 100, 110, 121, 99, 90. At 110 the trend turns on. The idealized
path holds for the 110-to-121 gain, but the delayed path has not entered.
Both paths hold for 121 to 99. The signal at 99 switches off, but only the
idealized path avoids the following decline from 99 to 90.

\[
r^{\mathrm{ideal}}_t=s_{t-1}r_t,\qquad
r^{\mathrm{delayed}}_t=s_{t-2}r_t,\qquad
r_t=P_t/P_{t-1}-1.
\]

Starting both paths at 100 before the first shared evaluation interval,
they end at 90.00 and 74.38. The result is sensitive to the order of gains
and losses; delaying a trade is not necessarily worse on another path.
The same-close convention is a comparison, not an assumption that a signal
computed from the official closing price can fill at that price.
"""

import sys

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + trend delay",
    "Measure the effect of a close-to-close execution delay",
    3,
)


def fetch():
    return q.adjusted("SPY")


def delay_ledger(p, lookback):
    r = p.pct_change(fill_method=None)
    ma = p.rolling(lookback).mean()
    signal = p.gt(ma).where(ma.notna()).astype(float)
    close_dates = p.index.to_series()
    out = pd.DataFrame(
        {
            "Asset return %": 100 * r,
            "Idealized exposure": signal.shift(1),
            "Delayed exposure": signal.shift(2),
            "Idealized signal close": close_dates.shift(1),
            "Delayed signal close": close_dates.shift(2),
            "Execution reference close": close_dates.shift(1),
        }
    ).dropna()
    if out.empty:
        raise ValueError(
            f"need observations after the {lookback}-session warm-up and two-close delay"
        )
    held_now = r.loc[out.index] * out["Idealized exposure"]
    held_later = r.loc[out.index] * out["Delayed exposure"]
    out["Idealized"] = 100 * (1 + held_now).cumprod()
    out["Delayed"] = 100 * (1 + held_later).cumprod()
    out["Idealized less delayed pp"] = 100 * (held_now - held_later)
    return out


def explore(frame):
    out = delay_ledger(q.prices(frame)["SPY"], 50)
    disagreements = out["Idealized exposure"].ne(out["Delayed exposure"])
    keep = set(out.index[::21]) | set(out.index[disagreements]) | {out.index[-1]}
    return out.loc[sorted(keep)].reset_index()


def delay_case():
    prices = pd.Series(
        [100, 100, 100, 110, 121, 99, 90],
        index=pd.Index(
            [
                "2026-01-05",
                "2026-01-06",
                "2026-01-07",
                "2026-01-08",
                "2026-01-09",
                "2026-01-12",
                "2026-01-13",
            ],
            name="Date",
        ),
    )
    return delay_ledger(prices, 3).reset_index()


if __name__ == "__main__":
    if sys.argv[1:] == ["--delay-case"]:
        print("Original synthetic data: a trend signal switches on and off.")
        print(delay_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
