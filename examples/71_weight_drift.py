"""Follow buy-and-hold weight drift

Why does an initially equal allocation stop being equal without a trade?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Rebase every holding to its starting value and normalize current sleeve values by their total.

Give TLT twice the initial dollars. Where in the calculation should that multiplier enter?

Treats adjusted prices as reinvested wealth proxies. No taxes, flows or execution costs.

Theory
------
Start each holding with the same dollar value, not the same number of shares. A holding’s
later weight is its own growth factor divided by the sum of all the growth factors. In a
two-fund illustration, if one doubles and the other is unchanged, their weights become two
thirds and one third with no trade at all. The percentage-point drift describes the change in
future exposure; it is not a fee or the contribution to past return.
"""

import lab
import quant_input as q

CAPABILITY = ("yf.download + weight drift", "Follow buy-and-hold weight drift", 3)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    growth = p / p.iloc[0]
    weights = growth.div(growth.sum(axis=1), axis=0)
    return q.by_asset(
        {
            "Start %": 100 * weights.iloc[0],
            "End %": 100 * weights.iloc[-1],
            "Drift pp": 100 * (weights.iloc[-1] - weights.iloc[0]),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
