"""Rebase two assets to the same starting value

How did SPY and IWM evolve from the first date both had a valid adjusted close?

Download adjusted closes and find the first date where both funds have positive prices.
Set each value on that common date to 100. Preserve all later dates, including missing observations.
Read an index level of 105 as a 5% change from that anchor, regardless of the original share prices.

Run --anchor-case: can the same two funds finish in the opposite order when you start one day later? Then remove the first IWM price and check where both series start.

A rebased price path is not a portfolio simulation. The chosen base date materially affects the comparison.

Theory
------
Start both chart lines at 100 as if you had invested $100 in each fund on the same day. A share
rising from $50 to $60 takes its line to 120. A more expensive share rising from $100 to $110
reaches only 110: the dollar gain per share is identical, but the gain per dollar invested is not.
Start at the first usable positive price shared by both funds. Changing the chart's scale can't
change either fund's return between two given dates; changing the starting date can change the
comparison.

**Worked case: same end date, different winner.** Fund A moves from $100 to
$125 to $120. Fund B moves from $50 to $50 to $55. Start on the first date
and A leads, up 20% versus B’s 10%. Start one date later and B leads, up
10% while A is down 4%. The price paths did not change. The later report
simply excludes A’s early gain. Choose and disclose the common start date
before comparing results; picking a start after looking at the winner can
make either fund look better.

Run `uv run --offline --no-sync python examples/36_common_base.py --anchor-case`
to compare the same two synthetic funds and end date.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("yf.download + rebasing", "Common-base index paths", 3)


def fetch():
    symbols = ["SPY", "IWM"]
    raw = yf.download(
        symbols,
        period="1mo",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Adj Close"].reindex(columns=symbols))


def explore(frame):
    prices = lab.usable_prices(lab.daily_panel(frame))
    valid = prices.notna().all(axis=1)
    if not valid.any():
        raise ValueError("no common positive anchor")
    base = valid[valid].index[0]
    return (
        (prices.loc[base:] / prices.loc[base] * 100).add_suffix(" index").reset_index()
    )


def anchor_case():
    """Keep both prices and the end date fixed; move only the report start."""
    prices = pd.DataFrame(
        {
            "Date": ["2025-02-03", "2025-02-04", "2025-02-05"],
            "Fund A": [100, 125, 120],
            "Fund B": [50, 50, 55],
        }
    )
    rows = []
    for window in (prices, prices.iloc[1:]):
        path = explore(window)
        end = path.iloc[-1]
        a, b = end["Fund A index"] - 100, end["Fund B index"] - 100
        rows.append(
            (path["Date"].iloc[0], end["Date"], a, b, "Fund A" if a > b else "Fund B")
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Start date",
            "End date",
            "Fund A return %",
            "Fund B return %",
            "Leader",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--anchor-case"]:
        print("Original synthetic prices: change only the common start date.")
        print(anchor_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
