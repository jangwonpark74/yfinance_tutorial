"""Compare two tickers on the same dates

How do you turn a multi-ticker download into comparable return columns?

Request SPY and QQQ together. With group_by="column", selecting Adj Close removes the field level of the column index.
Reindex to the requested tickers so an absent symbol remains visible as a missing column. Keep Yahoo’s union of dates.
Compute changes within each column with filling disabled. A missing price or missing prior observation means an unknown change.

Add IWM to the symbol list and rerun live. Which rows have prices but no measurable one-session change?

Do not drop incomplete rows before calculating changes: doing so can silently turn a multi-session move into a one-session return.

Theory
------
A return belongs to a pair of prices. If one fund has closes on Monday and Wednesday but no
Tuesday close, its Wednesday-to-Monday ratio measures two intervals, not Wednesday’s daily
move. Computing each column’s change before comparing funds keeps both affected one-day
returns unknown without throwing away the other fund’s valid prices. That matters when the
next calculation averages returns across the same day.
"""

import yfinance as yf
import lab


SYMBOLS = ["SPY", "QQQ"]


def fetch():
    panel = yf.download(
        SYMBOLS,
        period="5d",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
    )
    return lab.dated(lab.check(panel)["Adj Close"].reindex(columns=SYMBOLS))


def explore(frame):
    prices = lab.daily_panel(frame)
    changes = lab.usable_prices(prices).pct_change(fill_method=None).mul(100).add_suffix(" change %")
    return prices.join(changes).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
