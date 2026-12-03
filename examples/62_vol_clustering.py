r"""Does a faster risk forecast beat a simple baseline?

Does giving recent moves more weight improve tomorrow's variance forecast, or does it merely explain yesterday's turbulence?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
After 20 observed returns, issue two forecasts before every subsequent return: an EWMA with decay 0.94 and the expanding mean of squared returns. Score both on exactly the same dates. Keep signed and magnitude correlations as descriptive context, not a selection criterion.

Compare the paired score difference with zero and with its five-session block interval. Does the asset with the strongest magnitude correlation necessarily favor EWMA? Run --shock-case to challenge the correlation diagnostic separately.

Squared daily return is a noisy observation of the conditional second moment, not observed latent volatility. The score compares two risk forecasts on this history; it says nothing about trade direction, profits or a universally best decay.

Theory
------
Following a large move, a risk manager might raise tomorrow's estimate. But would that have
been more accurate than treating all prior days equally? Lab 59 describes clustering; Lab 61
shows how EWMA reacts. Here both rules have to make a forecast *before* seeing the answer.
Square each daily return in percentage-point units. The expanding estimate averages all prior
squares. EWMA seeds with the first square, then gives each new square 6% weight and the old
estimate 94%. Both start scoring at the 21st return. Neither is fitted to the evaluation scores.

For forecast \(h>0\) and subsequent squared return \(y\), use the QLIKE loss
\(L(h,y)=\log(h)+y/h\) (Patton, Journal of Econometrics, 2011, eq. 6).
Suppose nineteen successive returns have magnitude 1% and the twentieth is 3%.
Tomorrow's estimates are 1.48 and 1.40 in squared percentage points. If tomorrow is flat,
the smaller forecast scores better; if the next move is large, the larger one can win.
The realized square is a proxy for variance under the negligible-daily-mean assumption.
A zero realized move is scoreable. A zero forecast is not: report the usable count but
withhold both means if any planned date lacks a valid pair. Do not quietly drop a surprise.

Subtract the expanding score from the EWMA score for each outcome. Negative favors EWMA;
zero means no average improvement. The 95% percentile interval resamples these daily
differences in circular five-session blocks, rather than resampling each model separately.
It needs at least ten scored dates and assumes the observed blocks are representative;
it does not refit the rules, test market direction or correct for searching among ETFs.

Compare the same lag-one pairs under each transformation. The optional synthetic
case replaces one −3% return with −30%, without adding a day or changing the
11 pairs. The absolute-return correlation drops from about 0.369 to 0.086;
the squared-return correlation falls from about 0.366 to −0.066. The isolated
shock dominates the squared scale here. The sign reversal is not a general
rule or proof that volatility suddenly stops clustering. Withhold correlation
when either side of the paired sample is flat or fewer than three pairs exist:
two nonconstant pairs can only produce a perfect positive or negative coefficient.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download + variance forecasts", "Paired QLIKE risk forecast audit", 3)
TERMS = {
    "QLIKE": "A loss for a positive variance forecast. Lower is better on the same outcomes and in the same units; it is not a return."
}


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def lag_one(series):
    current, prior = series.iloc[1:], series.shift(1).iloc[1:]
    if len(current) < 3 or current.nunique() < 2 or prior.nunique() < 2:
        return float("nan")
    return current.corr(prior)


def explore(frame):
    r = q.returns(frame)
    square = (100 * r).pow(2)
    prior = square.shift()
    ewma = prior.ewm(alpha=0.06, adjust=False, min_periods=20).mean().iloc[20:]
    baseline = prior.expanding(min_periods=20).mean().iloc[20:]
    outcome = square.iloc[20:]

    def loss(h):
        h = h.where(h.gt(0))
        return (np.log(h) + outcome / h).replace([np.inf, -np.inf], np.nan)

    fast, slow = loss(ewma), loss(baseline)
    paired = fast - slow
    limits = {
        name: (
            q.paired_interval(values, block=5)
            if len(values) >= 10 and values.notna().all()
            else (np.nan, np.nan)
        )
        for name, values in paired.items()
    }
    complete = paired.count().eq(len(outcome))
    return q.by_asset(
        {
            "Evaluation dates": pd.Series(len(outcome), index=r.columns),
            "Scored dates": paired.count(),
            "First outcome": pd.Series(
                next(iter(outcome.index), None), index=r.columns
            ),
            "Last outcome": pd.Series(
                outcome.index[-1] if len(outcome) else None, index=r.columns
            ),
            "EWMA QLIKE": fast.mean().where(complete),
            "Expanding QLIKE": slow.mean().where(complete),
            "Paired difference": paired.mean(skipna=False),
            "Block 95% low": pd.Series({k: v[0] for k, v in limits.items()}),
            "Block 95% high": pd.Series({k: v[1] for k, v in limits.items()}),
            "Signed lag 1": r.apply(lag_one),
            "Magnitude lag 1": r.abs().apply(lag_one),
        }
    )


def shock_case():
    returns = pd.Series([1, -2, 1, -1, 4, -3, 5, -4, 1, -2, 1, -1], dtype=float)
    shocked = returns.copy()
    shocked.iloc[5] = -30
    return pd.DataFrame(
        [
            (
                name,
                len(tape) - 1,
                tape.iloc[5],
                lag_one(tape),
                lag_one(tape.abs()),
                lag_one(tape.pow(2)),
            )
            for name, tape in (("Baseline", returns), ("One replacement", shocked))
        ],
        columns=[
            "Case",
            "Pairs",
            "Changed return %",
            "Signed lag 1",
            "Magnitude lag 1",
            "Squared lag 1",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--shock-case"]:
        print("Original synthetic teaching data | same pair dates, one return changed")
        print(shock_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
