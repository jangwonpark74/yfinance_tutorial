"""Decompose mean return into wins and losses

Can an asset have many winning days but a small average return?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Weight positive and negative daily moves by their frequencies, counting flat days in the denominator.

Compare the highest hit rate with the highest mean return. Explain any disagreement.

These are contributions per observed day, not average gains conditional on a win.
"""

import lab
import quant_input as q

CAPABILITY = (
    "yf.download + payoff expectancy",
    "Decompose mean return into wins and losses",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    w = r.clip(lower=0).mean()
    loss = r.clip(upper=0).mean()
    return q.by_asset(
        {
            "Win days %": 100 * r.gt(0).mean(),
            "Win contribution bp": 1e4 * w,
            "Loss contribution bp": 1e4 * loss,
            "Mean bp": 1e4 * r.mean(),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
