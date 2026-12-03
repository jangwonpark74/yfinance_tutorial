r"""Follow a five-day trend signal into a cash account

If SPY rose over the last five sessions, what would a next-open order actually have earned after both fees?

At each signal close, measure the five-session adjusted return. When it is positive, size whole shares from available cash against a limit set 2% above the ordinary close, rounded down to cents.
If the next open exceeds the limit, cancel the order. Otherwise buy at the open and sell at that session’s close, paying 5 bp on each notional. Replay daily entry under identical rules and keep zero-interest cash as a second benchmark.

Export the ledger. Reconcile one fill as shares times (close minus open), less both fees. Then run --benchmark-case. Can a rule beat daily entry and still lose money relative to cash?

Daily bars do not establish that an auction would have filled the requested size. Both trading accounts are flat overnight; daily entry is not buy-and-hold.

Theory
------
A buy signal isn't a purchase. Before the open, imagine an account with $10,000, yesterday's signal
close of $100, and an instruction not to pay above $102. Allowing for the 5 basis-point entry fee,
it can request at most 97 whole shares at its limit. If the fund opens at $103, it buys none,
whatever happens later that day.

Compare with a daily-entry account facing the same limit and fees to ask whether the timing helped.
Compare with cash to ask whether the account actually made money. Beating the first comparator does
not guarantee beating the second.

If \(E_0\) is starting cash and \(E_T^{\mathrm{rule}}\) and
\(E_T^{\mathrm{daily}}\) are ending equity in the two trading accounts, report
both comparisons on that same starting-capital basis:
\[
R_{\mathrm{rule}}=\frac{E_T^{\mathrm{rule}}-E_0}{E_0},\qquad
R_{\mathrm{rule}}-R_{\mathrm{daily}}=
\frac{E_T^{\mathrm{rule}}-E_T^{\mathrm{daily}}}{E_0}.
\]
The first can be negative when the second is positive. The cash
benchmark is flat because this exercise assumes no interest.

The fictional tape gives the rule two preassigned entry signals. Both books
fill the first order and lose money; the rule skips a larger second loss.
Both try to enter the third session, but the $103 open exceeds the $102 limit,
so neither earns the later rally. The rule beats daily entry but both finish
below $10,000 cash. The example audits account comparisons, not how the five-day
signal is estimated or whether it outperforms in real markets.
"""

import sys

import holding_period as hp
import lab
import numpy as np
import pandas as pd
import trade_replay as tr

CAPABILITY = (
    "yf.download + lagged trend + cash ledger",
    "Costed rule, daily entry and cash by trade date",
    3,
)


def fetch():
    return tr.bars("SPY")[["Date", *hp.PRICES]]


def explore(frame, *, expected_sessions=None):
    days = hp.test_year(hp.panel(frame, expected_sessions=expected_sessions))
    enter = hp.trend(days)
    tickets = tr.account(days, enter)
    daily = tr.account(days, np.ones(len(days)))
    evidence = days[
        ["Trade date", "Trailing 5d bp", "Signal close USD", "Open USD", "Close USD"]
    ]
    return (
        evidence.assign(Enter=enter)
        .join(tickets)
        .assign(
            **{
                "Daily entry USD": daily["Equity USD"],
                "Cash USD": tr.START_USD,
            }
        )
        .reset_index()
    )


def benchmark_case():
    """Contrast relative and absolute results on one invented execution tape."""
    days = pd.DataFrame(
        {
            "Signal close USD": [100] * 3,
            "Open USD": [100, 100, 103],
            "Close USD": [99, 90, 110],
        }
    )
    rows = []
    for name, signals in (
        ("Rule", [1, 0, 1]),
        ("Daily entry", [1, 1, 1]),
        ("Cash", [0, 0, 0]),
    ):
        account = tr.account(days, signals)
        ending = account["Equity USD"].iloc[-1]
        rows.append(
            (
                name,
                sum(signals),
                account.Requested.gt(0).sum(),
                account.Shares.gt(0).sum(),
                ending,
                100 * (ending - tr.START_USD) / tr.START_USD,
            )
        )
    result = pd.DataFrame(
        rows,
        columns=[
            "Book",
            "Signals",
            "Requests",
            "Fills",
            "Ending equity USD",
            "Net return %",
        ],
    )
    daily_return = result.loc[result.Book.eq("Daily entry"), "Net return %"].item()
    return result.assign(
        **{"Excess over daily entry pp": result["Net return %"] - daily_return}
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--benchmark-case"]:
        print("Original synthetic teaching data | same execution rules and start cash")
        print(benchmark_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
