r"""Reconcile active returns to a dollar gap

Where did the manager’s lead in ending dollars come from?

Start both daily-reset accounts at $100. Compound them separately and split each change in the gap between new active return and growth on yesterday’s gap.

After a winning day, give both books the same negative return. Can the dollar lead shrink with zero new active return?

This gap compares two hypothetical funded accounts; it is not a tradable long–short P/L without financing and execution assumptions.

Theory
------
**Separate the old lead from the new one.** Grow yesterday’s dollar gap at the benchmark
return. Then multiply the manager’s opening wealth by today’s active return. Adding those
amounts gives the closing gap between the two accounts.

Write G for the manager-minus-benchmark dollar gap and M for manager wealth. The identity is \(G_t=G_{t-1}(1+b_t)+M_{t-1}(p_t-b_t)\), where p and b are manager and benchmark decimal returns. Using ending manager wealth would count part of today’s move twice.

If the books start a day at $110 and $100 and both lose 10%, the lead shrinks from $10 to $9. The manager did not underperform that day; the same percentage loss applied to more dollars.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + wealth gap", "Wealth gap USD", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    _, p, b = d.sleeves(frame)
    pm, bm = 100 * (1 + p).cumprod(), 100 * (1 + b).cumprod()
    oldp = pm.shift(fill_value=100)
    oldgap = (pm - bm).shift(fill_value=0)
    return d.rows(
        {
            "New active USD": oldp * (p - b),
            "Growth on prior gap USD": oldgap * b,
            "Manager USD": pm,
            "Policy USD": bm,
            "Wealth gap USD": pm - bm,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
