"""Size from losses among similar Microsoft sessions

Is the average of several bad analogues a better guide to exposure than a typical day?

Find 60 neighboring training closes in standardized feature space. Average the worst six following session returns for each query and cap exposure using this local loss estimate.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Compare six worst neighbors with the single worst. Which gives more stable sizing, and which hides an extreme loss?

Only six observations define each tail average; repeated or overlapping neighbors reduce the effective sample. A simulated fill is not a broker transaction.

Theory
------
First choose 60 comparable earlier feature vectors without consulting their future payoffs.
Then average the six worst realized session returns among those neighbors. This estimates the
severity of the local lower tail, not the return of the sixth-worst neighbor alone. Making
the single worst outcome worse can shrink the allocation even when the boundary of the worst
six stays fixed. If feature distances tie at the neighbor cutoff, take the earlier observed
dates before inspecting their outcomes. Choosing a tied neighbor because it later lost more
would change both the estimated tail and the exposure using the outcome. Six historical
losses offer little information about shocks unlike any of the neighbors.

Require a usable return for each of the 60 selected dates before ranking
their returns. A missing return can sort to the end even if the missing
outcome was the worst loss. Neither dropping that date nor replacing it
with the next closest one preserves the original neighborhood. Withhold
the sizing calculation rather than producing a loss estimate from an
incomplete set.
"""

import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import NearestNeighbors
import lab
import trade_replay as tr

CAPABILITY = ("yf.download + Local expected shortfall", "MSFT dated trade ledger", 3)
TERMS = {
    "Local expected shortfall": "The average return in the worst part of a neighborhood of comparable historical observations.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Local tail mean bp"


def fetch():
    return tr.bars("MSFT")


def decide(train, features):
    if len(train) < 60 or not train.index.is_unique or train.index.hasnans:
        raise ValueError("need at least 60 distinct training dates")
    scaler = StandardScaler().fit(train[tr.X])
    search = NearestNeighbors(n_neighbors=len(train)).fit(scaler.transform(train[tr.X]))
    distances, candidates = search.kneighbors(scaler.transform(features))
    # Include the entire cutoff tie before sorting by date and truncating.
    rank = np.lexsort((train.index.to_numpy()[candidates], distances), axis=1)[:, :60]
    indices = np.take_along_axis(candidates, rank, axis=1)
    outcomes = train[tr.Y].to_numpy(dtype=float, na_value=np.nan)[indices]
    if not np.isfinite(outcomes).all():
        raise ValueError("need finite outcomes for all 60 selected neighbors")
    tail = np.sort(outcomes, axis=1)[:, :6].mean(axis=1)
    return tail, np.minimum(1, 100 / (np.maximum(-tail, 1) + tr.HURDLE))


def explore(frame):
    return tr.replay(frame, decide, SCORE)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
