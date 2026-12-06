r"""Strip out market exposure before scoring momentum

How much of a recent QQQ move is left after applying an earlier market model?

Read the saved adjusted closes for SPY, QQQ in date order.
Fit an intercept and beta on 126 older returns; sum unexpected returns on the following 21 observations.

Compare the frozen model with a deliberately invalid fit on the score window. Why does the latter finish at zero? Run --beta-shift-case to see whether a large residual requires a change in intercept.

A one-factor residual can still contain omitted-factor, sector and estimation risk.

Theory
------
How much of QQQ's move would its old relationship with SPY have led you to expect? Suppose that
earlier fit predicted a base 0.1% per day plus 1.5 times SPY's return. On a day SPY gains 1%, it
predicts 1.6% for QQQ. If QQQ actually gains 2%, the unexplained part, or residual, is +0.4
percentage points.

Add those later residuals to measure a run of moves the old relationship didn't explain. The sum
isn't the compounded return on a hedge. A run of positive surprises could mean QQQ's sensitivity
changed, not that you've found a repeatable source of profit.

The last calibration return must precede the first scored return. An overlapping window gives the
fitted model access to returns it is supposed to score later, even if both windows have the right
number of observations.

The same-window column is a counterexample, not an alternative signal. An ordinary
least-squares fit with an intercept forces its own residuals to sum to zero, so
fitting on the scoring rows erases the final residual sum even if the frozen model
detects a large change. Do not use intermediate values from that column either:
their fitted coefficients already saw the end of the score window. The audit
withholds that diagnostic if the market return is constant during scoring.
A constant nonzero market return cannot identify a slope either, even if a
floating-point variance computation returns a tiny positive number.

In the optional synthetic replay, the true daily intercept stays at 5 bp. The
market sensitivity changes from 1.2 in calibration to 1.8 in the 21 scored
returns. With a 1% mean market return during scoring, the frozen model's residual
sum is \(21\times(1.8-1.2)\times1\%=12.6\%\), reported as 12.6 percentage
points of daily residuals added together. This is not compounded performance.
Here the entire residual comes from a change in exposure, not from a change in
the intercept. The data-generating parameters are known only in this synthetic
case; a positive residual in real data does not identify why the model missed.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + residual momentum",
    "Strip out market exposure before scoring momentum",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ")


def market_var(window):
    return window.SPY.var() if window.SPY.nunique() > 1 else 0.0


def fit_market(window):
    variance = market_var(window)
    if not np.isfinite(variance) or variance <= 0:
        raise ValueError("need finite, varying benchmark returns to fit a slope")
    beta = window.QQQ.cov(window.SPY) / variance
    return window.QQQ.mean() - beta * window.SPY.mean(), beta


def score_window(train, score):
    if len(train) != 126 or not market_var(train) > 0:
        raise ValueError("need 126 varied calibration returns")
    if len(score) != 21:
        raise ValueError("need exactly 21 scoring returns")
    for window in (train, score):
        dates = window.index
        if dates.hasnans or not dates.is_unique or not dates.is_monotonic_increasing:
            raise ValueError(
                "need unique dates in chronological order within each window"
            )
    if train.index[-1] >= score.index[0]:
        raise ValueError("calibration must end before the first scoring return")
    alpha, beta = fit_market(train)
    fitted = alpha + beta * score.SPY
    same_window = float("nan")
    if market_var(score) > 0:
        invalid_alpha, invalid_beta = fit_market(score)
        same_window = (
            100 * (score.QQQ - (invalid_alpha + invalid_beta * score.SPY)).cumsum()
        )
    return pd.DataFrame(
        {
            "Raw sum pp": 100 * score.QQQ.cumsum(),
            "Residual sum pp": 100 * (score.QQQ - fitted).cumsum(),
            "Invalid same-window sum pp": same_window,
            "Calibration end": train.index[-1],
            "Frozen intercept bp": 1e4 * alpha,
            "Frozen beta": beta,
        }
    ).reset_index()


def explore(frame):
    r = q.returns(frame)
    return score_window(r.iloc[-147:-21], r.iloc[-21:])


def beta_shift_case():
    """Keep the intercept fixed while deliberately changing true exposure."""
    dates = pd.bdate_range("2025-01-02", periods=147).strftime("%Y-%m-%d")
    intercept, old_beta, new_beta = 0.0005, 1.2, 1.8
    earlier = np.tile([-0.01, 0.01], 63)
    later = np.tile([0.0, 0.01, 0.02], 7)
    train = pd.DataFrame(
        {"SPY": earlier, "QQQ": intercept + old_beta * earlier}, index=dates[:126]
    )
    score = pd.DataFrame(
        {"SPY": later, "QQQ": intercept + new_beta * later}, index=dates[126:]
    )
    last = score_window(train, score).iloc[-1]
    return pd.DataFrame(
        [
            {
                "Frozen beta": last["Frozen beta"],
                "True score beta": new_beta,
                "Frozen intercept bp": last["Frozen intercept bp"],
                "True score intercept bp": 1e4 * intercept,
                "Frozen residual sum pp": last["Residual sum pp"],
                "Invalid same-window sum pp": last["Invalid same-window sum pp"],
            }
        ]
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--beta-shift-case"]:
        print("Original synthetic teaching data | true intercept unchanged")
        print(beta_shift_case().round(3).to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
