"""Decompose mean return into wins and losses

Can an asset have many winning days but a small average return?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Weight positive and negative daily moves by their frequencies, counting flat days in the denominator.

Compare each nonflat win rate with its break-even threshold. Explain why a high hit rate can still lose money.

These are contributions per observed day, not average gains conditional on a win.

Theory
------
Think of expectancy as win frequency times average win plus loss frequency times average
loss, with flat days contributing zero. Three gains of 10 bp and one loss of 50 bp produce
contributions of +7.5 and −12.5 bp per observation: the mean is −5 bp despite a 75% win rate.
Each contribution divides by all four days. Averaging just the winners answers a different
question and cannot be added directly to the conditional average loss.

Let W be the average gain on winning days and L the positive magnitude of the average
loss on losing days. If p is the win fraction among nonflat days, their average
return is pW − (1 − p)L. Break-even occurs at p = L / (W + L). Flat days dilute
the all-day mean but do not enter this comparison. With no wins or no losses, both
conditional payoffs cannot be estimated, so the threshold is blank. This is a
description of sample payoffs, not a forecast or a break-even estimate after costs.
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
    wins, losses = r.gt(0), r.lt(0)
    gain_size = r.where(wins).mean()
    loss_size = -r.where(losses).mean()
    nonflat = (wins | losses).sum()
    hit = wins.sum() / nonflat.where(nonflat > 0)
    hurdle = loss_size / (gain_size + loss_size)
    return q.by_asset(
        {
            "Win days %": 100 * wins.mean(),
            "Win contribution bp": 1e4 * w,
            "Loss contribution bp": 1e4 * loss,
            "Mean bp": 1e4 * r.mean(),
            "Flat days %": 100 * r.eq(0).mean(),
            "Nonflat win %": 100 * hit,
            "Break-even nonflat win %": 100 * hurdle,
            "Hit vs break-even pp": 100 * (hit - hurdle),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
