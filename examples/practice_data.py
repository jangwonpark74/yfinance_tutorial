"""Original, deterministic classroom inputs. This module reads no files or services.

Symbol names are interface labels. Weekdays are a fictional session calendar.
Prices, statements, estimates, chains and events have no empirical calibration.
"""

from functools import lru_cache

import numpy as np
import pandas as pd

SCENARIO = "classroom-v1"
PROVIDER = "Original synthetic teaching data"


@lru_cache(maxsize=8)
def _bars(symbol):
    symbols = ("SPY", "QQQ", "IWM", "TLT", "GLD", "AAPL", "MSFT", "NVDA")
    dates = pd.bdate_range("2022-01-03", "2025-12-31")
    n = len(dates)
    common = np.random.default_rng(410).normal(0, 0.006, n)
    instrument = symbols.index(symbol)
    rng = np.random.default_rng(700 + instrument)
    gap = rng.normal(0, 0.005, n)
    intraday = common * (1 - 0.16 * instrument) + rng.normal(0, 0.009, n)
    close = (100 + 8 * instrument) * np.exp(np.cumsum(gap + intraday))
    opening = close / np.exp(intraday)
    high = np.maximum(opening, close) * (1 + rng.uniform(0.001, 0.009, n))
    low = np.minimum(opening, close) * (1 - rng.uniform(0.001, 0.009, n))
    return pd.DataFrame(
        {
            "Date": dates.strftime("%Y-%m-%d"),
            "Open": opening.round(2),
            "High": high.round(2),
            "Low": low.round(2),
            "Close": close.round(2),
            "Adj Close": close.round(2),
            "Volume": rng.integers(20_000, 150_000, n),
            "Ticker": symbol,
        }
    )


def _panel(*symbols):
    annual = pd.DataFrame({s: _bars(s).set_index("Date")["Adj Close"] for s in symbols})
    return annual.loc["2023-01-01":"2024-12-31"].rename_axis("Date").reset_index()


def _table(columns, *rows):
    return pd.DataFrame(rows, columns=columns.split("|"))


def _volatility_case(number):
    # Two fictional session calendars. The option marks are invented independently
    # of subsequent spot returns; do not calibrate a classroom exercise to the capture.
    dates = pd.bdate_range("2025-02-03", periods=60).strftime("%Y-%m-%d")
    t = np.arange(len(dates))
    us_open, kr_open = ~np.isin(t, [8, 9, 10]), ~np.isin(t, [5, 27])
    vix = np.round(18 + 3 * np.cos(t / 4), 2)
    vkospi = np.round(22 + 4 * np.sin(t / 6), 2)
    if number == 158:
        spx = np.round(1000 * np.exp(0.012 * np.sin(t / 5)), 2)
        frame = pd.DataFrame({"Date": dates, "^VIX": vix, "^GSPC": spx})[us_open]
    elif number == 159:
        close = 800 * np.exp(0.025 * np.sin(t / 2) - 0.06 * (t == 25))
        frame = pd.DataFrame(
            {"Date": dates, "High": close * 1.008, "Low": close * 0.995, "Close": close}
        )[kr_open].round(3)
    elif number == 160:
        sessions = pd.bdate_range(
            "2024-06-03", "2024-07-12", freq="C", holidays=["2024-06-06"]
        )
        labels = sessions.strftime("%Y-%m-%d")
        observations = pd.DataFrame(
            {
                "Date": labels,
                "VKOSPI": 20.0,
                "KOSPI 200": np.where(labels == "2024-06-04", 110.0, 100.0),
                "Record": "observation",
            }
        )
        calendar = pd.DataFrame(
            {"Date": labels, "VKOSPI": np.nan, "KOSPI 200": np.nan, "Record": "session"}
        )
        frame = pd.concat([observations, calendar], ignore_index=True)
    else:
        frame = pd.DataFrame(
            {
                "Date": dates,
                "VKOSPI": np.where(kr_open, vkospi, np.nan),
                "^VIX": np.where(us_open, vix, np.nan),
            }
        )[us_open | kr_open]
    return frame.reset_index(drop=True)


