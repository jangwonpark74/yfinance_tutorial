# Volatility desk: what was priced, what happened, and when did we know?

Start with [158 · Read a VIX quote](../lessons/158_vix_implied_move.html). By the end of this route you should be able to write a Seoul closing note with three different labels: **priced ahead**, **measured from the past**, and **known only later**. A volatility reading describes size, not the direction of the next return.

| Lab | What goes in | What you can report |
|---|---|---|
| [158 · Read VIX](../lessons/158_vix_implied_move.html) | US VIX (`^VIX`) and S&P 500 cash index (`^GSPC`) | A 30-calendar-day move scale in % and SPX index points |
| [159 · Measure KOSPI swings](../lessons/159_kospi_realized_range.html) | Broad KOSPI Composite (`^KS11`) highs, lows and closes | Two backward-looking 20-session estimates; neither is VKOSPI |
| [160 · Check VKOSPI](../lessons/160_vkospi_forward_variance.html) | KRED’s `KRVKOSPI` and Naver’s **KOSPI 200** cash closes (`KPI200`) | An origin quote versus the following 30 days of the **same underlying**, in squared volatility points |
| [161 · Align the closing marks](../lessons/161_vix_at_seoul_close.html) | Korean VKOSPI and US VIX, on their own local dates | Korean minus US volatility points, with the US observation date, age and a stale-data policy |

**Offline exercise:** from the checkout, run `.venv/bin/python examples/161_vix_at_seoul_close.py --csv output/seoul-volatility.csv`. Open the CSV next to Lab 158. In the student ZIP, use the same script after installing the environment; the dates and answers there are fictional. The equations and data-timing rules are the same in both editions.

## 1. A quote is not a price forecast

Cboe defines spot VIX from S&P 500 index options for a constant 30-day horizon.[1] If the quote is $v$ volatility points and the index is $S$ points, our first-order move scale in index points is $S(v/100)\sqrt{30/365}$. There is no minus sign built into that calculation. The number is neither an expected absolute return nor a guaranteed confidence interval. Multiplying it by a contract multiplier would answer a different question; the lab does not price an option.

## 2. An overnight jump separates the historical estimators

On the same 20 sessions compare $100\sqrt{252}\,s(r)$, with $r=\log(C_t/C_{t-1})$ and sample standard deviation $s$, to the annualized high–low estimator from Parkinson’s range method:[3]

$$
100\sqrt{\frac{252}{20\cdot4\log 2}\sum_{i=1}^{20}\log^2(H_i/L_i)}.
$$

**Predict before running:** If every session has a single traded level but closes alternate between 100 and 110, both the high and the low equal that day’s close. The range estimate must be zero. The close estimate is positive because a holder carried the overnight jumps. Reverse the experiment: give every day the same close and a wide high–low range. The two rankings reverse. This counterexample explains why a difference between the estimators is not an exact attribution to overnight risk.

## 3. Judge VKOSPI on its own underlying and horizon

KRED identifies `KRVKOSPI` as a republication of the published, annualized one-month KOSPI 200 option-implied measure, not a volatility estimate fitted to stock returns.[2] Naver identifies `KPI200` as the KOSPI 200 cash index.[4] Ryu’s study of the information content of this Korean volatility index is background, not validation of our particular sample or proxy.[5]

At origin $t$, record $v_t^2$. At $e=t+30$ calendar days, and **only then**, compute the daily-close proxy and the signed gap:

$$
RV_{t,e}=\frac{365}{30}\sum_{t<i\le e}[100\log(P_i/P_{i-1})]^2,\qquad G_t=v_t^2-RV_{t,e}.
$$

