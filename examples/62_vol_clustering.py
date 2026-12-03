"""Look for volatility clustering

Can return directions be hard to predict while large moves still cluster?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare lag-one correlations of signed and absolute daily returns.

Run --shock-case to compare absolute and squared return autocorrelation before and after one extreme observation.

These descriptive coefficients do not establish a profitable trading rule.

Theory
------
Think of a turbulent week when prices lurch up one day and down the next. Yesterday's move might
tell you nothing about today's direction but still warn you to expect a wider swing. Compare today's
absolute return with yesterday's absolute return to study size, then compare the signed returns to
study direction. A pattern in sizes can help estimate risk without telling you which way to trade.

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
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download + vol clustering", "Look for volatility clustering", 3)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def lag_one(series):
    current, prior = series.iloc[1:], series.shift(1).iloc[1:]
    if len(current) < 3 or current.nunique() < 2 or prior.nunique() < 2:
        return float("nan")
    return current.corr(prior)


def explore(frame):
    r = q.returns(frame)
    return q.by_asset(
        {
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
