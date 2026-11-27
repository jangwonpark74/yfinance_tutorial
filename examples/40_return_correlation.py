"""Compare correlations with their sample counts

How closely did stock, Treasury and gold ETF daily returns move together?

Collect adjusted closes for SPY, TLT and GLD. Convert each column to returns before dropping anything.
For each distinct pair count rows where both returns exist.
Report the pairwise Pearson correlation with that count, leaving fewer than three pairs undefined.

Remove a GLD observation. Which correlations lose observations and which are unaffected?

Correlation of price levels is not return correlation. Different pairwise samples may not produce a consistent portfolio covariance matrix.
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
    changes = frame.set_index("Date").sort_index().pct_change(fill_method=None)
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
