r"""Which end drove the steepening?

The term spread widened. Were short yields falling or long yields rising?

Compare changes in the two endpoint yields and label the sign of the change in their spread.

Lower both endpoints, but lower the short end more. Predict the shape label before replay.

The shape label describes a change, not the sign of the spread or the cause of the move.

Theory
------
**Trace the change in slope to both endpoints.** Subtract the short yield’s change from the
long yield’s change. A positive result means the curve steepened. Check the signs of both
moves to see whether yields rose, fell or moved in opposite directions.

If five-year yields fall 20 bp while thirty-year yields fall 5 bp, the curve steepens 15 bp. A 15 bp rise at the long end with the short end unchanged produces exactly the same shape change.
"""

import institutional_desk as d
import lab
import numpy as np

CAPABILITY = ("yf.download + steepening", "Slope change bp", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    move = d.curve(frame).diff().iloc[1:] * 100
    shift = move["30Y"] - move["5Y"]
    shape = np.select(
        [shift > 1e-9, shift < -1e-9], ["Steepening", "Flattening"], default="Unchanged"
    )
    return d.rows(
        {
            "5Y change bp": move["5Y"],
            "30Y change bp": move["30Y"],
            "Slope change bp": shift,
            "Shape": shape,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