def _fundamentals(number):
    if number == 14:
        return _table(
            "Fiscal end|TotalRevenue|GrossProfit|OperatingIncome",
            ("2021-06-30", 100e9, 40e9, 25e9),
            ("2022-06-30", 120e9, 48e9, 24e9),
            ("2024-06-30", 150e9, 63e9, 33e9),
            ("2025-06-30", 160e9, 70e9, 40e9),
        )
    # Deliberately simple numbers for hand checks, with zero and absent denominators.
    fiscal = pd.DataFrame(
        {
            "Fiscal end": ["2021-06-30", "2022-06-30", "2023-06-30", "2024-06-30"],
            **{
                name: np.array(values) * 1e9
                for name, values in {
                    "TotalRevenue": [8, 10, 12, 15],
                    "GrossProfit": [4, 5, 6.6, 8.1],
                    "OperatingIncome": [1, 1.5, 2, 2.2],
                    "CurrentAssets": [5, 6, 6.2, 7],
                    "CurrentLiabilities": [2, 3, 4, 4],
                    "OperatingCashFlow": [2, 3, 2.6, 4],
                    "CapitalExpenditure": [-1, -1, -1.8, -2],
                    "FreeCashFlow": [1, 2, 0.8, 2],
                    "BasicAverageShares": [0.9, 0.9, 1, 1],
                    "DilutedAverageShares": [0.92, 0.95, 1.02, 1.04],
                    "NetIncome": [1, 1.5, 0, 2],
                    "CashDividendsPaid": [-0.4, -0.5, -0.5, -0.6],
                    "RepurchaseOfCapitalStock": [-0.2, -0.7, -0.6, -0.8],
                }.items()
            },
        }
    )
    fields = {
        13: ["TotalRevenue"],
        14: ["TotalRevenue", "GrossProfit", "OperatingIncome"],
        15: ["CurrentAssets", "CurrentLiabilities"],
        16: ["OperatingCashFlow", "CapitalExpenditure", "FreeCashFlow"],
        17: ["BasicAverageShares", "DilutedAverageShares"],
        18: ["NetIncome", "OperatingCashFlow"],
        103: ["FreeCashFlow", "CashDividendsPaid", "RepurchaseOfCapitalStock"],
    }
    return fiscal[["Fiscal end", *fields[number]]]


def _chain(number):
    rows = []
    for side in ("call", "put"):
        for i, strike in enumerate((95, 100, 105)):
            premium = (
                max(100 - strike, 0) if side == "call" else max(strike - 100, 0)
            ) + 2
            rows.append(
                [
                    strike,
                    0 if i == 2 else premium - 0.1,
                    premium + 0.1,
                    10 + i,
                    80 - i,
                    (
                        1e-5
                        if i == 0 and side == "call"
                        else 0.20 + 0.01 * i + 0.02 * (side == "put")
                    ),
                    side,
                    "2025-03-14",
                    100,
                ]
            )
    frame = _table(
        "strike|bid|ask|volume|openInterest|impliedVolatility|Side|Expiry|Spot", *rows
    )
    if number == 11:
        calls = frame.loc[frame.Side == "call"].copy()
        return calls.assign(contractSymbol="DEMO-C-" + calls.strike.astype(str))
    if number == 43:
        return _table(
            "Expiry|strike|Side|bid|ask|Bid available|Ask available|Decision time",
            (
                "2025-03-14",
                95,
                "call",
                6.9,
                7.1,
                "2025-03-07T18:14:55Z",
                "2025-03-07T18:14:58Z",
                "2025-03-07T18:15:00Z",
            ),
            (
                "2025-03-14",
                100,
                "call",
                1.9,
                2.1,
                "2025-03-07T18:13:58Z",
                "2025-03-07T18:14:58Z",
                "2025-03-07T18:15:00Z",
            ),
            (
                "2025-03-14",
                102,
                "call",
                1.4,
                1.5,
                "2025-03-07T18:14:40Z",
                "2025-03-07T18:14:58Z",
                "2025-03-07T18:15:00Z",
            ),
            (
                "2025-03-14",
                105,
                "call",
                0.9,
                1.1,
                "2025-03-07T18:14:59Z",
                "2025-03-07T18:15:02Z",
                "2025-03-07T18:15:00Z",
            ),
        )
    if number == 46:
        atm = frame.loc[frame.strike == 100]
        near = atm.assign(Days=7, Target=7)
        far = atm.assign(
            Days=28, Target=30, Expiry="2025-04-04", impliedVolatility=0.24
        )
        return pd.concat([near, far], ignore_index=True)
    return frame


