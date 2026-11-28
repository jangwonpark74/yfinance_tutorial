"""Build the return a next-open order could earn

SPY can show a positive adjusted close-to-close return while someone who buys at the open loses money. Which return should a daytime trading model learn?

Download ordinary and adjusted prices side by side. Select SPY by the named Ticker level, not by the position of a column.
Stand at one signal close. For the next observed session, separate the adjusted overnight move from the ordinary open-to-close move. Compound the two gross factors to recover the adjusted close-to-close return.

Find a pair of legs with different signs. Use the two ordinary execution prices to check what a one-share opening buyer would earn before fees.

An adjusted open is a comparison value, not a quoted fill. The opening buyer does not earn the preceding overnight move. Revised bars are not a point-in-time tape.

Theory
------
Use the same adjustment factor for both ends of the next daytime leg. Multiplying its
ordinary open by that day’s adjusted-close/ordinary-close ratio puts the open on the adjusted
scale. The adjusted overnight factor times ordinary close/open then cancels that intermediate
price and recovers the adjusted close-to-close factor. If yesterday closed at $100 and
tomorrow both opens and closes at $105 with no adjustment change, that is +500 bp for a
holder but 0 bp before fees for an opening buyer. The reconstructed adjusted open is not an
execution quote.
"""
import yfinance as yf

import holding_period as hp
import lab

CAPABILITY = ('yf.download + named Ticker level', 'Dated overnight and tradable-session labels', 3)


def fetch():
    raw = yf.download('SPY', start='2024-12-18', end='2025-01-09', interval='1d',
                      auto_adjust=False, group_by='column', multi_level_index=True,
                      threads=False, progress=False)
    return lab.dated(lab.check(raw).xs('SPY', axis=1, level='Ticker')[hp.PRICES])


def explore(frame):
    legs = hp.panel(frame)[['Trade date', 'Signal close USD', 'Open USD', 'Close USD',
                            'Adjusted overnight bp', 'Session bp', 'Next adjusted bp']].copy()
    overnight = 1 + legs['Adjusted overnight bp'] / 10000
    session = 1 + legs['Session bp'] / 10000
    legs['Rebuilt bp'] = 10000 * (overnight * session - 1)
    return legs.reset_index()


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
