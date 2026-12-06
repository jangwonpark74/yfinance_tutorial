r"""Audit expanding-window forecast errors by fold

Is the historical mean consistently better than forecasting zero across sequential test blocks?

Read the saved adjusted closes for SPY in date order.
Update the mean using past observations only. Score consecutive 63-session folds, retaining any shorter final fold.

Run --weighting-case. Can one bad day flip which forecast looks better if it gets the same weight as a 63-day block?

Adjacent folds sample adjacent market regimes and are not independent experiments.

Theory
------
Imagine forecasting each morning, then adding the result to your notebook only after the session
ends. Today's result can help tomorrow's forecast but cannot help today's. That's how the expanding
average works even within a group of test days (a fold). Compare it with a forecast of zero by
measuring the absolute size of both misses on each of the same dates.

The tail of the tape can contain a shorter fold. Keep it and add absolute errors across all scored
sessions before dividing by their total count. An equal-weight average of fold MAEs answers a
different question and can overemphasize the tail.

**Worked case: one day is not one full fold.** After a synthetic warm-up, the
first 63 scored days return +0.6% each. Both forecasts then face one final
day with a −10% return. Averaging the two fold MAEs equally says forecast
zero wins: 530.00 versus 559.60 basis points. Giving each of the 64 scored days
equal weight instead says the expanding mean wins: 49.01 versus 74.69.
The one-day fold is half the first comparison but only one sixty-fourth
of the second. Set the unit of evaluation before comparing forecasts.

If fold \(j\) has \(n_j\) scored predictions and \(m_j\) is its mean absolute
error, the per-prediction error is
\[
\mathrm{MAE}_{\mathrm{pooled}}=\frac{\sum_j n_j m_j}{\sum_j n_j}.
\]
"""

import sys

import lab
import numpy as np
import pandas as pd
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
        raise ValueError(
            "need 126 warm-up returns and at least one later scored return"
        )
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


def weighting_case():
    """Apply the same forecast rules; change only the unit used to average errors."""
    returns = np.array([0.01] * 126 + [0.006] * 63 + [-0.10])
    prices = np.r_[100.0, 100 * np.cumprod(1 + returns)]
    dates = pd.bdate_range("2025-01-06", periods=len(prices)).strftime("%Y-%m-%d")
    folds = explore(pd.DataFrame({"Date": dates, "SPY": prices}))
    last = folds.iloc[-1]
    return pd.DataFrame(
        [
            (
                "Each of 64 days",
                last["Pooled expanding MAE bp"],
                last["Pooled zero MAE bp"],
            ),
            (
                "Each of 2 folds",
                folds["Expanding MAE bp"].mean(),
                folds["Zero MAE bp"].mean(),
            ),
        ],
        columns=["Equal weight given to", "Expanding MAE bp", "Zero MAE bp"],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--weighting-case"]:
        print("Original synthetic returns: one full 63-day fold and one final day.")
        print(weighting_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