def _snapshots(number):
    # Role labels in the calculation may name real APIs or symbols. All values here are invented.
    cases = {
        5: (
            "Measure|Current|12/31/2024|9/30/2024",
            ("Trailing P/E", 20, 18, 16),
            ("Forward P/E", 16, 15, 14),
        ),
        6: (
            "Symbol|name|market weight",
            ("DEMO-A.L", "Aster Works", 0.2),
            ("DEMO-B.L", "Birch Works", 0.12),
        ),
        7: (
            "symbol|shortName|exchange",
            ("DEMO-A", "Aster Works", "NYQ"),
            ("DEMO-B", "Birch Works", "NMS"),
        ),
        8: (
            "Date|start|end|Zone",
            (
                "2025-02-03",
                "2025-02-03T09:30:00-05:00",
                "2025-02-03T16:00:00-05:00",
                "America/New_York",
            ),
            (
                "2025-02-04",
                "2025-02-04T09:30:00-05:00",
                "2025-02-04T13:00:00-05:00",
                "America/New_York",
            ),
        ),
        9: ("Period|gaap|normalized", ("0q", 1.8, 2), ("+1q", 2.1, 2.05)),
        10: (
            "Ticker|Earnings Date|Ex-Dividend Date|Dividend Date",
            ("MSFT", "2025-02-12", "2025-02-20", "2025-03-04"),
            ("AMZN", "2025-03-03", None, None),
        ),
        19: (
            "Horizon|low|avg|high|numberOfAnalysts",
            ("0q", 3e9, 4e9, 5e9, 8),
            ("+1q", 5e9, 5e9, 5e9, 1),
            ("0y", 22e9, 22e9, 22e9, 4),
            ("+1y", 24e9, 30e9, 28e9, 6),
        ),
        20: (
            "Horizon|30daysAgo|7daysAgo|current",
            ("0q", 2.2, 2.1, 2.3),
            ("+1q", 2.4, 2.5, 2.4),
        ),
        21: ("Horizon|upLast30days|downLast30days", ("0q", 3, 1), ("+1q", 0, 0)),
        22: (
            "Quarter|epsActual|epsEstimate|Consensus observed|Consensus available|Decision time|Release time",
            (
                "2024-09-30",
                2,
                1.8,
                "2024-10-28T18:00:00Z",
                "2024-10-28T18:05:00Z",
                "2024-10-30T19:59:00Z",
                "2024-10-30T20:05:00Z",
            ),
            (
                "2024-09-30",
                2,
                2.1,
                "2024-10-30T19:50:00Z",
                "2024-10-30T20:06:00Z",
                "2024-10-30T19:59:00Z",
                "2024-10-30T20:05:00Z",
            ),
            (
                "2024-12-31",
                -0.2,
                -0.3,
                "2025-01-28T18:00:00Z",
                "2025-01-28T18:01:00Z",
                "2025-01-29T20:59:00Z",
                "2025-01-29T21:05:00Z",
            ),
            (
                "2025-03-31",
                2.5,
                2.4,
                "2025-04-30T19:50:00Z",
                "2025-04-30T20:06:00Z",
                "2025-04-30T19:59:00Z",
                "2025-04-30T20:05:00Z",
            ),
        ),
        23: (
            "period|strongBuy|buy|hold|sell|strongSell",
            ("0m", 2, 4, 3, 1, 0),
            ("-1m", 1, 3, 5, 1, 0),
        ),
        24: (
            "Snapshot date|Statistic|Target|Current",
            ("2025-02-03", "low", 100, 100),
            ("2025-02-03", "median", 120, 100),
            ("2025-02-03", "mean", 125, 100),
            ("2025-02-03", "high", 140, 100),
            ("2025-02-10", "median", 126, 110),
            ("2025-02-10", "low", 105, 110),
            ("2025-02-10", "mean", 130, 110),
            ("2025-02-10", "high", 140, 110),
        ),
        25: (
            "Asset class|Weight",
            ("stockPosition", 0.85),
            ("bondPosition", 0.10),
            ("cashPosition", 0.05),
        ),
        26: (
            "Ticker|Name|Holding Percent",
            ("DEMO-A", "Aster Works", 0.12),
            ("DEMO-B", "Birch Works", 0.05),
        ),
        27: ("Sector|SPY|QQQ", ("technology", 0.2, 0.4), ("industrials", 0.25, 0.1)),
        28: (
            "symbol|shortname|exchange|quoteType",
            ("DEMO.T", "Example Motors", "JPX", "EQUITY"),
            ("DEMO", "Example Motors ADR", "NYQ", "EQUITY"),
            ("DEMO-F", "Example Fund", "NYQ", "ETF"),
        ),
        29: (
            "Symbol|name|market weight",
            ("DEMO-A", "Aster Works", 0.4),
            ("DEMO-B", "Birch Works", 0.15),
        ),
        30: (
            "Symbol|SPY|QQQ",
            ("DEMO-A", 0.40, 0.20),
            ("DEMO-B", 0.10, 0.15),
            ("DEMO-C", 0.35, None),
            ("DEMO-D", None, 0.30),
        ),
    }
    return _table(*cases[number])


