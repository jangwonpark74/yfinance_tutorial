"""Audit a stock split in price history

How does Yahoo represent NVIDIA’s split in June 2024?

Fetch a narrow event window with actions enabled and auto-adjust disabled.
Keep the split ratio next to the ordinary close rather than multiplying prices automatically.
Compare the price change across the event to the ratio. Zero in the action column denotes no recorded split on that row.

Locate the split row. What error would you introduce by dividing an already split-restated historical close again?

Yahoo ordinary closes can already reflect splits. The absence of an event inside a narrow window does not establish as-traded share units.

Theory
------
A split changes the unit of ownership, not the claim on the company. Suppose one $100 share
becomes two $50 shares. The position still totals $100. If the provider has already restated
earlier closes to the new share unit, both closes in that example read $50. The split field
can therefore be positive on a day with no mechanical price move. Dividing the restated
series by the split ratio again would manufacture a return.
"""

import yfinance as yf
import lab

CAPABILITY = ("history(actions=True)", "Split event and price context", 2)


def fetch():
    bars = yf.Ticker("NVDA").history(
        start="2024-06-06", end="2024-06-13", actions=True, auto_adjust=False
    )
    return lab.dated(lab.check(bars)[["Close", "Stock Splits"]])


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    return frame.assign(
        **{
            "Split recorded": frame["Stock Splits"]
            .gt(0)
            .where(frame["Stock Splits"].notna()),
            "Price move %": lab.usable_prices(frame["Close"]).pct_change(fill_method=None) * 100,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
