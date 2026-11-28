"""See what a dividend changes

Why can two close-to-close returns for the same ETF disagree?

Request SPY for March 18–26, 2025 with corporate actions and both close columns. The end date is exclusive.
Compute the one-session percentage change independently for Close and Adj Close. The first row has no preceding observation.
Find the nonzero Dividends row. Rebuild the one-interval holder return as the ordinary price return plus the dividend per prior dollar, then compare it with the adjusted-close return.

The synthetic $100 to $98 move has a $2 dividend. Reconcile the price loss and the cash accrual, then explain why the next row with an unknown dividend has no reconstructed return.

Close with auto_adjust=False is Yahoo’s ordinary close, not proof of as-traded, point-in-time prices. The reconstruction assumes consistent per-share units and excludes split or unknown-action rows. Adj Close history can be revised.

Theory
------
On an ex-dividend date, compare two balance sheets, not just two price tags. If a share
closes at $100 before a $2 distribution and at $98 afterward, the price return is −2%, but
the eligible holder has $98 of stock plus $2 receivable: no loss before tax. Over this single
interval the holder’s gross return factor is (ending price + dividend) / starting price.
Adjusted-close ratios aim to carry distributions through a longer series; an adjusted level
is not the price paid for a share.

The reconstruction treats dividend cash as earned on the ex-date by an
eligible holder; it is not a same-day cash payment or a reinvestment model.
A reported zero dividend contributes zero. A missing cash or split field
leaves the reconstruction unknown, while the price-only calculation can
remain available. The comparison with Adj Close is diagnostic, not an
identity: price adjustment and reinvestment conventions can differ. Do
not add the distribution to the adjusted return a second time.
"""

import numpy as np
import pandas as pd
import yfinance as yf
import lab


def fetch():
    bars = yf.Ticker("SPY").history(
        start="2025-03-18", end="2025-03-26", auto_adjust=False, actions=True
    )
    return lab.dated(bars[["Close", "Adj Close", "Dividends", "Stock Splits"]])


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    for price in ["Close", "Adj Close"]:
        frame[f"{price} change %"] = lab.usable_prices(frame[price]).pct_change(fill_method=None) * 100
    close = lab.usable_prices(frame["Close"])
    previous = close.shift()
    cash = pd.to_numeric(frame["Dividends"], errors="coerce")
    split = pd.to_numeric(frame["Stock Splits"], errors="coerce")
    good_cash = cash.notna() & cash.ge(0) & np.isfinite(cash)
    no_split = split.notna() & split.eq(0)
    good_prices = previous.notna() & close.notna()
    eligible = good_cash & no_split & good_prices
    frame["Dividend contribution pp"] = (100 * (cash / previous)).where(eligible)
    frame["Cash-inclusive return %"] = (100 * ((close + cash) / previous - 1)).where(eligible)
    frame["Adjusted minus cash-inclusive pp"] = frame["Adj Close change %"] - frame["Cash-inclusive return %"]
    status = pd.Series("Reconstructed", index=frame.index)
    status.loc[~good_cash] = "Missing or invalid dividend"
    status.loc[~no_split] = "Split or unknown split status"
    status.loc[~good_prices] = "Missing close pair"
    frame["Reconstruction status"] = status
    return frame


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