def _option_desk(number):
    # Invented two-sided markets; the down wing is intentionally wider than the up wing.
    sheet = _table(
        "strike|Side|bid|ask|impliedVolatility",
        (95, "put", 0.85, 1.05, 0.30),
        (98, "put", 1.60, 1.85, 0.26),
        (100, "put", 1.80, 2.0, 0.24),
        (100, "call", 1.90, 2.10, 0.20),
        (102, "call", 1.40, 1.50, 0.18),
        (104, "call", 0.70, 0.80, 0.17),
    )
    strikes = {162: (100,), 163: (100,), 164: (95, 98, 102, 104), 165: (98, 102)}[
        number
    ]
    sheet = (
        sheet[sheet.strike.isin(strikes)]
        .assign(
            Ticker="SPY",
            Spot=100.0,
            Expiry="2025-03-21",
            **{
                "Chain date": "2025-02-21",
                "Spot time UTC": "2025-02-21T18:15:00+00:00",
            },
        )
        .reset_index(drop=True)
    )
    if number != 162:
        return sheet
    # The recent ten returns are quieter than the preceding ten.
    moves = np.array([0.025, -0.025] * 5 + [0.005, -0.005] * 5)
    # Washington's Birthday was the only exchange closure in this fixed date range.
    sessions = pd.bdate_range(
        end="2025-02-20", periods=21, freq="C", holidays=["2025-02-17"]
    )
    closes = pd.DataFrame(
        {
            "Date": sessions.strftime("%Y-%m-%d"),
            "Close": (100 * np.exp(np.r_[0.0, moves.cumsum()])).round(4),
            "Side": "close",
            "Ticker": "SPY",
        }
    )
    return pd.concat([sheet, closes], ignore_index=True)


