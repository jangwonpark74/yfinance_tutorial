r"""Find historical neighbors of a market close

If today resembles an earlier stock-and-bond session, what happened after those analogues, and how different were their outcomes?

Turn SPY and TLT adjusted closes into four trailing features. Reserve the last quarter of eligible dates for evaluation.
Use the first evaluation close as the query. Find its five nearest training neighbors
with and without the bond feature, then average their next-session SPY returns.

Count the dates shared by the two lists and inspect when their outcomes were known.
Does a similar average necessarily mean the same dates were selected?

The neighbors need not be independent; consecutive dates share lookback windows. One query explains a forecast, not an estimate of forecasting skill.

Theory
------
To find a past day that looks like today, first decide how to measure “looks like.” Compare each
input in units of its own earlier standard deviation, so a normally wide-ranging input does not
dominate just because its numbers are larger. A mismatch of one unit on each of two inputs gives a
distance of \(\sqrt2\), closer than a mismatch of two units on one input.

Select the five nearest past days before looking at what the market did next. Their average next
return describes those five outcomes; they can disagree sharply. Including two measurements of
nearly the same thing can give that characteristic two votes in choosing the neighbors.

The stock-only comparison removes only TLT's five-session return. It uses the same
query and training dates, the same five-neighbor rule, and training-only scales.
The two lists are shown by rank, not paired by observation date. Compare date overlap
and forecasts, not distances across different feature sets. If computed distances tie,
the earlier neighbor date comes first. The outcome-date columns show that each selected
neighbor's next close was already observed strictly before the query close.

The optional synthetic case isolates duplication rather than adding a bond
signal. The first two features have equal training scales. The four closest
dates are unchanged, but the fifth is chosen between A (one unit away on
feature \(x\)) and B (1.2 units away on feature \(z\)). For comparison,
the distances below omit the common training standard deviation; the script
displays the standardized distances. Copying \(x\) adds no information but changes the square
of Euclidean distance from \(d^2=\Delta x^2+\Delta z^2\) to
\[
d_{\mathrm{copy}}^2=2\Delta x^2+\Delta z^2.
\]
A's distance becomes \(\sqrt{2}\), while B remains at 1.2. The five-neighbor
mean flips from +0.5% to −0.5% solely because the fifth date changes. All
candidate outcomes precede the query and are used only after ranking.
Run `uv run --offline --no-sync python examples/131_market_neighbors.py --duplicate-case`
to inspect both sets of neighbors. In research, test whether feature families
receive the intended weight before judging an apparent change in forecasts.

"""

import sys

import lab
import ml_input as ml
import numpy as np
import pandas as pd
import quant_input as q
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

CAPABILITY = (
    "yf.download + nearest neighbors",
    "Historical analogues and their next-day returns",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def nearest(train, test, features):
    scaler = StandardScaler().fit(train[features])
    reference = scaler.transform(train[features])
    query = scaler.transform(test[features].iloc[:1])
    # Rank the full training list so a tie at the fifth place has a fixed rule.
    distances, positions = (
        NearestNeighbors(n_neighbors=len(train)).fit(reference).kneighbors(query)
    )
    distance, position = distances[0], positions[0]
    order = np.lexsort((train.index.to_numpy()[position], distance))[:5]
    return train.iloc[position[order]], distance[order]


def explore(frame):
    train, test = ml.split(ml.dataset(frame))
    neighbors, distances = nearest(train, test, ml.FEATURES)
    stocks, _ = nearest(train, test, [f for f in ml.FEATURES if f != "TLT 5d %"])
    return (
        neighbors[[ml.TARGET, "Outcome date"]]
        .rename(columns={"Outcome date": "Neighbor outcome date"})
        .rename_axis("Neighbor date")
        .reset_index()
        .assign(
            **{
                "Distance": distances,
                "Query date": test.index[0],
                "Forecast %": neighbors[ml.TARGET].mean(),
                "Query realized %": test[ml.TARGET].iloc[0],
                "Stock-only neighbor date": stocks.index.to_numpy(),
                "Stock-only outcome date": stocks["Outcome date"].to_numpy(),
                "Stock-only next SPY %": stocks[ml.TARGET].to_numpy(),
                "Stock-only forecast %": stocks[ml.TARGET].mean(),
                "Shared neighbor dates": len(
                    neighbors.index.intersection(stocks.index)
                ),
            }
        )
    )


def duplicate_case():
    """Hold dates and labels fixed while counting one synthetic feature twice."""
    train = pd.DataFrame(
        {
            "x": [-0.3, -0.1, 0.1, 0.3, 1, 0, 1.2, 3],
            "z": [-0.3, -0.1, 0.1, 0.3, 0, 1.2, 3, 1],
            ml.TARGET: [-0.4, 0.4, -0.2, 0.2, 2.5, -2.5, 8.0, -8.0],
            "Outcome date": pd.bdate_range("2025-01-07", periods=8).strftime(
                "%Y-%m-%d"
            ),
        },
        index=pd.bdate_range("2025-01-06", periods=8).strftime("%Y-%m-%d"),
    )
    query = pd.DataFrame({"x": [0.0], "z": [0.0]}, index=["2025-01-17"])
    train["x copy"] = train["x"]
    query["x copy"] = query["x"]
    cases = []
    for label, fields in [
        ("Two features", ["x", "z"]),
        ("Copy x", ["x", "z", "x copy"]),
    ]:
        selected, distances = nearest(train, query, fields)
        cases.append(
            selected[[ml.TARGET, "Outcome date"]]
            .rename_axis("Neighbor date")
            .reset_index()
            .assign(
                Case=label,
                Distance=distances,
                **{"Forecast %": selected[ml.TARGET].mean()},
            )
        )
    return pd.concat(cases, ignore_index=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--duplicate-case"]:
        print(
            "Original synthetic data: same dates, labels and query; one duplicated feature."
        )
        print(duplicate_case().to_string(index=False, float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
