r"""Is the ten-year point off the line?

How unusual is the ten-year yield relative to its two neighbors?

Draw a straight line from five to thirty years; subtract its ten-year height from the observed ten-year mark.

Construct three marks on a straight but steep line. Why does the simple average of the wings fail?

A straight maturity line is a comparison convention, not fair value or a tradable butterfly.

Theory
------
The ten-year point lies only one fifth of the way from five to thirty. Interpolation therefore gives four fifths of the weight to the five-year quote. A positive residual means a higher yield, not necessarily a cheap security.

The reference is \(y_{5}+(10-5)(y_{30}-y_{5})/(30-5)\). The subscripts are maturities in years. Subtract this reference from the observed belly before converting to basis points.

With wings at 3% and 5%, the interpolated ten-year mark is 3.40%. A ten-year mark of 3.50% stands 10 bp above the line, not 50 bp below its midpoint.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + belly", "Belly residual bp", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    y = d.curve(frame)
    line = 0.8 * y["5Y"] + 0.2 * y["30Y"]
    return d.rows(
        {
            "10Y yield %": y["10Y"],
            "Interpolated %": line,
            "Belly residual bp": 100 * (y["10Y"] - line),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