For the historical **June 3, 2024** origin, the quote was **16.690**. Through July 3, the 21 observed returns gave realized volatility of **12.911%** annualized. The subtraction is $278.556-166.704=+111.852$ squared points, not a return of 111.852%. [Inspect the captured input](../samples/160_vkospi_forward_variance.json) and compare the first result row in Lab 160. A weekend endpoint is not shifted to Friday or Monday. An observed missing interior close breaks the path; a date omitted by *both* vendors cannot be detected from these files alone. The synthetic tape supplies separate expected-session rows, so removing an interior observation without removing its session row withholds realized variance and the gap. A scheduled closure is not a missing close. If the exact 30-day expiry falls on a day absent from the supplied schedule, the result reports expiry not a scheduled session. If that session exists but its cash close is unavailable, the result reports missing expected expiry close. Both retain implied variance and withhold the realized comparison. A tape without an independent schedule cannot distinguish these two causes.

**Audit window overlap:** Run `.venv/bin/python examples/160_vkospi_forward_variance.py --overlap-audit`. The saved tape has 26 scored origins, but the same August 5, 2024 return appears in 11 of them. In the July 10 window it contributed 64.61% of realized variance. Neighboring scored windows share 18–21 daily returns. Selecting the earliest expiry whenever the next window shares no returns yields only two disjoint windows. Those two are not necessarily statistically independent, and the archive still uses an unverified observed-row calendar.

**Assessment:** Count scored and unscored origins separately and explain one exclusion. Successive 30-day windows overlap. Neither many positive gaps nor one large negative gap independently identifies the expected variance risk premium. Option-implied and physical expectations differ, and a daily-close proxy misses intraday fluctuations.

## 4. Reconstruct one Seoul closing note

Use the **August 5, 2024** row from the historical [Lab 161 tape](../samples/161_vix_at_seoul_close.json). VKOSPI was **45.860**. Friday, August 2 supplied the most recent US VIX close, **23.390**: the available spread was **+22.470 points** and the US mark was three calendar days old. Monday’s US close of **38.570** produces **+7.290** if joined by the printed date. That subtraction is correct arithmetic but wrong for a note written at the Seoul close. It uses information that arrived later.

**Submit:** the two source dates, the two levels, the signed difference and one sentence about what this comparison cannot tell you. If the US mark is over four calendar days old, keep its date and level in the audit record but withhold the difference. A blank is a defensible result. For a live desk, use actual timestamped dissemination and an exchange calendar rather than assuming later-retrieved daily history was available in real time.

**Audit the expected prior session.** Python callers can pass an independent US calendar as `explore(tape, expected_us_sessions=calendar_dates)`, using ISO session dates. If the calendar says a newer US session had already closed but its VIX mark is absent, the replay retains the older source date and value for diagnosis but withholds the gap. On a US holiday no newer close was scheduled, so the earlier mark can still pair if it passes the staleness rule. This covers missing sessions, not the time a mark became available.

## Data scope

The checkout’s personal research samples span June 3–August 30, 2024; `--live` requests that same historical window, not this morning’s market. Yahoo/yfinance supplies `^VIX`, `^GSPC` and `^KS11`. The Korean pair uses two explicitly named non-Yahoo sources: KRED for the volatility mark and Naver for the cash index. The [input helper](../examples/volatility_input.py) will fail on an unavailable required series or a changed chart schema rather than silently substituting another instrument. The saved date is a retrieval timestamp, not a point-in-time release record. The student ZIP contains only original synthetic data, not these market captures. The upstream data terms remain applicable.

## Sources

[1] https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf — Cboe, Volatility Index Methodology: Cboe Volatility Index
[2] https://kred.dev/en/series/KRVKOSPI — KRED, South Korea KOSPI 200 Volatility Index (KRVKOSPI)
[3] https://doi.org/10.1086/296071 — Michael Parkinson (1980), The Extreme Value Method for Estimating the Variance of the Rate of Return
[4] https://m.stock.naver.com/domestic/index/KPI200/total — Naver Finance, KOSPI 200 price index (KPI200)
[5] https://doi.org/10.2753/REE1540-496X48S202 — Doojin Ryu (2012), Implied Volatility Index of KOSPI200: Information Contents and Properties
