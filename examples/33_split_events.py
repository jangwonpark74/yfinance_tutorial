r"""Audit a stock split in price history

How does Yahoo represent NVIDIA’s split in June 2024?

Fetch a narrow event window with actions enabled and auto-adjust disabled.
Keep the split ratio next to the ordinary close rather than multiplying prices automatically.
Compare the supplied close change with a deliberately wrong second split adjustment. Zero in the action column denotes no recorded split on that row.

Locate the split row. Run the optional --case to compare the position value under two documented share bases. Can identical closes and split ratios imply different holder returns?

Yahoo ordinary closes can already reflect splits. The absence of an event inside a narrow window does not establish as-traded share units.

Theory
------
A split changes the unit of ownership, not the claim on the company. Suppose one $100 share
becomes two $50 shares. The position still totals $100. If the provider has already restated
earlier closes to the new share unit, both closes in that example read $50. The split field
can therefore be positive on a day with no mechanical price move. Dividing the restated
previous close by the split ratio again would manufacture a return. If both supplied
closes are $50 and the factor is 2-for-1, that mistake reports \(\frac{50}{25}-1=+100\%\),
not the observed 0%. The counterfactual is not a way to infer the provider’s share
basis from price movements. A missing or invalid action entry is not evidence of no split.

The optional case keeps the same original holding of one share and the same 2-for-1 split
in three rows. With as-traded closes of $100 and $50 the position is worth $100 both times.
The same unchanged position can be recorded as $50 and $50 if the prior price and share
count are both stated in post-split units. But if $100 and $50 are already in post-split
units, the original one share was worth $200 and the two new shares are now worth $100.
The same visible $100-to-$50 price pair and ratio then imply a genuine 50% loss. Consult
the source's price-basis documentation; do not infer it from the size of the price move.
"""

import sys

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


def share_basis_case():
    """Reconcile a one-share position across a fictional 2-for-1 split, without cash flows."""
    old_shares, split_ratio = 1, 2
    event_shares, event_close = old_shares * split_ratio, 50
    rows = []
    for label, previous_close, restated in (
        ("As-traded, unchanged", 100, False),
        ("Restated, unchanged", 50, True),
        ("Restated, real loss", 100, True),
    ):
        previous_units = event_shares if restated else old_shares
        value_before = previous_close * previous_units
        value_after = event_close * event_shares
        rows.append((label, previous_close, event_close, split_ratio, previous_units,
                     event_shares, value_before, value_after,
                     100 * (event_close / previous_close - 1),
                     100 * (value_after / value_before - 1)))
    return pd.DataFrame(rows, columns=[
        "Price basis and outcome", "Previous close", "Event close", "Split ratio",
        "Previous shares in quoted units", "Event shares", "Value before", "Value after",
        "Price move %", "Holder return %",
    ])


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(share_basis_case().to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
