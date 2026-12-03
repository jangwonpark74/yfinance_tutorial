r"""Compare two tickers on the same dates

If Monday’s adjusted close is $100 and Tuesday’s is $105, the one-session
return is 5%. If Tuesday’s price is missing, what can you say about Tuesday’s
return or Wednesday’s?

Download SPY and QQQ together. Keep one adjusted-close column for each fund.
Calculate each fund’s percentage change from the previous row. Keep the input
prices next to their returns so you can see which numbers each return used.

Run the offline --alignment-case. Find the missing Tuesday price for fund B.
Why can fund A still have a Tuesday return when fund B cannot?

A blank return is unknown, not 0%. Do not remove incomplete dates before
calculating returns.

Theory
------
A daily return needs two prices: today's adjusted close and the preceding session's adjusted close
for the same fund. Suppose Monday, Tuesday and Wednesday are trading sessions. You have all three
closes for fund A but no Tuesday close for fund B. You can measure B's Monday-to-Wednesday change,
but you cannot tell how much happened on Tuesday or Wednesday. Keep Tuesday's row. Both daily
returns for B are unknown; fund A can still have two perfectly good returns.

The download groups columns by price field and then ticker. Selecting
`panel["Adj Close"]` leaves the ticker columns; `reindex(columns=SYMBOLS)`
keeps a requested ticker visible even if its entire column is missing.
After sorting the dates, `pct_change(fill_method=None)` compares consecutive
rows without filling price gaps. It returns a fraction; multiply by 100 to
display a percentage.

The optional synthetic case uses four consecutive sessions on one shared
calendar. The Tuesday price is missing for B only. Differencing first
preserves A’s +5% Tuesday and 0% Wednesday observations; B’s Wednesday
one-session change is unknown. An inner join on price availability before
differencing discards Tuesday for both. It then labels the Monday-to-Wednesday
moves of +5% and +21% as Wednesday changes. Those two-session returns are
valid only with their longer horizon stated, for example:
\[
\frac{P_{\mathrm{B,Wed}}}{P_{\mathrm{B,Mon}}}-1
=\frac{121}{100}-1=21\%.
\]
Thursday has valid one-session returns for both assets under either method.
Drop missing pairs after constructing returns on the intended session grid.
If both bars are absent on a date, the provider's union cannot supply that
row; use an independently specified calendar to detect it.

Run `uv run --offline --no-sync python examples/03_batch_returns.py --alignment-case`
and compare the dates and prior-price labels before using the paired sample.

"""

import sys

import lab
import pandas as pd
import yfinance as yf

SYMBOLS = ["SPY", "QQQ"]


def fetch():
    panel = yf.download(
        SYMBOLS,
        period="5d",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
    )
    return lab.dated(lab.check(panel)["Adj Close"].reindex(columns=SYMBOLS))


def explore(frame):
    prices = lab.daily_panel(frame)
    usable = lab.usable_prices(prices)
    returns = usable.pct_change(fill_method=None)
    percent = (100 * returns).add_suffix(" change %")
    return prices.join(percent).reset_index()


def alignment_case():
    """Contrast return-first processing with a premature complete-price join."""
    frame = pd.DataFrame(
        {
            "Date": ["2025-02-03", "2025-02-04", "2025-02-05", "2025-02-06"],
            "A": [100, 105, 105, 115.50],
            "B": [100, None, 121, 133.10],
        }
    )
    returns = ["A change %", "B change %"]
    proper = explore(frame).set_index("Date")[returns]
    proper.columns = ["A session %", "B session %"]
    complete = frame.dropna(subset=["A", "B"])
    misleading = explore(complete).set_index("Date")[returns]
    misleading.columns = ["A drop-first %", "B drop-first %"]
    misleading["Drop-first prior date"] = misleading.index.to_series().shift()
    return frame.set_index("Date").add_suffix(" close").join(proper).join(misleading)


if __name__ == "__main__":
    if sys.argv[1:] == ["--alignment-case"]:
        print(
            "Original synthetic data: four scheduled sessions, B is missing on Tuesday."
        )
        print(
            alignment_case().to_string(na_rep="Withheld", float_format="{:.2f}".format)
        )
    else:
        lab.run(__file__, fetch, explore)
