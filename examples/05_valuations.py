"""Read a valuation table

How does today’s trailing P/E compare with the values shown for earlier quarters?

Request two quarter-end columns from the MSFT valuation-measures time-series API. Current is an additional column.
Select trailing and forward P/E by their row labels, then transpose so the observation labels run down the page.
Keep trailing and forward multiples separate. One is based on earnings already reported; the other uses estimates.

Run the offline multiple bridge. How can the share price rise while forward P/E
falls? Check which rows still have a meaningful ratio when the new EPS is nonpositive.

Quarter-end labels are not publication timestamps. A table retrieved today is not a point-in-time backtest input.

Theory
------
Keep the numerator fixed to see what changes the multiple. At $120 per share, $6 in trailing
EPS implies a P/E of 20, while $8 in expected EPS implies 15. The second number did not get
smaller because the stock fell. If expected EPS instead approaches zero, the multiple can
soar even on a flat stock price; a negative P/E cannot be ranked as a bargain on this scale.
Check both the earnings basis and the observation date before comparing rows.

Run python examples/05_valuations.py --multiple-case. Keep the earnings horizon and
basis fixed in this invented comparison. A price change from 120 to 132 USD alone
would lift P/E from 20× to 22×. Increasing EPS from 6 to 8 USD alone would lower
P/E to 15×. Together the new multiple is 16.5×: the price rose 10% but P/E fell
17.5%. The exact change factor is the price growth factor divided by the EPS
growth factor. The two one-input revaluations do not generally add up to the combined
change. If new EPS is zero or negative, keep the observed price move but withhold
the new multiple and its change; do not rank the firm on that basis.
"""

import sys

import numpy as np
import pandas as pd
import yfinance as yf
import lab


def fetch():
    table = yf.Ticker("MSFT").get_valuation_measures(freq="quarterly", periods=2)
    return lab.check(table).rename_axis("Measure").reset_index()


def explore(frame):
    table = frame.set_index("Measure").reindex(["Trailing P/E", "Forward P/E"])
    if table.isna().all().all():
        raise ValueError("neither P/E measure was available")
    return table.T.rename_axis("Observation").reset_index()


def multiple_bridge(frame):
    """Decompose a consistently defined multiple, keeping invalid ratios blank."""
    p0, p1, e0, e1 = (
        frame[name].where(np.isfinite(frame[name]) & frame[name].gt(0))
        for name in ("Old price", "New price", "Old EPS", "New EPS")
    )
    return frame[["Case"]].assign(**{
        "Start P/E": p0 / e0,
        "Price-only P/E": p1 / e0,
        "EPS-only P/E": p0 / e1,
        "End P/E": p1 / e1,
        "Price move %": 100 * (p1 / p0 - 1),
        "P/E move %": 100 * ((p1 / p0) / (e1 / e0) - 1),
    })


def multiple_case():
    return multiple_bridge(pd.DataFrame({
        "Case": ["Higher EPS", "Zero EPS", "Negative EPS"],
        "Old price": [120, 120, 120], "New price": [132, 132, 132],
        "Old EPS": [6, 6, 6], "New EPS": [8, 0, -2],
    }))


if __name__ == "__main__":
    if sys.argv[1:] == ["--multiple-case"]:
        print("Original synthetic teaching data | same forward EPS basis")
        print(multiple_case().to_string(index=False, na_rep="Withheld",
                                       float_format=lambda v: f"{v:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