def practice_frame(number):
    """Make a fresh input so a learner can mutate one observation and replay it."""
    from lab_ids import original_id

    number = original_id(number)
    if number in (221, 222, 223):
        fields = "Article ID|Headline|Publisher|Published UTC|Link|Related tickers|Observed UTC"
        observed = "2025-03-07T22:00:00+00:00"

        def story(
            identity, headline, published, tickers="MSFT", publisher="Classroom wire"
        ):
            return (
                identity,
                headline,
                publisher,
                published,
                f"https://example.invalid/{identity}",
                tickers,
                observed,
            )

        stories = [
            story("demo-a", "Microsoft beats estimates", "2025-03-07T21:00:00Z"),
            story("demo-b", "Microsoft misses estimates", "2025-03-07T20:00:00Z"),
            story(
                "demo-c", "Microsoft beats but cuts forecast", "2025-03-07T19:00:00Z"
            ),
            story(
                "demo-d", "Microsoft does not beat estimates", "2025-03-07T18:00:00Z"
            ),
            story("demo-e", "Microsoft updates product", "2025-03-07T17:00:00Z"),
            story("demo-f", "Apple surges", "2025-03-07T16:00:00Z", "AAPL"),
            story("demo-g", "Microsoft plans expansion", None, None),
        ]
        if number == 223:
            stories.extend(
                [
                    story(
                        "demo-h",
                        "  MICROSOFT beats estimates ",
                        "2025-03-07T21:01:00Z",
                        publisher="Second wire",
                    ),
                    story("demo-i", "Microsoft shares gain", "2025-03-06T20:00:00Z"),
                ]
            )
        return _table(fields, *stories)
    if 201 <= number <= 220:
        return _panel("SPY", "TLT", "GLD")
    if 166 <= number <= 200:
        # Invented marks; labels and units mirror the Yahoo interface, not its values.
        t = np.arange(24)
        market = pd.DataFrame(
            {
                "Date": pd.bdate_range("2024-10-01", periods=len(t)).strftime(
                    "%Y-%m-%d"
                ),
                "^FVX": 4 + 0.25 * np.sin(t / 4),
                "^TNX": 4 + 0.40 * np.sin(t / 5),
                "^TYX": 4 + 0.18 * np.cos(t / 3),
                "SPY": 100 + 3 * np.sin(t / 2) - 12 * (t == 10),
                "IEF": 100 + np.cos(t / 3),
                "QQQ": 100 + 5 * np.sin(t / 2 + 0.3),
                "TLT": 100 - 2 * np.sin(t / 4),
            }
        ).round(4)
        if number <= 180:
            fields = ["^FVX", "^TNX", "^TYX"]
        elif number <= 190:
            fields = ["SPY", "IEF", "QQQ", "TLT"]
        elif number <= 195:
            fields = ["SPY"]
        else:
            fields = ["^FVX", "^TNX"] + (["SPY", "TLT"] if number >= 198 else [])
        return market[["Date", *fields]]
    if number == 151:
        # Deliberately different bases: the opening buyer can lose on an up adjusted day.
        return _table(
            "Date|Open|Close|Adj Close",
            ("2024-12-19", 98, 100, 90),
            ("2024-12-20", 104, 100, 100),
            ("2024-12-23", 97, 101, 101),
        )
    if number in (152, 153):
        return _bars("SPY")[["Date", "Open", "Close", "Adj Close"]].copy()
    if 154 <= number <= 157:
        return _panel("SPY", "TLT")
    if 158 <= number <= 161:
        return _volatility_case(number)
    if 162 <= number <= 165:
        return _option_desk(number)
    if 13 <= number <= 18 or number == 103:
        return _fundamentals(number)
    if number in {11, 43, 44, 45, 46}:
        return _chain(number)
    if 5 <= number <= 10 or 19 <= number <= 30:
        return _snapshots(number)
    if number in {101, 102}:
        rows = _table(
            "Ticker|Close|low|avg|high",
            ("MSFT", 100, 3, 4, 5),
            ("AAPL", 120, 4, 5, 6),
            ("GOOGL", 80, 2, 3, 4),
        )
        return rows.assign(
            Session="2024-12-30", Horizon="+1y", Basis="normalized USD"
        ).head(3 if number == 101 else 1)
    if number == 104:
        return _table(
            "Date|MSFT Open|MSFT Close|QQQ Open|QQQ Close|Event time|EPS Estimate|Reported EPS|"
            "Session close|Next scheduled session",
            (
                "2025-02-03",
                100,
                102,
                80,
                80,
                "2025-02-03T16:05:00-05:00",
                2,
                2.2,
                "2025-02-03T16:00:00-05:00",
                "2025-02-04",
            ),
            ("2025-02-04", 100, 103, 82, 81, None, None, None, None, None),
            (
                "2025-11-28",
                99,
                100,
                99,
                100,
                "2025-11-28T13:05:00-05:00",
                2,
                2.2,
                "2025-11-28T13:00:00-05:00",
                "2025-12-01",
            ),
            ("2025-12-01", 103, 102, 101, 102, None, None, None, None, None),
            ("2025-12-02", 111, 110, 102, 103, None, None, None, None, None),
        )
    if 112 <= number <= 150:
        groups = {
            "QQQ": {116, 121, 126, 130},
            "NVDA": {114, 123, 128, 134},
            "MSFT": {117, 120, 127, 131},
            "IWM": {115, 122, 129},
            "AAPL": {113, 119, 124, 133},
        }
        symbol = next((s for s, ids in groups.items() if number in ids), "SPY")
        return _bars(symbol).copy()
    if number == 55:
        dates = pd.bdate_range("2024-02-01", periods=31).strftime("%Y-%m-%d")
        shocks = {
            "SPY": [0.125, 0.0625, 0.0625],
            "QQQ": [0.0625, 0.0625, 0.0625],
            "TLT": [0, 0, 0],
            "GLD": [0.03125, 0.015625, 0],
        }
        return pd.DataFrame(
            {
                "Date": dates,
                **{
                    asset: 128
                    * np.cumprod(np.r_[1.0, 1 - np.asarray(moves), np.ones(27)])
                    for asset, moves in shocks.items()
                },
            }
        )
    if number == 57:
        return pd.DataFrame(
            {
                "Date": pd.bdate_range("2024-06-03", periods=6).strftime("%Y-%m-%d"),
                "SPY": [100, 90, 100, 100, 90, 95],
                "QQQ": [100, 90, 95, 100, 100, 100],
                "TLT": [100, 90, 91, 92, 93, 94],
                "GLD": [100, 100, 101, 101, 102, 102],
            }
        )
    if number == 70:
        benchmark = np.array([1.0, -1.0] * 4) / 64
        asset = np.r_[benchmark[:4], -benchmark[4:]]
        return pd.DataFrame(
            {
                "Date": pd.bdate_range("2024-06-03", periods=9).strftime("%Y-%m-%d"),
                "SPY": 100 * np.cumprod(np.r_[1.0, 1 + benchmark]),
                "QQQ": 100 * np.cumprod(np.r_[1.0, 1 + asset]),
            }
        )
    if number == 80:
        return _table(
            "Date|SPY|QQQ|TLT|GLD|Weight SPY|Weight QQQ|Weight TLT|Weight GLD",
            ("2024-06-03", 100, 100, 100, 100, 0.60, 0.10, 0.10, 0.00),
            ("2024-06-04", 90, 100, 100, 100, 0.10, 0.05, 0.10, 0.25),
            ("2024-06-05", 90, 80, 100, 100, 0.25, 0.25, 0.25, 0.25),
            ("2024-06-06", 90, 80, 100, 100, None, None, None, None),
        )
    if number == 65:
        # Same log-return multiset, different order. Deliberately extreme but fictional.
        isolated = np.array([0, 1, 0, 1, 0, 1, 0])
        clustered = np.array([0, 1, 1, 1, 0, 0, 0])
        return pd.DataFrame(
            {
                "Date": pd.bdate_range("2025-03-03", periods=8).strftime("%Y-%m-%d"),
                "Separate moves": 100 * 2.0 ** np.r_[0, isolated.cumsum()],
                "Adjacent moves": 100 * 2.0 ** np.r_[0, clustered.cumsum()],
                "Flat": 100.0,
            }
        )
    if number == 85:
        closes = [100] * 20 + [105, 103, 102, 101, 99, 99, 99, 99]
        return pd.DataFrame(
            {
                "Date": pd.bdate_range("2025-03-03", periods=len(closes)).strftime(
                    "%Y-%m-%d"
                ),
                "SPY": closes,
            }
        )
    if number == 86:
        direct = np.r_[np.zeros(62), 1]
        choppy = np.array([1, -1] * 31 + [1])
        return pd.DataFrame(
            {
                "Date": pd.bdate_range("2025-03-03", periods=64).strftime("%Y-%m-%d"),
                "Direct": 100 * 1.02 ** np.r_[0, direct.cumsum()],
                "Choppy": 100 * 1.02 ** np.r_[0, choppy.cumsum()],
                "Reversed choppy": 100 * 1.02 ** np.r_[0, -choppy.cumsum()],
            }
        )
    if 51 <= number <= 100 or 106 <= number <= 111:
        if number in {59, 61, 67, 83, 84, 85, 88, 89, 91, 92, 93, 94, 97, 99}:
            return _panel("SPY")
        if number in {69, 82}:
            return _panel("SPY", "QQQ")
        if number in {75, 78, 95, 96} or number >= 106:
            return _panel("SPY", "TLT")
        return _panel("SPY", "QQQ", "TLT", "GLD")

    bars = _bars("SPY").tail(65).reset_index(drop=True)
    if number == 1:
        return _table(
            "Date|Open|High|Low|Close|Volume",
            ("2025-03-03", 100, 106, 98, 102, 1000),
            ("2025-03-04", 102, 104, 99, 100, 1400),
        )
    if number == 2:
        return _table(
            "Date|Close|Adj Close|Dividends|Stock Splits",
            ("2025-03-18", 100, 98, 0, 0),
            ("2025-03-19", 98, 98, 2, 0),
            ("2025-03-20", 99, 99, None, 0),
            ("2025-03-21", 100, 100, 0, 2),
            ("2025-03-24", 101, 101, 0, 0),
        )
    if number in {3, 12}:
        panel = _panel("SPY", "QQQ", "IWM").tail(5).reset_index(drop=True)
        panel.loc[2, "QQQ"] = np.nan
        panel.loc[4, "IWM"] = np.nan
        return panel if number == 12 else panel.drop(columns="IWM")
    if number in {4, 47}:
        frame = bars[["Date", "Open", "High", "Low", "Close", "Volume"]].tail(20).copy()
        if number == 47:
            frame.iloc[-1, frame.columns.get_loc("High")] = 0
        return frame
    if number in {31, 32, 48}:
        dates = ["2025-03-03", "2025-03-04", "2025-03-05"]
        if number == 48:
            return pd.DataFrame(
                {
                    "Date": dates,
                    "SPY": [100, None, 102],
                    "069500.KS": [None, 5000, 5050],
                }
            )
        panel = pd.DataFrame(
            {
                "Date": dates,
                "005930.KS": [10000, 10100, 10200],
                "069500.KS": [5000, 5000, 5050],
                "KRW=X": [1000, 1010, 1020],
            }
        )
        return panel.drop(columns="KRW=X" if number == 31 else "069500.KS")
    if number == 33:
        return _table(
            "Date|Close|Stock Splits",
            ("2024-06-03", 50, 0),
            ("2024-06-04", 51, 2),
            ("2024-06-05", 50, 0),
        )
    if number == 34:
        return _table(
            "Bar start|High|Low|Close|Volume",
            ("2025-04-07T09:30:00-04:00", 11, 9, 10, 3),
            ("2025-04-07T09:45:00-04:00", 15, 13, 14, 1),
            ("2025-04-08T09:30:00-04:00", 10, 8, 9, 2),
        )
    if number == 35:
        return bars[["Date"]].assign(
            Dividends=np.where(np.arange(len(bars)) % 32 == 0, 0.5, 0)
        )
    panels = {
        36: ("SPY", "IWM"),
        40: ("SPY", "TLT", "GLD"),
        41: ("QQQ", "SPY"),
        50: ("SPY", "QQQ", "IWM", "TLT"),
    }
    if number in panels:
        return _panel(*panels[number]).tail(65).reset_index(drop=True)
    if number == 49:
        return _table(
            "Date|Volume|Session type",
            ("2025-03-03", 70, "regular"),
            ("2025-03-04", 110, "regular"),
            ("2025-03-05", 90, "regular"),
            ("2025-03-06", 100, "regular"),
            ("2025-03-07", 130, "regular"),
            ("2025-03-10", 30, "early close"),
            ("2025-03-11", 20, "partial"),
            ("2025-03-12", 200, "regular"),
            ("2025-03-13", 110, "regular"),
        )
    fields = {
        37: ["Adj Close"],
        38: ["Adj Close"],
        39: ["High", "Low", "Close"],
        42: ["Open", "Close"],
        105: ["High", "Low", "Close"],
    }
    return bars[["Date", *fields[number]]].tail(21 if number == 105 else 65).copy()
