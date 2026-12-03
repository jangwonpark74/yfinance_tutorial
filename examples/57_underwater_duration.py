r"""Count consecutive sessions below a peak

How long did each asset remain underwater without touching its high again?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Reset a counter whenever the adjusted price equals or exceeds its running peak. Separate completed spells from a spell still open at the end.

In the synthetic SPY path, compare its longest recovered spell with its open spell. Which recovery date remains unknowable?

Counts use observed sessions, not calendar days. Peaks before the sample are unknown.

Theory
------
Depth asks “How far below my peak am I?” Duration asks “How long have I been waiting to get back?”
On closes of 100, 90, 95, 100, two observations sit below the peak. The rise to 95 helps, but the
wait doesn't end until 100. If the file ends at 95, you know you have waited at least two
observations; you don't know the eventual recovery date.

Report the longest recovered spell separately: count only the observations below the peak, not the
recovery date. If more than one recovered spell has the same length, use the earliest recovery. For
an open spell, record the last peak before it began and its first deepest trough, but do not assign
a recovery date to it. Zero recovered length and a blank recovery date mean no completed underwater
spell was observed.

**Worked case: starting the reporting window can hide an open spell.** Run `--history-case`.
Both views report as of the same final close of 97. The reporting window sees only
95, 92, 97. It treats 95 as the first peak and finds a one-session spell that
recovers at 97. Three earlier observed closes, 100, 98, 96, change the picture.
With that history included, 97 is still below 100, the trough at 92 is 8% down,
and the same spell has remained open for five observed sessions: two before the
reporting window and three inside it.

\[
H_t=\max_{s\le t,\ s\ \mathrm{observed}} P_s,\qquad
a_t=\begin{cases}0,&P_t=H_t,\\ a_{t-1}+1,&P_t<H_t.\end{cases}
\]

Initialize from the earliest trusted mark and keep reporting dates separate from
the history used to establish peak and age. An older peak not present in either
view remains unknown. Do not use prices after the reporting cutoff to establish
whether an open spell recovered.
A status flag is not a close. A true flag converted to 1 USD would show a
fictitious 99% drawdown below a 100 USD peak. This complete-panel example
rejects an invalid mark before measuring a spell. A genuine 1 USD price
would still count.
"""

import sys

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + underwater duration",
    "Count consecutive sessions below a peak",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    rows = []
    for asset, price in p.items():
        under = price.lt(price.cummax())
        age = under.groupby((~under).cumsum()).cumsum()
        recovered = ~under & under.shift(fill_value=False)
        completed = age.shift(fill_value=0).loc[recovered]
        current = int(age.iloc[-1])
        peak_date = price.index[-current - 1] if current else None
        trough_date = price.iloc[-current:].idxmin() if current else None
        rows.append(
            {
                "Asset": asset,
                "Longest spell": int(age.max()),
                "Current spell": current,
                "Peak or above days": int((~under).sum()),
                "Longest recovered spell": (
                    int(completed.max()) if not completed.empty else 0
                ),
                "Longest recovered spell end": (
                    completed.idxmax() if not completed.empty else None
                ),
                "Current status": "Open at sample end" if current else "At sample peak",
                "Current peak date": peak_date,
                "Current trough date": trough_date,
                "Current trough %": (
                    100 * (price.at[trough_date] / price.at[peak_date] - 1)
                    if current
                    else None
                ),
                "As of": price.index[-1],
            }
        )
    return pd.DataFrame(rows)


def history_case():
    prices = pd.DataFrame(
        {
            "Date": [
                "2026-01-05",
                "2026-01-06",
                "2026-01-07",
                "2026-01-08",
                "2026-01-09",
                "2026-01-12",
            ],
            "Synthetic": [100, 98, 96, 95, 92, 97],
        }
    )
    rows = []
    for label, frame in (
        ("Window only", prices.iloc[3:]),
        ("Including prior marks", prices),
    ):
        row = explore(frame).drop(columns="Asset").iloc[0]
        rows.append({"View": label, "History starts": frame["Date"].iloc[0], **row})
    return pd.DataFrame(rows)[
        [
            "View",
            "History starts",
            "As of",
            "Current status",
            "Current spell",
            "Current peak date",
            "Current trough date",
            "Current trough %",
            "Longest recovered spell",
            "Longest recovered spell end",
        ]
    ]


if __name__ == "__main__":
    if sys.argv[1:] == ["--history-case"]:
        print("Original synthetic data: same reporting window, different peak history.")
        print(
            history_case().to_string(
                index=False, float_format=lambda value: f"{value:.2f}"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
