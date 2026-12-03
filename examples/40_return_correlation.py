"""Compare correlations with their sample counts

How closely did stock, Treasury and gold ETF daily returns move together?

Collect adjusted closes for SPY, TLT and GLD. Convert each column to returns before dropping anything.
For each distinct pair count rows where both returns exist.
Report the pairwise Pearson correlation with that count, leaving fewer than three pairs undefined.

Run the optional --case. Each pair has the same number of observations. Why still refuse this assembled correlation matrix as a risk input?

Correlation of price levels is not return correlation. Different pairwise samples may not produce a consistent portfolio covariance matrix.

Theory
------
Do the funds tend to have unusually good days together and unusually bad days together? Pair their
returns by date and compare each with its own average. Covariance measures that joint movement;
dividing by both funds' standard deviations gives correlation, which describes the pattern without
depending on the size of the swings. Doubling every return of one fund leaves the correlation
unchanged.

If one fund never moves, there's no variation to compare and correlation is undefined, not zero.
Check the number of paired returns: two squares in the same table may describe different sets of
dates.

In the fictional case, A moves exactly with B on one set of dates and exactly with C on
another. B moves exactly against C on a third. Each individual Pearson coefficient is
valid on its four dates, but no date contains all three returns. Putting those coefficients
in one matrix produces a smallest eigenvalue of −1. With exposures (−1, 1, 1) to three
unit-variance assets, that matrix would imply variance of −3, which is impossible.
Equal sample counts do not align the samples. Withhold the covariance input rather than
quietly filling missing returns with zero or clipping eigenvalues without a model.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf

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


def pairwise_correlations(changes):
    """Keep both the correlation and the count on each pair's own dates."""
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


def explore(frame):
    changes = lab.usable_prices(lab.daily_panel(frame)).pct_change(fill_method=None)
    return pairwise_correlations(changes)


def incoherent_case():
    """Return the synthetic tape, valid pair estimates, and implied risk diagnostics."""
    moves = np.array([-3, -1, 1, 3]) / 128
    tape = pd.DataFrame(
        [
            *((a, a, None) for a in moves),
            *((a, None, a) for a in moves),
            *((None, a, -a) for a in moves),
        ],
        columns=["A", "B", "C"],
    )
    pairs = pairwise_correlations(tape)
    assets = list(tape.columns)
    matrix = pd.DataFrame(np.eye(len(assets)), index=assets, columns=assets)
    for a, b, _, rho in pairs.itertuples(index=False, name=None):
        matrix.loc[a, b] = matrix.loc[b, a] = rho
    eigenvalues = np.linalg.eigvalsh(matrix.to_numpy())
    exposures = np.array([-1, 1, 1])
    audit = {
        "Common return rows": len(tape.dropna()),
        "Smallest eigenvalue": eigenvalues[0],
        "Implied variance (unit variance inputs)": exposures
        @ matrix.to_numpy()
        @ exposures,
    }
    return tape, pairs, audit


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        _, pairs, audit = incoherent_case()
        print(pairs.round(6).to_string(index=False))
        print(f"Common return rows: {audit['Common return rows']}")
        print(f"Smallest eigenvalue: {audit['Smallest eigenvalue']:.1f}")
        print(
            f"Implied variance (unit variance inputs): {audit['Implied variance (unit variance inputs)']:.1f}"
        )
    else:
        lab.run(__file__, fetch, explore)
