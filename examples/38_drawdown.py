"""Track a drawdown from its running peak

How far below its earlier high did QQQ trade inside this sample?

Keep adjusted closes in chronological order.
At each date take the highest price observed so far; divide the current price by that peak and subtract one.
Sort by drawdown to see the deepest observations. A new high has zero drawdown.

Replace the running maximum with the maximum of the entire series. Why would that give early dates knowledge of the future?

The window starts with no knowledge of preceding peaks. This is sample drawdown, not lifetime maximum drawdown.
"""

import yfinance as yf
import lab

CAPABILITY = ("history + cummax", "Underwater observations", 2)


def fetch():
    bars = yf.Ticker("QQQ").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Adj Close"]])


def explore(frame):
    rows = frame.sort_values("Date").copy()
    price = rows["Adj Close"]
    rows["Running peak"] = price.cummax()
    rows["Drawdown %"] = 100 * (
        price / rows["Running peak"].where(rows["Running peak"] > 0) - 1
    )
    return rows.sort_values("Drawdown %").head(6)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
