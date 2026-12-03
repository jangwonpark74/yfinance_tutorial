r"""See what a dividend changes

Why can two close-to-close returns for the same ETF disagree?

Request SPY for March 18–26, 2025 with corporate actions and both close columns. The end date is exclusive.
First, calculate the percentage change from the preceding observed row separately for Close and Adj Close. The first row has no preceding price.
Then find the dividend row and compare the ordinary price move with the eligible holder’s return, which includes the dividend.

Start with a $100 close, a $98 next close, and a $2 dividend. What are the price return and eligible holder’s return? Then use the settlement case to explain why the dividend does not count as spendable cash yet.

Close with auto_adjust=False is Yahoo’s ordinary close, not proof of as-traded, point-in-time prices. The reconstruction assumes consistent per-share units and excludes split or unknown-action rows. Adj Close history can be revised.

Theory
------
Did the shareholder lose $2, or did $2 move from one pocket to another? Imagine owning a $100 share
before it goes ex-dividend, the day new buyers no longer qualify for the payment. If it closes at
$98 and you are owed $2, you still have $100 before tax. The share price fell 2%; your holding did
not.

For this interval the gross return factor is \(\frac{P_1+D}{P_0}\): divide the ending share price
plus the dividend by the starting share price. A factor of one means you broke even. Over many
dates, adjusted closes let you compare values on a distribution-adjusted basis. They are not prices
you could have traded at; don't add the same dividend a second time.

The reconstruction treats dividend cash as earned on the ex-date by an
eligible holder; it is not a same-day cash payment or a reinvestment model.
A reported zero dividend contributes zero. A missing cash or split field
leaves the reconstruction unknown, while the price-only calculation can
remain available. The comparison with Adj Close is diagnostic, not an
identity: price adjustment and reinvestment conventions can differ. Do
not add the distribution to the adjusted return a second time. Returns compare adjacent
observed rows. A blank close breaks both adjacent comparisons, but a completely absent
row cannot be detected without a separate session calendar.

**Worked case: a dividend receivable is not spendable cash.** Run `--settlement-case` to follow
two synthetic shares through separate ex-dividend and payment sessions. The holder
starts with no cash. The close drops from $100 to $98 on the ex-date, and a $2
dividend per share adds a $4 receivable, keeping NAV at $200. Neither the $4
receivable nor the ex-date return is evidence that cash has arrived.

\[
V_t = nP_t + C_t + A_t,\qquad
\Delta C_{\mathrm{pay}} = -\Delta A_{\mathrm{pay}} = nD.
\]

Here \(n\) is the fixed share count, \(P_t\) is the ordinary close, \(C_t\)
is cash and \(A_t\) is the outstanding dividend receivable. At payment, the
receivable becomes cash without adding to NAV again. The price is $101 both
immediately before and on the payment session, so NAV stays at $206 and the
payment-session return is zero. On the last session the price is back at $100,
but ending wealth is $204, a 2% holding-period return without reinvestment.
The case assumes a fully entitled holder, no taxes or fees, and a known payment
schedule. The default yfinance replay does not infer that schedule.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf


def fetch():
    bars = yf.Ticker("SPY").history(
        start="2025-03-18", end="2025-03-26", auto_adjust=False, actions=True
    )
    return lab.dated(bars[["Close", "Adj Close", "Dividends", "Stock Splits"]])


def explore(frame):
    """Compare the returns from two separate price series."""
    rows = lab.daily_panel(frame).reset_index()
    close = lab.usable_prices(rows["Close"])
    adjusted_close = lab.usable_prices(rows["Adj Close"])

    rows["Close change %"] = close.pct_change(fill_method=None) * 100
    rows["Adj Close change %"] = adjusted_close.pct_change(fill_method=None) * 100
    return add_dividend_check(rows, close)


def add_dividend_check(frame, close):
    """Add the holder-return comparison only when the required inputs are known."""
    previous = close.shift()
    cash = pd.to_numeric(frame["Dividends"], errors="coerce")
    split = pd.to_numeric(frame["Stock Splits"], errors="coerce")
    good_cash = cash.notna() & cash.ge(0) & np.isfinite(cash)
    no_split = split.notna() & split.eq(0)
    good_prices = previous.notna() & close.notna()
    eligible = good_cash & no_split & good_prices
    frame["Dividend contribution pp"] = (100 * (cash / previous)).where(eligible)
    frame["Cash-inclusive return %"] = (100 * ((close + cash) / previous - 1)).where(
        eligible
    )
    frame["Adjusted minus cash-inclusive pp"] = (
        frame["Adj Close change %"] - frame["Cash-inclusive return %"]
    )
    status = pd.Series("Reconstructed", index=frame.index)
    status.loc[~good_cash] = "Missing or invalid dividend"
    status.loc[~no_split] = "Split or unknown split status"
    status.loc[~good_prices] = "Missing close pair"
    frame["Reconstruction status"] = status
    return frame


def settlement_case():
    shares, cash, receivable = 2, 0, 0
    rows = []
    for stage, close, ex_cash_per_share, pay in (
        ("Before ex-date", 100, 0, False),
        ("Ex-date", 98, 2, False),
        ("Before payment", 101, 0, False),
        ("Payment", 101, 0, True),
        ("Last session", 100, 0, False),
    ):
        receivable += shares * ex_cash_per_share
        if pay:
            cash += receivable
            receivable = 0
        rows.append(
            (stage, close, cash, receivable, shares * close + cash + receivable)
        )
    ledger = pd.DataFrame(
        rows,
        columns=[
            "Stage",
            "Close $",
            "Cash $",
            "Receivable $",
            "NAV $",
        ],
    )
    ledger["Session return %"] = 100 * ledger["NAV $"].pct_change(fill_method=None)
    ledger["Holding return %"] = 100 * (ledger["NAV $"] / ledger["NAV $"].iloc[0] - 1)
    return ledger


if __name__ == "__main__":
    if sys.argv[1:] == ["--settlement-case"]:
        print("Original synthetic data: dividend accrual and later cash payment.")
        print(
            settlement_case().to_string(
                index=False,
                float_format=lambda value: f"{value:.2f}",
                na_rep="No prior NAV",
            )
        )
    else:
        lab.run(__file__, fetch, explore)
