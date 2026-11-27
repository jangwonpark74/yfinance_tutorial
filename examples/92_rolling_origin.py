"""Audit expanding-window forecast errors by fold

Is the historical mean consistently better than forecasting zero across sequential test blocks?

Read the saved adjusted closes for SPY in date order.
Update the mean using past observations only and report errors separately on consecutive 63-session folds.

Freeze the training mean at each fold start instead. Which forecasts change?

Adjacent folds sample adjacent market regimes and are not independent experiments.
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
    rows = []
    for start in range(0, len(dates) - 62, 63):
        ix = dates[start : start + 63]
        y = r.loc[ix]
        f = pred.loc[ix]
        rows.append(
            {
                "Fold start": ix[0],
                "Through": ix[-1],
                "N": len(ix),
                "Expanding MAE bp": 1e4 * (y - f).abs().mean(),
                "Zero MAE bp": 1e4 * y.abs().mean(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
