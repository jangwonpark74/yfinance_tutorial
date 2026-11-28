"""Count consecutive sessions below a peak

How long did each asset remain underwater without touching its high again?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Reset a counter whenever the adjusted price equals or exceeds its running peak.

Construct two paths with the same deepest loss but different recovery speeds.

Counts use observed sessions, not calendar days. Peaks before the sample are unknown.

Theory
------
Duration measures the time spent waiting for recovery, not the distance below the peak. On
hypothetical closes 100, 90, 95, 100, the spell lasts two observations: the rise from 90 to
95 improves wealth but does not end the wait. Returning exactly to 100 resets the count. If
the series stops at 95, the reported current spell is still open; its observed length is a
lower bound on the eventual time to recovery.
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
        rows.append(
            {
                "Asset": asset,
                "Longest spell": int(age.max()),
                "Current spell": int(age.iloc[-1]),
                "Peak or above days": int((~under).sum()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
