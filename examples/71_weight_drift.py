"""Follow buy-and-hold weight drift

Why does an initially equal allocation stop being equal without a trade?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Rebase every holding to its starting value and normalize current sleeve values by their total.

Compare equal starting dollars with twice as many starting dollars in TLT, holding total initial capital fixed.

Treats adjusted prices as reinvested wealth proxies. No taxes, flows or execution costs.

Theory
------
Suppose you put equal dollars in two funds and make no trades. If one fund doubles and the other
stays flat, you now own two dollars of the winner for every dollar of the other: weights of two
thirds and one third. This change in the mix is called drift. With equal starting dollars, divide
each holding's growth factor by the sum of all the growth factors to get its new weight. The drift
tells you what share faces the next price move. It isn't a fee or a measure of past profit.

For the tilted case assign relative starting dollars of two to TLT and one to each
other asset, then divide by their sum. Four equal weights of 25% therefore become
40% in TLT and 20% each elsewhere. Use those beginning weights to scale the growth
factors before normalizing the final values. Report end-minus-start within each
portfolio separately from the tilted-minus-equal end weights. The latter includes
the starting allocation difference and is not a measure of drift.
"""

import pandas as pd

import lab
import quant_input as q

CAPABILITY = ("yf.download + weight drift", "Follow buy-and-hold weight drift", 3)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def hold_weights(growth, starting_dollars):
    starting_weights = starting_dollars / starting_dollars.sum()
    sleeve_values = growth * starting_weights
    return sleeve_values.div(sleeve_values.sum(axis=1), axis=0)


def explore(frame):
    p = q.prices(frame)
    growth = p / p.iloc[0]
    if "TLT" not in growth:
        raise ValueError("need TLT to compare the specified opening tilt")
    starting_dollars = pd.Series(1.0, index=p.columns)
    weights = hold_weights(growth, starting_dollars)
    tilted_dollars = starting_dollars.copy()
    tilted_dollars.loc["TLT"] = 2.0
    tilted = hold_weights(growth, tilted_dollars)
    return q.by_asset(
        {
            "Start %": 100 * weights.iloc[0],
            "End %": 100 * weights.iloc[-1],
            "Drift pp": 100 * (weights.iloc[-1] - weights.iloc[0]),
            "Tilted start %": 100 * tilted.iloc[0],
            "Tilted end %": 100 * tilted.iloc[-1],
            "Tilted drift pp": 100 * (tilted.iloc[-1] - tilted.iloc[0]),
            "Tilt vs equal at end pp": 100 * (tilted.iloc[-1] - weights.iloc[-1]),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
