r"""What does the daily range miss about KOSPI volatility?

Could a Korean equity index have a flat intraday range every day and still expose an overnight holder to risk? Compare two backward-looking measures on the broad KOSPI Composite.

Download daily high, low and close levels for the KOSPI Composite (^KS11), not the KOSPI 200 or its volatility index.
Compare the sample standard deviation of 20 close-to-close log returns with Parkinson’s estimator from the same 20 sessions’ high–low ranges. Annualize both on a 252-session convention.

Make every high and low equal to that day’s close, but alternate closes between 100 and 110. Predict each estimate before replaying your altered input.

Intraday ranges do not observe a jump between yesterday’s close and today’s open. Neither historical estimator is the option-implied VKOSPI, which refers to a different underlying, the KOSPI 200.

Theory
------
For each session, \(r_t=\log\!\left(\frac{P_t}{P_{t-1}}\right)\). The close-based estimate is \(100\sqrt{252}\,\operatorname{sd}(r)\). Twenty returns require twenty-one closes. Opposite intraday excursions can cancel by the close; a close-to-close measure cannot see them.

Parkinson’s diffusion model relates the expected squared log high/low ratio to 4 log(2) times the session variance. Average the squared log ranges before taking a square root. An overnight jump with no subsequent trading range contributes zero to this estimator but still changes the holder’s close-to-close return. Its efficiency argument assumes a continuously observed, driftless diffusion: holidays, discrete index marks and overnight news are reasons to compare the two estimates, not to declare the smaller one correct.
"""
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


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
