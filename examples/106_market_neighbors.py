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
“Nearest” depends on the choice of ruler. Standardizing by earlier means and standard
deviations makes a one-standard-deviation change on any input count equally in distance. Two
such differences give distance \(\sqrt2\), smaller than a two-standard-deviation mismatch on a single
input. Select the neighbors without seeing their following returns, then average those
outcomes. Correlated features can still count similar information twice, and five close
analogues can disagree sharply about what happened next.

The stock-only comparison removes only TLT's five-session return. It uses the same
query and training dates, the same five-neighbor rule, and training-only scales.
The two lists are shown by rank, not paired by observation date. Compare date overlap
and forecasts, not distances across different feature sets. If computed distances tie,
the earlier neighbor date comes first. The outcome-date columns show that each selected
neighbor's next close was already observed strictly before the query close.
"""

import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

import lab
import ml_input as ml
import quant_input as q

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
    distances, positions = NearestNeighbors(n_neighbors=len(train)).fit(reference).kneighbors(query)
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
                "Shared neighbor dates": len(neighbors.index.intersection(stocks.index)),
            }
        )
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
