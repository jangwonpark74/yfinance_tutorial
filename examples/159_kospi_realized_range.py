r"""What does the daily range miss about KOSPI volatility?

Could a Korean equity index have a flat intraday range every day and still expose an overnight holder to risk? Compare two backward-looking measures on the broad KOSPI Composite.

Download daily high, low and close levels for the KOSPI Composite (^KS11), not the KOSPI 200 or its volatility index.
Compare the sample standard deviation of 20 close-to-close log returns with Parkinson’s estimator from the same 20 sessions’ high–low ranges. Annualize both on a 252-session convention.

Make every high and low equal to that day’s close, but alternate closes between 100 and 110. Predict each estimate before replaying your altered input. Then run --path-case to see the opposite: flat closes but visible intraday movement.

Intraday ranges do not observe a jump between yesterday’s close and today’s open. Neither historical estimator is the option-implied VKOSPI, which refers to a different underlying, the KOSPI 200.

Theory
------
For each session, \(r_t=\log\!\left(\frac{P_t}{P_{t-1}}\right)\). The close-based estimate is \(100\sqrt{252}\,\operatorname{sd}(r)\). Twenty returns require twenty-one closes. Opposite intraday excursions can cancel by the close; a close-to-close measure cannot see them.

Parkinson’s diffusion model relates the expected squared log high/low ratio to 4 log(2) times the session variance. Average the squared log ranges before taking a square root. An overnight jump with no subsequent trading range contributes zero to this estimator but still changes the holder’s close-to-close return. Its efficiency argument assumes a continuously observed, driftless diffusion: holidays, discrete index marks and overnight news are reasons to compare the two estimates, not to declare the smaller one correct.

In the fictional path comparison, one tape alternates closes at 100 and 101 with
no intraday range. The other closes at 100 every day but ranges from 99.5 to 100.5.
The close-based estimate is positive only in the first tape. The range-based estimate
is positive only in the second. For \(n=20\) ranges its full expression is
\[
100\sqrt{\frac{252}{4n\log(2)}
          \sum_{t=1}^n \left[\log\!\left(H_t/L_t\right)\right]^2}.
\]
A close investor sees the between-session jumps; an intraday risk limit must also
account for moves that reverse before the close. Neither estimate tells you the
order in which that day's high and low occurred, and their difference is not a
separate estimate of overnight variance.
"""
import sys

import numpy as np
import pandas as pd
import yfinance as yf

import lab
import volatility_input as vol

CAPABILITY = ('Ticker.history + Parkinson range', 'Two annualized KOSPI Composite volatility estimates', 2)


def fetch():
    bars = yf.Ticker('^KS11').history(start=vol.START, end=vol.END, auto_adjust=False, timeout=15)
    return vol.captured_window(lab.dated(lab.check(bars)), 'High', 'Low', 'Close')


def explore(frame):
    p = vol.levels(frame, 'High', 'Low', 'Close')
    if len(p) < 21 or ((p.High < p.Low) | (p.High < p.Close) | (p.Close < p.Low)).any():
        raise ValueError('need 21 or more observed sessions with consistent high, low and close levels')
    close_r = np.log(p.Close).diff()
    range_var = np.log(p.High / p.Low).pow(2) / (4 * np.log(2))
    estimates = pd.DataFrame({'Close vol %': 100 * np.sqrt(252) * close_r.rolling(20).std(ddof=1),
                              'Range vol %': 100 * np.sqrt(252 * range_var.rolling(20).mean())})
    estimates['Close minus range pp'] = estimates['Close vol %'] - estimates['Range vol %']
    return estimates.iloc[20:].reset_index()


def path_case():
    """Two fictional tapes with variation visible to different measurements."""
    dates = pd.bdate_range('2024-06-03', periods=21).strftime('%Y-%m-%d')
    jumping_close = np.resize([100., 101.], len(dates))
    tapes = [
        ('Between-session jumps', pd.DataFrame({'Date': dates, 'Close': jumping_close,
                                                'High': jumping_close, 'Low': jumping_close})),
        ('Intraday swings', pd.DataFrame({'Date': dates, 'Close': 100., 'High': 100.5, 'Low': 99.5})),
    ]
    return pd.concat([explore(tape).assign(Path=label) for label, tape in tapes],
                     ignore_index=True)[['Path', 'Close vol %', 'Range vol %', 'Close minus range pp']]


if __name__ == '__main__':
    if sys.argv[1:] == ['--path-case']:
        print('Original synthetic teaching data | two fictional OHLC tapes')
        print(path_case().to_string(index=False, float_format='{:.3f}'.format))
    else:
        lab.run(__file__, fetch, explore)
