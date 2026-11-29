"""Discover market states without future-return labels

Can stock volatility and bond momentum separate SPY sessions into two recognizable groups without using tomorrow’s outcome?

Fit two k-means centers on earlier standardized stock-volatility and bond-momentum features. Name the centers by training volatility, or by bond momentum if their stock-volatility centers tie.
Freeze the scaler, centers and each center’s largest training-member distance.
Assign later sessions to their nearest center and flag those beyond that reference distance.

Try adding a test feature vector much farther from both centers. Does it still receive a
state, and which fields show that the assignment is far from its training members?

A cluster is a geometric grouping, not an observed economic regime. A state named higher-vol need not have a larger next move in the holdout.

Theory
------
K-means minimizes squared distance to a center in the two standardized input coordinates.
Cluster numbers have no inherent ordering: swapping the numbers would leave every distance
and assignment unchanged. Naming the centers by training volatility gives the output a stable
meaning only when the centers differ on that feature. If both have the same
stock-volatility center within a small numerical tolerance, use lower and higher bond momentum instead. A constant
stock-volatility feature cannot create one lower-vol and one higher-vol state.
Use only the frozen training coordinates to choose the names.
A test day is assigned to its nearer frozen center even if both centers are far
away. Compare its distance with the largest training-member distance from that same center,
using Euclidean distance in the same standardized coordinates. A strict exceedance flags
a weak geometric match, not a new state. In a one-dimensional analogy with centers at
−1 and +1 and a training radius of 0.4 around +1, a point at +6 is assigned to +1 but
is 5 units away. The flag is descriptive: a maximum is sensitive to outliers and sample
size and is not a confidence bound. The next-day move summary still covers all assigned
test dates. Those outcomes play no role in assignment or in the distance flag.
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
    earlier = scaler.transform(train[columns])
    later_features = scaler.transform(test[columns])
    model = KMeans(n_clusters=2, n_init=10, random_state=7).fit(earlier)
    centers = scaler.inverse_transform(model.cluster_centers_)
    assigned = model.predict(later_features)
    train_distance = np.linalg.norm(earlier - model.cluster_centers_[model.labels_], axis=1)
    test_distance = np.linalg.norm(later_features - model.cluster_centers_[assigned], axis=1)
    if np.isclose(centers[0, 0], centers[1, 0], rtol=1e-12, atol=1e-12):
        names = ["Lower bond-momentum center", "Higher bond-momentum center"]
        order = np.argsort(centers[:, 1])
    else:
        names = ["Lower-vol center", "Higher-vol center"]
        order = np.argsort(centers[:, 0])
    rows = []
    for name, k in zip(names, order):
        members = assigned == k
        later = test.loc[members]
        radius = train_distance[model.labels_ == k].max()
        rows.append(
            {
                "State": name,
                "Center daily vol %": centers[k, 0],
                "Center TLT 5d %": centers[k, 1],
                "Train N": (model.labels_ == k).sum(),
                "Test N": len(later),
                "Max training distance": radius,
                "Beyond training distance N": int((test_distance[members] > radius).sum()),
                "Next absolute move %": later[ml.TARGET].abs().mean(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
