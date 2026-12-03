r"""What move does a VIX quote imply for the S&P 500?

If VIX closes at 20, is the options market pricing a 20% fall over the next month? Translate the quote into a move size before giving it a direction.

Read the ordinary closes of the Cboe VIX (^VIX) and the S&P 500 price index (^GSPC) on their US session dates.
Convert the annualized volatility quote to a 30-calendar-day scale, then multiply by the index level to express that scale in SPX points.

Double the S&P 500 level but keep VIX fixed. Which of the two move columns doubles? Run --range-case to see two fictional distributions with the same move scale but different chances of staying inside it.

The result is neither a price target nor a guaranteed trading range. These are closing index marks, not simultaneous executable option quotes or a return from owning VIX.

Theory
------
A VIX reading of 20 does not mean traders expect the S&P 500 to fall 20% next month. VIX uses prices
of S&P 500 index options at many strikes to measure the variance priced for the next 30 calendar
days. It quotes the square root of that variance on an annualized percentage scale. The number
describes the size of uncertainty reflected in option prices, not its direction. It isn't the
variability of VIX's own past readings or the quote for a single option.

Variance scales with time in this conversion; standard deviation scales with its square root. For a hypothetical VIX of 20, the 30-day scale is \(20\%\sqrt{\frac{30}{365}}\approx5.734\%\). At an SPX level of 5,000 that corresponds to about 286.691 index points in either direction. This is a first-order move scale, not a claim that 68% of real-world outcomes will land inside those bounds. Option prices also reflect what investors pay to transfer risk.

In the fictional case, use the 5.734% scale from the same VIX quote in
two symmetric distributions. One stays flat half the time and otherwise
moves about 8.11% up or down. The other stays flat 90% of the time and
otherwise moves about 18.13%. The rarer moves are larger, so both sets
of returns have the same standard deviation. Yet 50% of the first set
and 90% of the second are within one standard deviation of zero.

The familiar roughly 68% figure comes from an added normal-distribution
assumption, not from the VIX quote. These are stipulated returns to
illustrate that one variance number cannot identify a distribution;
neither case estimates real-world or option-implied event probabilities.
"""

import sys

import lab
import numpy as np
import pandas as pd
import volatility_input as vol
import yfinance as yf

CAPABILITY = (
    "yf.download + calendar-time scaling",
    "30-day implied move in percent and SPX points",
    3,
)


def fetch():
    bars = yf.download(
        ["^VIX", "^GSPC"],
        start=vol.START,
        end=vol.END,
        auto_adjust=False,
        progress=False,
        threads=False,
        group_by="column",
        ignore_tz=True,
    )
    return vol.captured_window(lab.dated(lab.check(bars)["Close"]), "^VIX", "^GSPC")


def move_scale(vix):
    return vix * np.sqrt(30 / 365)


def explore(frame):
    quotes = vol.levels(frame, "^VIX", "^GSPC").rename(
        columns={"^VIX": "VIX pts", "^GSPC": "SPX pts"}
    )
    quotes["30d move %"] = move_scale(quotes["VIX pts"])
    quotes["SPX move pts"] = quotes["SPX pts"] * quotes["30d move %"] / 100
    return quotes.reset_index()


def range_case():
    """Same centered standard deviation; different probability inside the band."""
    scale = move_scale(20.0)
    rows = []
    for label, p_move in [("More frequent moves", 0.5), ("Rarer moves", 0.1)]:
        jump = scale / np.sqrt(p_move)
        returns = np.array([-jump, 0.0, jump])
        probabilities = np.array([p_move / 2, 1 - p_move, p_move / 2])
        mean = probabilities @ returns
        sd = np.sqrt(probabilities @ (returns - mean) ** 2)
        inside = probabilities[np.abs(returns) <= scale].sum()
        rows.append((label, jump, sd, 100 * inside))
    return pd.DataFrame(
        rows, columns=["Case", "Nonzero move %", "30d SD %", "Inside one SD %"]
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--range-case"]:
        print(
            "Original illustrative distributions | VIX 20 move scale | not market probabilities"
        )
        print(range_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
