r"""Did the KOSPI 200 realize the variance priced by VKOSPI?

Keep the VKOSPI quote at its original date. How does the variance priced by Korean index options compare with the squared KOSPI 200 returns observed over the following 30 calendar days?

Pair KRED’s published VKOSPI observations with Naver’s KOSPI 200 cash-index closes, retaining the union of observed dates. Do not substitute the KOSPI Composite, an ETF or US VIX.
Use only origins with an exact closing observation 30 calendar days later and an intact price path. The student tape checks that path against separate session records. Report unscored origins as well as completed comparisons.

Delete the June 4 observation row in the student tape but keep its session row. Which part of the June 3 result remains known? Why does the scheduled closure on June 6 not break the complete case? Compare an exact expiry on a closed day with one whose scheduled close is missing.

An ex-post implied-minus-realized variance gap is neither a directly tradable profit nor proof of a variance risk premium. Daily closes miss intraday variation; adjacent origins usually share most of their future returns. When no calendar records are supplied, session coverage is unverified even for scored origins.

Theory
------
VKOSPI summarizes roughly one month of variance priced through KOSPI 200 options. Compare like with like: square the quote in volatility points, rather than subtracting a standard deviation from a variance. The realized proxy is \[\frac{365}{30}\sum_i\left[100\log\!\left(\frac{P_i}{P_{i-1}}\right)\right]^2\] over returns after the origin through expiry. Do not demean those returns or include the move into the origin. This annualization is tied to the actual 30-calendar-day interval, not to an assumed number of trading sessions.

For a hypothetical quote of 20 and just one nonzero 2% log return, implied variance is 400 squared points, realized variance is 48.667 and the gap is +351.333. The entire future path is needed to know that gap; at the origin, only 400 is observable. A positive gap on a single path is not the difference between two conditional expectations. Requiring a close on the exact expiry also changes the set of origins studied.

The student tape contains separate `session` and `observation` rows. A
scheduled session still exists if both price sources omit it. The fictional
calendar excludes June 6; the intact 30-day path has 21 returns, including
a jump from 100 to 110 and a reversal to 100. Deleting the June 4 close
can hide both moves if you difference only observed rows. Reindexing to
the supplied calendar preserves the gap and withholds realized variance
rather than treating it as zero. An exact expiry that falls on a scheduled closure
is a design exclusion, not a missing quote. If the date is a session but no close
arrived, label that as an expected expiry close missing. Neither gets a realized
variance estimate, and neither is shifted to a different horizon. The tape is not
an official KRX calendar.
"""
import numpy as np
import pandas as pd

import lab
import volatility_input as vol

DATA_PROVIDER = lab.KRED_NAVER
CAPABILITY = ('KRVKOSPI + KPI200 daily closes', '30-calendar-day implied versus subsequent realized variance', 25)


def fetch():
    return pd.concat([vol.vkospi(), vol.kospi200()], axis=1).sort_index().rename_axis('Date').reset_index()


def path_panel(frame):
    if 'Record' not in frame:
        panel = vol.levels(frame, 'VKOSPI', 'KOSPI 200')
        panel.index = pd.DatetimeIndex(panel.index)
        return panel, False
    if not frame['Record'].isin(['session', 'observation']).all():
        raise ValueError('Record must be session or observation')
    sessions = frame.loc[frame['Record'].eq('session')]
    if sessions[['VKOSPI', 'KOSPI 200']].notna().any().any():
        raise ValueError('session records must not contain quotes')
    expected = pd.DatetimeIndex(lab.daily_panel(sessions).index)
    panel = vol.levels(frame.loc[frame['Record'].eq('observation')], 'VKOSPI', 'KOSPI 200')
    panel.index = pd.DatetimeIndex(panel.index)
    if not panel.index.isin(expected).all():
        raise ValueError('observation outside supplied session calendar')
    return panel.reindex(expected), True


def explore(frame):
    p, scheduled = path_panel(frame)
    squared = (100 * np.log(p['KOSPI 200']).diff()).pow(2)
    rows = []
    for start, quote in p['VKOSPI'].items():
        end = start + pd.Timedelta(days=30)
        path = squared.loc[(squared.index > start) & (squared.index <= end)]
        realized = np.nan
        if pd.isna(quote):
            status = 'no origin quote'
        elif end > p.index[-1]:
            status = 'beyond sample'
        elif end not in p.index:
            status = 'expiry not a scheduled session' if scheduled else 'no expiry close'
        elif pd.isna(p.at[end, 'KOSPI 200']):
            status = 'missing expected expiry close' if scheduled else 'no expiry close'
        elif pd.isna(p.at[start, 'KOSPI 200']) or path.isna().any():
            status = 'missing expected close' if scheduled else 'incomplete price path'
        else:
            status = 'scored'
            realized = (365 / 30) * path.sum()
        rows.append({'Origin': start.date().isoformat(), 'Expiry': end.date().isoformat(), 'VKOSPI pts': quote,
                     'Status': status, 'Calendar basis': 'Supplied sessions' if scheduled else 'Unverified observed rows',
                     'Returns': len(path) if status == 'scored' else None,
                     'Implied var pt²': quote**2, 'Realized var pt²': realized, 'Realized vol %': np.sqrt(realized),
                     'Variance gap pt²': quote**2 - realized})
    return pd.DataFrame(rows).astype({'Returns': 'Int64'})


if __name__ == '__main__':
    lab.run(__file__, fetch, explore, provider=DATA_PROVIDER)
