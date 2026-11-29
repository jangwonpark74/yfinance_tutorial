r"""Turn a breakout thesis into a cash-limited paper ticket

If MSFT clears its recent high next session, what size fits a hypothetical cash account, and what happens if it gaps through the stop?

Use the latest 21 prior daily bars to set an entry trigger one cent above the 20-session high. Estimate daily range over 20 sessions, including overnight gaps.
Model an exit two average ranges below the trigger or four above it. Size whole shares using both available cash and a $50 risk budget, including assumed trading costs.
Compare a stop fill with one another range lower. If price opens above the planned entry, stand aside rather than assuming a fill at the trigger.

Change the fee or the $50 budget, one at a time. Which limit binds first? If the stressed loss exceeds your paper budget, reduce size or skip the setup.

This is a conditional next-session worksheet, not an order or a backtest. Levels assume no intervening split. The trigger may never trade, the stop is not guaranteed, and the gap scenario is not a worst-case bound.

Theory
------
The share count must satisfy two limits at once: cash must cover the purchase including its
fee, and the planned loss at the stop must fit the dollar risk budget. With a hypothetical
$100 entry, $96 stop and 0.1% fee per side, each share risks \(100.10-95.904=4.196\ \mathrm{USD}\). A
$50 loss budget permits 11 whole shares, not 12. That budget assumes execution at the stop; a
lower gap exit increases loss per share even though the number ordered never changes.

Require a valid high, low and close on all 21 observed bars before sizing.
A missing high can hide the highest entry reference; a missing prior close
can hide an overnight gap. A maximum over whatever terms remain is not the
true range. Withhold the ticket rather than trading more shares on the basis
of an understated range. This does not prove every scheduled session is present.
"""

from math import floor

import numpy as np
import pandas as pd
import yfinance as yf

import lab

CAPABILITY = (
    "history + true range + sizing",
    "Conditional paper ticket and gap loss in USD",
    2,
)


def fetch():
    end = pd.Timestamp.now(tz="America/New_York").normalize()
    bars = yf.Ticker("MSFT").history(
        start=(end - pd.Timedelta(days=60)).date(), end=end.date(), auto_adjust=False
    )
    return lab.dated(lab.check(bars)[["High", "Low", "Close"]].tail(21))


def explore(frame):
    prices = lab.daily_panel(frame).tail(21)
    high, low, close = prices.High, prices.Low, prices.Close
    finite = np.isfinite(prices[["High", "Low", "Close"]]).fillna(False)
    valid = ((low > 0) & (low <= close) & (close <= high)).fillna(False)
    if len(prices) != 21 or not finite.all().all() or not valid.all():
        raise ValueError("need 21 valid, positive daily bars")
    prev = close.shift(1)
    true_range = pd.concat(
        [high - low, (high - prev).abs(), (low - prev).abs()], axis=1
    ).max(axis=1)
    atr = true_range.iloc[1:].mean()
    entry = round(high.iloc[1:].max() + 0.01, 2)
    stop, target = round(entry - 2 * atr, 2), round(entry + 4 * atr, 2)
    if not 0 < stop < entry:
        raise ValueError("range does not define a usable long stop")
    cash, budget, fee = 10_000, 50, 0.001  # USD, USD, 10 bp of notional per side
    cost = entry * (1 + fee)
    risk = cost - stop * (1 - fee)
    shares = min(floor(cash / cost), floor(budget / risk))
    if target * (1 - fee) <= cost:
        shares = 0  # Even reaching the target would not cover the assumed costs.
    cases = [
        ("At stop", stop),
        ("At target", target),
        ("Gap through stop", max(0, round(stop - atr, 2))),
    ]
    return pd.DataFrame(
        [
            {
                "Exit case": case,
                "Last bar": prices.index[-1],
                "Trigger USD": entry,
                "20-day range USD": atr,
                "Exit USD": fill,
                "Cash USD": cash,
                "Risk budget USD": budget,
                "Cost bp/side": fee * 10_000,
                "Shares": shares,
                "Net P/L USD": shares * (fill * (1 - fee) - cost),
            }
            for case, fill in cases
        ]
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
