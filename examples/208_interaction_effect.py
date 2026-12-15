r"""Who gets credit for sizing a winning pick?

What extra result comes from putting more capital behind the manager’s relative winner?

Multiply each active sleeve weight by its within-sleeve fund return difference. Sum both signed products.

Keep both fund substitutions but restore policy weights. What happens to interaction versus selection?

Interaction depends on the attribution convention. It does not represent an additional cash flow into the portfolio.

Theory
------
**Measure the effect of the extra capital.** Multiply the difference in weights by the
difference in fund returns within each asset class. A negative weight difference times a
negative return difference gives a positive interaction. The manager held less of the weaker
fund.

A 10-point underweight paired with a −3 point within-bucket miss contributes +0.30 points of interaction: the manager exposed less capital to the miss.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + interaction effect", "Interaction pp", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    r, _, _ = d.sleeves(frame)
    e = 10 * (r.QQQ - r.SPY)
    f = -10 * (r.TLT - r.IEF)
    return d.rows(
        {"Equity interaction pp": e, "Bond interaction pp": f, "Interaction pp": e + f}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
