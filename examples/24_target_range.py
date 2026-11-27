"""Put analyst targets on one scale

How far are high, median and low targets from the same quoted price?

Read the current price and target summary from a single MSFT response.
Reshape targets into named rows so mean and median are not confused.
Scale each target relative to current price and compare the resulting distances.

Compare mean versus median. What would one unusually high target do to each?

Target distance is not an expected return or a probability. The service may not expose the age of each underlying forecast.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("get_analyst_price_targets", "Target distance from quote", 2)


def fetch():
    targets = yf.Ticker("MSFT").get_analyst_price_targets()
    values = pd.Series(targets).reindex(["low", "median", "mean", "high"])
    if values.dropna().empty:
        raise ValueError("no analyst targets")
    return (
        values.rename_axis("Statistic")
        .reset_index(name="Target")
        .assign(Current=targets.get("current"))
    )


def explore(frame):
    current = pd.to_numeric(frame["Current"], errors="coerce")
    return frame.assign(
        **{"Distance %": 100 * (frame["Target"] / current.where(current > 0) - 1)}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
