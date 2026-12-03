r"""Decompose mean return into wins and losses

Can an asset have many winning days but a small average return?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Weight positive and negative daily moves by their frequencies, counting flat days in the denominator.

Compare gross win rates with their thresholds. Then run --fee-case and explain why a flat gross fill is not the same as an idle observation.

These are contributions per observed day, not average gains conditional on a win.

Theory
------
How can a rule win on three days out of four and still lose on average? Imagine three gains of 10
basis points and one loss of 50 (one basis point is 0.01%). Across all four days, wins contributed
+7.5 basis points per day and losses contributed −12.5. The average was −5. To estimate a payoff per
opportunity, weight the average win and average loss by how often each occurred. Flat days
contribute nothing to the total but still belong in the count.

Let W be the average gain on winning days and L the positive magnitude of the average
loss on losing days. If p is the win fraction among nonflat days, their average
return is \(pW-(1-p)L\). Break-even occurs at \(p=\frac{L}{W+L}\). Flat days dilute
the all-day mean but do not enter this comparison. With no wins or no losses, both
conditional payoffs cannot be estimated, so the threshold is blank. This is a
description of sample payoffs, not a forecast or a break-even estimate after costs.

The optional fee case has ten opportunities, four completed trades and six idle
observations. Gross trade outcomes are +12, +12, −10 and 0 basis points on equal notional.
A 4 bp round-trip fee applies to every completed trade, including the flat one, but
not to idle capital. The aggregate changes from +14 to −2 bp, or from +1.4 to −0.2 bp
per opportunity. The gross nonflat hit rate is two out of three; after costs it is two
out of four. A 3.5 bp fee per completed trade would exactly exhaust gross expectancy in
this sample. These are fixed-notional arithmetic contributions, not compounded account returns.
"""

import sys

import lab
import pandas as pd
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


def fee_case(round_trip_bp=4):
    """Keep idle opportunities and executed flat trades distinct on fixed notional."""
    gross = pd.Series([12, 12, -10, 0, 0, 0, 0, 0, 0, 0])
    executed = pd.Series([True] * 4 + [False] * 6)
    fees = executed.astype(int) * round_trip_bp
    ledger = pd.DataFrame(
        {
            "Executed": executed,
            "Gross bp": gross,
            "Fee bp": fees,
            "Net bp": gross - fees,
        }
    )
    rows = []
    for basis in ("Gross", "Net"):
        moves = ledger[f"{basis} bp"]
        wins = int(moves.gt(0).sum())
        losses = int(moves.lt(0).sum())
        rows.append((basis, wins, losses, moves.sum(), moves.mean()))
    summary = pd.DataFrame(
        rows,
        columns=[
            "Basis",
            "Nonflat wins",
            "Nonflat losses",
            "Total bp",
            "Mean per opportunity bp",
        ],
    )
    return ledger, summary, gross.sum() / executed.sum()


if __name__ == "__main__":
    if sys.argv[1:] == ["--fee-case"]:
        _, summary, threshold = fee_case()
        print(summary.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
        print(f"Break-even fee per completed trade: {threshold:.2f} bp")
    else:
        lab.run(__file__, fetch, explore)
