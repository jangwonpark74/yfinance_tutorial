"""Compare correlations with their sample counts

How closely did stock, Treasury and gold ETF daily returns move together?

Collect adjusted closes for SPY, TLT and GLD. Convert each column to returns before dropping anything.
For each distinct pair count rows where both returns exist.
Report the pairwise Pearson correlation with that count, leaving fewer than three pairs undefined.

Remove a GLD observation. Which correlations lose observations and which are unaffected?

Correlation of price levels is not return correlation. Different pairwise samples may not produce a consistent portfolio covariance matrix.

Theory
------
Correlation divides the covariance of paired returns by the product of their standard
deviations. Doubling one fund’s returns therefore changes its volatility but not its
correlation with the other fund. A constant series has no standard deviation and hence no
defined correlation, even if it always stays flat when its peer moves. Check the paired
count: different pairs in the same table can use different dates and need not describe a
single common sample.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("yf.download + corr", "Pairwise correlations with counts", 3)


def fetch():
    symbols = ["SPY", "TLT", "GLD"]
    raw = yf.download(
        symbols,
        period="3mo",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Adj Close"].reindex(columns=symbols))


def explore(frame):
    changes = lab.usable_prices(lab.daily_panel(frame)).pct_change(fill_method=None)
    rows = []
    for i, a in enumerate(changes.columns):
        for b in changes.columns[i + 1 :]:
            data = changes[[a, b]].dropna()
            corr = (
                data[a].corr(data[b])
                if len(data) >= 3 and data.nunique().min() > 1
                else None
            )
            rows.append(
                {
                    "Asset": a,
                    "Peer": b,
                    "Paired returns": len(data),
                    "Correlation": corr,
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
