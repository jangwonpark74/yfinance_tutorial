r"""Link daily attribution to the terminal gap

Which earlier decisions still explain the manager’s lead at the reporting close?

Scale each day’s three effects by prior manager wealth and subsequent benchmark growth, then add across dates.

Make both funds fall together after an active win. Compare the win’s linked value with its original one-day value.

The terminal link uses later benchmark returns on purpose. It is end-of-window reporting, not a signal available on the attributed date.

Theory
------
**Link each day’s contribution to ending wealth.** Replace benchmark returns with manager
returns in date order. Each substitution changes the final balance by the manager’s growth up
to that point, multiplied by the day’s return difference and the benchmark’s remaining growth.
The intermediate differences cancel when added.

For interval t, let p be the manager return and b the policy return. Its contribution per initial dollar is \(\left[\prod_{j<t}(1+p_j)\right](p_t-b_t)\left[\prod_{j>t}(1+b_j)\right]\). The first interval has no prior growth and the last has no remaining growth, so each empty product is one.

With an opening $100, a +1 point active difference on day one and a common −10% day two, the first decision contributes $0.90 at the end. A subsequent flat benchmark would preserve the full dollar.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + terminal linking factor", "Linked gap pp", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    a, s, i, p, b = d.effects(frame)
    prior = (1 + p).cumprod().shift(fill_value=1)
    bgrowth = (1 + b).cumprod()
    link = 100 * prior * (bgrowth.iloc[-1] / bgrowth)
    return d.rows(
        {
            "Linked allocation pp": link * a,
            "Linked selection pp": link * s,
            "Linked interaction pp": link * i,
            "Linked gap pp": link * (a + s + i),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore, event_report=d.linked_report)
