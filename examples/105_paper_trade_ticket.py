r"""Turn a breakout thesis into a cash-limited paper ticket

If MSFT clears its recent high next session, what size fits a hypothetical cash account, and what happens if it gaps through the stop?

Use the latest 21 prior daily bars to set an entry trigger one cent above the 20-session high. Estimate daily range over 20 sessions, including overnight gaps.
Model an exit two average ranges below the trigger or four above it. Size whole shares using both available cash and a $50 risk budget, including assumed trading costs.
Compare a stop fill with one another range lower. If price opens above the planned entry, stand aside rather than assuming a fill at the trigger.

Change the fee or the $50 budget, one at a time. Which limit binds first? If the stressed loss exceeds your paper budget, reduce size or skip the setup.

This is a conditional next-session worksheet, not an order or a backtest. Levels assume no intervening split. The trigger may never trade, the stop is not guaranteed, and the gap scenario is not a worst-case bound.

Theory
------
Being able to afford a trade is not the same as being able to afford its planned loss. With a
hypothetical $100 entry and a 0.1% fee, one share costs $100.10. Selling at a $96 stop after the
exit fee brings back $95.904. The planned loss is \(100.10-95.904=4.196\ \mathrm{USD}\) per share. A
$50 loss budget therefore permits 11 whole shares, not 12, and less if the cash account can't fund
11.

“Planned” matters: if the market opens below the stop, the sale may bring in less than $95.904. The
share count was fixed beforehand. A stop is not insurance that caps the actual loss at $50.

Require a valid high, low and close on all 21 observed bars before sizing.
A missing high can hide the highest entry reference; a missing prior close
can hide an overnight gap. A maximum over whatever terms remain is not the
true range. Withhold the ticket rather than trading more shares on the basis
of an understated range. This does not prove every scheduled session is present.

Run python examples/105_paper_trade_ticket.py --gap-budget-case. With the
same 100 USD entry, 50 USD loss budget and 10 bp fee per side, sizing at the
96 USD stop permits 11 shares. An exit at 94 USD would lose 68.13 USD.
Sizing for that 94 USD stress instead permits eight shares and a modeled
loss of 49.55 USD. Both policies obey the same entry cash limit.

For entry \(P\), modeled exit \(X\) and one-way fee \(f\), per-share loss is
\(P(1+f)-X(1-f)\). Change the assumed exit before taking the whole-share
floor, not after the order is sized. Even the eight-share ticket loses
81.52 USD if the exit is 90 USD. The stress price helps choose size; it
does not set a maximum loss or predict a fill.

A ticket that uses its budget exactly still fits. For example, at a
292.22 USD entry and 267.78 USD exit with 10 bp per side, the loss is
exactly 25 USD per share, so a 50 USD budget permits two shares. Use
the stated decimal values before taking the whole-share floor; rounding
the loss or adding a tolerance can admit a ticket that exceeds its limit.
"""

import sys
from fractions import Fraction

import lab
import numpy as np
import pandas as pd
import yfinance as yf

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


def ticket_size(entry, assumed_exit, cash, budget, fee):
    """Apply the same cash and loss limits at the stated exit assumption."""
    # Interpret the quoted prices, fees and limits as stated decimal numbers.
    entry, assumed_exit, cash, budget, fee = map(
        lambda value: Fraction(str(value)), (entry, assumed_exit, cash, budget, fee)
    )
    if not (
        entry > 0 and assumed_exit >= 0 and cash >= 0 and budget >= 0 and 0 <= fee < 1
    ):
        raise ValueError("need valid prices, nonnegative limits and a fee below 100%")
    cost = entry * (1 + fee)
    loss = cost - assumed_exit * (1 - fee)
    if loss <= 0:
        raise ValueError("sizing exit must imply a positive loss per share")
    return min(cash // cost, budget // loss)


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
    shares = ticket_size(entry, stop, cash, budget, fee)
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


def gap_budget_case():
    """Compare two sizes under the same fictional exit paths and costs."""
    entry, cash, budget, fee = 100.0, 10_000, 50, 0.001
    cost = entry * (1 + fee)
    rows = []
    for policy, assumed in (
        ("Size at planned stop", 96),
        ("Size at stressed exit", 94),
    ):
        shares = ticket_size(entry, assumed, cash, budget, fee)
        losses = [shares * (cost - fill * (1 - fee)) for fill in (96, 94, 90)]
        rows.append((policy, assumed, shares, shares * cost, budget, *losses))
    return pd.DataFrame(
        rows,
        columns=[
            "Policy",
            "Sizing exit USD",
            "Shares",
            "Entry cash USD",
            "Budget USD",
            "Loss at 96 USD",
            "Loss at 94 USD",
            "Loss at 90 USD",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--gap-budget-case"]:
        print("Original synthetic data: 100 USD entry, 10 bp per side; fills assumed.")
        print(gap_budget_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
