r"""Buy the least risk that clears a return floor

Does an ambitious required return leave any feasible allocation?

Use the minimum, midpoint and maximum asset means as floors, then ask for one percentage point beyond the maximum. Minimize risk only among eligible grid portfolios.

Raise the last feasible floor above the highest asset mean. Explain why no long-only mix can reach it.

A feasible estimated floor is not a promised realized return. An absent allocation means infeasible, not zero volatility.

Theory
------
**Filter by return before comparing risk.** Keep every mix whose estimated return meets or
exceeds the floor. If the lowest-risk portfolio already qualifies, it remains the answer.
Raising the floor can remove choices but cannot add any.

Solve \(\min_w w^\top\Sigma w\) subject to \(w^\top\mu\geq m\). A fully invested long-only average cannot exceed its largest constituent mean. Returning missing weights for an impossible floor is more informative than publishing the nearest miss as a solution.

**Desk check: a spending target is not a return guarantee.** If the committee needs 5% net and assumes an additive 0.5 percentage points of annual expense, screen for at least 5.5% gross, not 5%. Inspect both the qualifying count and the weights: the last feasible floor can leave the entire account in one ETF. If none qualifies, report the shortfall rather than silently allowing leverage or relaxing the target.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Buy the least risk that clears a return floor",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    g = m.grid(m.returns(frame))
    lo, hi = g["mean"].min(), g["mean"].max()
    rows = []
    for floor in (lo, (lo + hi) / 2, hi, hi + 0.01):
        eligible = g[g["mean"] >= floor - 1e-12]
        record = {"Floor %": 100 * floor, "Eligible mixes": len(eligible)}
        if not eligible.empty:
            record.update(m.report(eligible.loc[eligible["var"].idxmin()]))
        rows.append(record)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
