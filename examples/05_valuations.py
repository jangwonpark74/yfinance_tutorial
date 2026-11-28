"""Read a valuation table

How does today’s trailing P/E compare with the values shown for earlier quarters?

Request two quarter-end columns from the MSFT valuation-measures time-series API. Current is an additional column.
Select trailing and forward P/E by their row labels, then transpose so the observation labels run down the page.
Keep trailing and forward multiples separate. One is based on earnings already reported; the other uses estimates.

Run with periods=4. Does changing the number of prior quarters change the meaning of Current?

Quarter-end labels are not publication timestamps. A table retrieved today is not a point-in-time backtest input.

Theory
------
Keep the numerator fixed to see what changes the multiple. At $120 per share, $6 in trailing
EPS implies a P/E of 20, while $8 in expected EPS implies 15. The second number did not get
smaller because the stock fell. If expected EPS instead approaches zero, the multiple can
soar even on a flat stock price; a negative P/E cannot be ranked as a bargain on this scale.
Check both the earnings basis and the observation date before comparing rows.
"""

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


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
