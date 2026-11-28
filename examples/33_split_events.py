"""Audit a stock split in price history

How does Yahoo represent NVIDIA’s split in June 2024?

Fetch a narrow event window with actions enabled and auto-adjust disabled.
Keep the split ratio next to the ordinary close rather than multiplying prices automatically.
Compare the supplied close change with a deliberately wrong second split adjustment. Zero in the action column denotes no recorded split on that row.

Locate the split row. What error would you introduce by dividing an already split-restated historical close again?

Yahoo ordinary closes can already reflect splits. The absence of an event inside a narrow window does not establish as-traded share units.

Theory
------
A split changes the unit of ownership, not the claim on the company. Suppose one $100 share
becomes two $50 shares. The position still totals $100. If the provider has already restated
earlier closes to the new share unit, both closes in that example read $50. The split field
can therefore be positive on a day with no mechanical price move. Dividing the restated
previous close by the split ratio again would manufacture a return. If both supplied
closes are $50 and the factor is 2-for-1, that mistake reports $50 / $25 − 1 = +100%,
not the observed 0%. The counterfactual is not a way to infer the provider’s share
basis from price movements. A missing or invalid action entry is not evidence of no split.
"""

import pandas as pd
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
    factor = pd.to_numeric(frame["Stock Splits"], errors="coerce")
    valid_action = factor.ge(0) & factor.lt(float("inf"))
    split = factor.gt(0) & valid_action
    change = lab.usable_prices(frame["Close"]).pct_change(fill_method=None)
    return frame.assign(
        **{
            "Split recorded": split.astype("boolean").where(valid_action),
            "Price move %": 100 * change,
            "Double-adjusted move % (wrong)": 100 * ((1 + change) * factor.where(split) - 1),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
