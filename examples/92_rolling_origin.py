"""Audit expanding-window forecast errors by fold

Is the historical mean consistently better than forecasting zero across sequential test blocks?

Read the saved adjusted closes for SPY in date order.
Update the mean using past observations only. Score consecutive 63-session folds, retaining any shorter final fold.

Truncate the final fold to one scored return. Compare the pooled MAE with an unweighted average of fold MAEs.

Adjacent folds sample adjacent market regimes and are not independent experiments.

Theory
------
Stand at the start of a scoring block. Its first prediction uses returns strictly before its
first outcome. Once that outcome is known, it can join the expanding mean for the next
prediction in the very same block. This mimics a researcher learning sequentially, not one
who knew the block in advance. Comparing absolute errors with zero on identical dates tests
whether estimating a changing historical average was worth the sampling noise.
The tail of the tape can contain a shorter fold. Keep it and add absolute errors
across all scored sessions before dividing by their total count. An equal-weight
average of fold MAEs answers a different question and can overemphasize the tail.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + rolling origin",
    "Audit expanding-window forecast errors by fold",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    r = q.returns(frame)["SPY"]
    pred = r.expanding(min_periods=126).mean().shift()
    dates = r.index[pred.notna()]
    if dates.empty:
        raise ValueError("need 126 warm-up returns and at least one later scored return")
    rows = []
    pooled_n = 0
    pooled_model = pooled_zero = 0.0
    for start in range(0, len(dates), 63):
        ix = dates[start : start + 63]
        y = r.loc[ix]
        f = pred.loc[ix]
        n = len(ix)
        model_error = 1e4 * (y - f).abs().sum()
        zero_error = 1e4 * y.abs().sum()
        pooled_n += n
        pooled_model += model_error
        pooled_zero += zero_error
        rows.append(
            {
                "Fold start": ix[0],
                "Through": ix[-1],
                "N": n,
                "Fold status": "Full" if n == 63 else "Partial",
                "Expanding MAE bp": model_error / n,
                "Zero MAE bp": zero_error / n,
                "Pooled N": pooled_n,
                "Pooled expanding MAE bp": pooled_model / pooled_n,
                "Pooled zero MAE bp": pooled_zero / pooled_n,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
