"""Discover market states without future-return labels

Can stock volatility and bond momentum separate SPY sessions into two recognizable groups without using tomorrow’s outcome?

Fit two k-means centers on earlier standardized stock-volatility and bond-momentum features. Name the centers by their training volatility.
Freeze the scaler and the centers. Assign later sessions to their nearest center and only then examine the absolute move on the following day.

Compare training and test counts. Would you trust a state that looked distinctive during training but almost never occurred afterward?

A cluster is a geometric grouping, not an observed economic regime. A state named higher-vol need not have a larger next move in the holdout.

Theory
------
K-means minimizes squared distance to a center in the two standardized input coordinates.
Cluster numbers have no inherent ordering: swapping the numbers would leave every distance
and assignment unchanged. Naming the centers by training volatility gives the output a stable
meaning. A test day is assigned to its nearer frozen center even if both centers are far
away. Subsequent moves describe those assignments; they did not define the states and cannot
establish that a new regime was discovered.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

import lab
import ml_input as ml
import quant_input as q

CAPABILITY = (
    "yf.download + KMeans",
    "Frozen market states and subsequent move sizes",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    train, test = ml.split(ml.dataset(frame))
    columns = ["SPY 20d vol %", "TLT 5d %"]
    if len(train[columns].drop_duplicates()) < 2:
        raise ValueError("need two distinct training feature vectors")
    scaler = StandardScaler().fit(train[columns])
    model = KMeans(n_clusters=2, n_init=10, random_state=7).fit(
        scaler.transform(train[columns])
    )
    centers = scaler.inverse_transform(model.cluster_centers_)
    assigned = model.predict(scaler.transform(test[columns]))
    rows = []
    for name, k in zip(
        ["Lower-vol center", "Higher-vol center"], np.argsort(centers[:, 0])
    ):
        later = test.loc[assigned == k]
        rows.append(
            {
                "State": name,
                "Center daily vol %": centers[k, 0],
                "Center TLT 5d %": centers[k, 1],
                "Train N": (model.labels_ == k).sum(),
                "Test N": len(later),
                "Next absolute move %": later[ml.TARGET].abs().mean(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
