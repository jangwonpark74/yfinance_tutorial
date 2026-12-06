"""Export an auditable watchlist

Can you build a small price report without concealing a stale or absent ticker?

Batch-download ordinary closes for SPY, QQQ and IWM and keep all requested columns. Do not discard a ticker just because it returned no prices.
For each ticker, inspect its last valid date against the panel’s last date. Calculate the latest price change only if both adjacent panel rows have prices.
Export with --csv output/watchlist.csv. Inspect each ticker’s observation date alongside its status, the source mode and the UTC collection time.

Blank out the last close for one symbol in a copy of the input. Which fields should become missing and which earlier date should remain visible?

At panel end means aligned within this response, not guaranteed current by an exchange calendar. Price change excludes cash distributions and is not a trading recommendation.

Theory
------
There are two questions on a watchlist: “What's the last price I know?” and “How much did it change
over the latest session?” A Friday price answers the first. Without Thursday's price it cannot
answer the second. Conversely, a valid Thursday price is stale when the rest of the list has reached
Friday. Read the date and status beside the price before comparing the changes.
"""

import lab
import pandas as pd
import yfinance as yf

SYMBOLS = ["SPY", "QQQ", "IWM"]


def fetch():
    raw = yf.download(
        SYMBOLS, period="5d", auto_adjust=False, threads=2, progress=False
    )
    return lab.dated(lab.check(raw)["Close"].reindex(columns=SYMBOLS))


def explore(frame):
    prices = lab.usable_prices(lab.daily_panel(frame).reindex(columns=SYMBOLS))
    rows = []
    for symbol, series in prices.items():
        last = series.last_valid_index()
        at_end = last == prices.index[-1]
        change = series.pct_change(fill_method=None).iloc[-1] * 100
        rows.append(
            {
                "Ticker": symbol,
                "Last date": last,
                "Last close": series.loc[last] if last is not None else None,
                "Latest change %": change,
                "Status": (
                    "missing"
                    if last is None
                    else "at panel end" if at_end else "lagging"
                ),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
