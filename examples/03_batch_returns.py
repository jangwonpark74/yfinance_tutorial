r"""Compare two tickers on the same dates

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

The optional synthetic case uses four consecutive sessions on one shared
calendar. The Tuesday price is missing for B only. Differencing first
preserves A’s +5% Tuesday and 0% Wednesday observations; B’s Wednesday
one-session change is unknown. An inner join on price availability before
differencing discards Tuesday for both. It then labels the Monday-to-Wednesday
moves of +5% and +21% as Wednesday changes. Those two-session returns are
valid only with their longer horizon stated, for example:
\[
\frac{P_{\mathrm{B,Wed}}}{P_{\mathrm{B,Mon}}}-1
=\frac{121}{100}-1=21\%.
\]
Thursday has valid one-session returns for both assets under either method.
Drop missing pairs after constructing returns on the intended session grid.
If both bars are absent on a date, the provider's union cannot supply that
row; use an independently specified calendar to detect it.

Run `uv run --offline --no-sync python examples/03_batch_returns.py --alignment-case`
and compare the dates and prior-price labels before using the paired sample.

"""

import sys

import pandas as pd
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


def alignment_case():
    """Contrast return-first processing with a premature complete-price join."""
    frame = pd.DataFrame({
        "Date": ["2025-02-03", "2025-02-04", "2025-02-05", "2025-02-06"],
        "A": [100, 105, 105, 115.50],
        "B": [100, None, 121, 133.10],
    })
    returns = ["A change %", "B change %"]
    proper = explore(frame).set_index("Date")[returns]
    proper.columns = ["A session %", "B session %"]
    complete = frame.dropna(subset=["A", "B"])
    misleading = explore(complete).set_index("Date")[returns]
    misleading.columns = ["A drop-first %", "B drop-first %"]
    misleading["Drop-first prior date"] = misleading.index.to_series().shift()
    return proper.join(misleading)


if __name__ == "__main__":
    if sys.argv[1:] == ["--alignment-case"]:
        print("Original synthetic data: four scheduled sessions, B is missing on Tuesday.")
        print(alignment_case().to_string(na_rep="Withheld", float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
