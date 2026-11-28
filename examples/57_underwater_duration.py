"""Count consecutive sessions below a peak

How long did each asset remain underwater without touching its high again?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Reset a counter whenever the adjusted price equals or exceeds its running peak. Separate completed spells from a spell still open at the end.

In the synthetic SPY path, compare its longest recovered spell with its open spell. Which recovery date remains unknowable?

Counts use observed sessions, not calendar days. Peaks before the sample are unknown.

Theory
------
Duration measures the time spent waiting for recovery, not the distance below the peak. On
hypothetical closes 100, 90, 95, 100, the spell lasts two observations: the rise from 90 to
95 improves wealth but does not end the wait. Returning exactly to 100 resets the count. If
the series stops at 95, the reported current spell is still open; its observed length is a
lower bound on the eventual time to recovery. Report the longest recovered
spell separately: count only the observations below the peak, not the recovery
date. If more than one recovered spell has the same length, use the earliest
recovery. For an open spell, record the last peak before it began and its first
deepest trough, but do not assign a recovery date to it. Zero recovered length
and a blank recovery date mean no completed underwater spell was observed.
"""

import pandas as pd
import lab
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
                "Longest recovered spell": int(completed.max()) if not completed.empty else 0,
                "Longest recovered spell end": completed.idxmax() if not completed.empty else None,
                "Current status": "Open at sample end" if current else "At sample peak",
                "Current peak date": peak_date,
                "Current trough date": trough_date,
                "Current trough %": 100 * (price.at[trough_date] / price.at[peak_date] - 1)
                if current else None,
                "As of": price.index[-1],
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
