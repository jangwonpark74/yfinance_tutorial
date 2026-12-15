r"""Break a duration hedge with a curve twist

What happens to a hedge matched at today’s curve if only the ten-year rate falls immediately afterward?

Freeze barbell positions at each starting curve; lower only the ten-year yield by 50 bp and reprice the ten-year obligation.

Shock the belly upward instead. Does the opposite shock produce exactly the opposite surplus change?

This is a hypothetical isolated key-rate shock. It assumes five- and thirty-year zero rates do not move; it is not a likelihood estimate.

Theory
------
**Keep the original hedge in place.** Lower only the ten-year yield. The five-year and
thirty-year assets retain their values under this model, but the ten-year obligation grows
more expensive. Reprice the original holdings to measure how much exposure the parallel hedge
left behind.

A promise of $100 in ten years has a higher PV at 3.5% than at 4%. A five/thirty-year barbell can start with zero parallel DV01 gap and still lose surplus when the middle rate falls.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + key-rate shock", "After twist surplus USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    short, long, _, status = d.match_barbell(frame)
    _, y10, near, far = d.obligations(frame)
    shocked = d.pv(80, 10, y10 - 0.005)
    return d.rows(
        {
            "Liability change USD": shocked - far,
            "After twist surplus USD": short + long - near - shocked,
            "Hedge status": status,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
