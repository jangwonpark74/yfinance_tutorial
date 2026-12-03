"""Fixed summer-2024 market inputs for Labs 158–161; no requests on replay."""

import ast
import json
import re
from urllib.request import urlopen

import lab
import numpy as np
import pandas as pd

START, END = "2024-06-03", "2024-08-31"  # start inclusive, end exclusive
LAST_SESSION = "2024-08-30"  # both markets traded on both boundaries of this capture
KRED_URL = "https://kred.dev/en/series/KRVKOSPI"
NAVER_URL = (
    "https://api.finance.naver.com/siseJson.naver?symbol=KPI200&requestType=1"
    "&startTime=20240603&endTime=20240830&timeframe=day"
)  # inclusive


def levels(frame, *fields, allow_empty=()):
    """Order unique local dates; reject bad quotes, but never fill genuine gaps."""
    panel = lab.daily_panel(frame).loc[:, list(fields)].astype(float)
    required = [field for field in fields if field not in allow_empty]
    if not panel.columns.is_unique or panel[required].isna().all().any():
        raise ValueError(f"need distinct series with observations for {fields}")
    if not (panel.isna() | (np.isfinite(panel) & panel.gt(0))).all().all():
        raise ValueError("reported index levels must be finite and positive")
    return panel


def captured_window(frame, *fields):
    """A partial live response must not replace this fixed-window historical case."""
    panel = levels(frame, *fields).loc[START:LAST_SESSION]
    if (
        not {START, LAST_SESSION} <= set(panel.index)
        or panel.loc[[START, LAST_SESSION]].isna().any().any()
    ):
        raise ValueError(
            f"missing boundary quote for {fields}: need {START} through {LAST_SESSION}"
        )
    return panel.reset_index()


def read_kred(page):
    """Read only initialData belonging to KRED's named KRVKOSPI chart, not related series."""
    for payload in re.findall(
        r"<script>self\.__next_f\.push\((.*?)\)</script>", page, re.S
    ):
        if "initialData" not in payload or "KRVKOSPI" not in payload:
            continue
        chunk = json.loads(payload)[1]
        marker = re.search(r'\{\s*"info"\s*:\s*\{\s*"ticker"\s*:\s*"KRVKOSPI"', chunk)
        if marker:
            chart, _ = json.JSONDecoder().raw_decode(chunk[marker.start() :])
            if chart["info"]["unit"] != "%":
                raise ValueError(
                    "KRVKOSPI must be quoted in annualized volatility points"
                )
            rows = pd.DataFrame(chart["initialData"]).rename(
                columns={"date": "Date", "value": "VKOSPI"}
            )
            return levels(rows, "VKOSPI")["VKOSPI"].loc[START:LAST_SESSION]
    raise ValueError(
        "KRED did not supply the KRVKOSPI chart; no volatility proxy substituted"
    )


def vkospi():
    with urlopen(KRED_URL, timeout=15) as response:
        series = read_kred(response.read().decode("utf-8"))
    return captured_window(series.reset_index(), "VKOSPI").set_index("Date")["VKOSPI"]


def kospi200():
    # The Naver table uses single-quoted headers. Parse literals, not executable code.
    with urlopen(NAVER_URL, timeout=15) as response:
        header, *rows = ast.literal_eval(response.read().decode("utf-8").strip())
    table = pd.DataFrame(rows, columns=header)
    frame = pd.DataFrame(
        {
            "Date": pd.to_datetime(table["날짜"], format="%Y%m%d").dt.strftime(
                "%Y-%m-%d"
            ),
            "KOSPI 200": table["종가"],
        }
    )
    return captured_window(frame, "KOSPI 200").set_index("Date")["KOSPI 200"]
