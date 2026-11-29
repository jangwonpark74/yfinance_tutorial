r"""What move does a VIX quote imply for the S&P 500?

If VIX closes at 20, is the options market pricing a 20% fall over the next month? Translate the quote into a move size before giving it a direction.

Read the ordinary closes of the Cboe VIX (^VIX) and the S&P 500 price index (^GSPC) on their US session dates.
Convert the annualized volatility quote to a 30-calendar-day scale, then multiply by the index level to express that scale in SPX points.

Double the S&P 500 level but keep VIX fixed. Which of the two move columns doubles? What happens to either column if only the sign of tomorrow’s return changes?

The result is neither a price target nor a guaranteed trading range. These are closing index marks, not simultaneous executable option quotes or a return from owning VIX.

Theory
------
VIX summarizes the price of variance over the next 30 calendar days using S&P 500 index options across strikes. Its quotation is the square root of that implied annualized variance, in percent. It is not the trailing standard deviation of VIX itself or the implied volatility of one at-the-money option.

Variance scales with time in this conversion; standard deviation scales with its square root. For a hypothetical VIX of 20, the 30-day scale is \(20\%\sqrt{\frac{30}{365}}\approx5.734\%\). At an SPX level of 5,000 that corresponds to about 286.691 index points in either direction. This is a first-order move scale, not a claim that 68% of real-world outcomes will land inside those bounds. Option prices also reflect what investors pay to transfer risk.
"""
import numpy as np
import yfinance as yf

import lab
import volatility_input as vol

CAPABILITY = ('yf.download + calendar-time scaling', '30-day implied move in percent and SPX points', 3)


def fetch():
    bars = yf.download(['^VIX', '^GSPC'], start=vol.START, end=vol.END, auto_adjust=False,
                       progress=False, threads=False, group_by='column', ignore_tz=True)
    return vol.captured_window(lab.dated(lab.check(bars)['Close']), '^VIX', '^GSPC')


def explore(frame):
    quotes = vol.levels(frame, '^VIX', '^GSPC').rename(columns={'^VIX': 'VIX pts', '^GSPC': 'SPX pts'})
    quotes['30d move %'] = quotes['VIX pts'] * np.sqrt(30 / 365)
    quotes['SPX move pts'] = quotes['SPX pts'] * quotes['30d move %'] / 100
    return quotes.reset_index()


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
