"""Find historical neighbors of a market close

If today resembles an earlier stock-and-bond session, what happened after those analogues, and how different were their outcomes?

Turn SPY and TLT adjusted closes into four trailing features. Reserve the last quarter of eligible dates for evaluation.
Use the first evaluation close as the query. Standardize with earlier observations, find its five nearest training neighbors, then average their next-session SPY returns.

Remove the bond feature and compare the five dates, not just the average. What economic information did your notion of similarity lose?

The neighbors need not be independent; consecutive dates share lookback windows. One query explains a forecast, not an estimate of forecasting skill.
"""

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


def explore(frame):
    train, test = ml.split(ml.dataset(frame))
    scaler = StandardScaler().fit(train[ml.FEATURES])
    reference = scaler.transform(train[ml.FEATURES])
    query = scaler.transform(test[ml.FEATURES].iloc[:1])
    distances, positions = (
        NearestNeighbors(n_neighbors=5).fit(reference).kneighbors(query)
    )
    neighbors = train.iloc[positions[0]]
    return (
        neighbors[[ml.TARGET]]
        .rename_axis("Neighbor date")
        .reset_index()
        .assign(
            **{
                "Distance": distances[0],
                "Query date": test.index[0],
                "Forecast %": neighbors[ml.TARGET].mean(),
                "Query realized %": test[ml.TARGET].iloc[0],
            }
        )
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
