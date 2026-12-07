# Financial review of the yfinance labs

For each lesson, inspect the named output, then try the countercheck before drawing a conclusion. The evidence below is the **first output row** from each saved replay, not a selected success. A dash means unknown, not zero. The capture time records retrieval, not when a fact first became public.

**What changed:** Weekly session counts now survive a missing close; suspect option IVs remain visible but are excluded from comparisons; path and volatility estimates require enough observations; simulated accounts distinguish making money from merely losing less than a benchmark. See the [enhancement plan](plans/financial-lab-enhancements.md) for regression cases and research still needed.

**Independent replay review:** Reversing the input file must not reverse a return; a missing intraday bar is not zero volume; a numeric ID is not an analyst rating. See the [review findings and reproducible challenges](plans/financial-lab-enhancements.md#independent-review-of-the-161-lab-edition). Try the [worked missing-price experiment](../student_edition/workbook.html#input-experiment) without modifying the reference.

**Limits of the review:** Recomputing these outputs checks the examples, not the vendor. Revised adjusted prices, current analyst snapshots and bar-based simulated fills are not independent evidence of a tradable edge.

## Market data and timing

### Price bars, return bases and corporate actions

#### 01. Inspect a daily OHLCV bar

What does one row of ETF history actually tell you?

**Saved evidence:** `Range USD` = **31.540** (row 1 of 5; captured 2026-11-27T15:10:47+00:00). [Lesson](../lessons/01_first_bars.html) · [Calculation](../examples/01_first_bars.py)

**Financial cross-check:** Recalculate high minus low, then compare close minus open. A wide range with an unchanged close is consistent with substantial intraday risk and no price gain for an opening buyer.

**Limit:** An in-progress session can change. The range is not a return, and volume is not a dollar amount.

#### 02. Reconcile price, dividends and adjusted returns

Why can two close-to-close returns for the same ETF disagree?

**Saved evidence:** `Adj Close change %` = **—** (row 1 of 6; captured 2026-11-27T15:10:48+00:00). [Lesson](../lessons/02_prices_and_dividends.html) · [Calculation](../examples/02_prices_and_dividends.py)

**Financial cross-check:** On an ex-dividend row, add the ordinary price return and cash contribution before comparing with the adjusted return. Explain why an unknown action leaves only the price comparison, not a confirmed zero distribution.

**Limit:** Close with auto_adjust=False is Yahoo’s ordinary close, not proof of as-traded, point-in-time prices. The reconstruction assumes consistent per-share units and excludes split or unknown-action rows. Adj Close history can be revised.

#### 03. Align multi-ticker returns without bridging gaps

If Monday’s adjusted close is $100 and Tuesday’s is $105, the one-session
return is 5%. If Tuesday’s price is missing, what can you say about Tuesday’s
return or Wednesday’s?

**Saved evidence:** `SPY change %` = **—** (row 1 of 5; captured 2026-11-27T15:10:49+00:00). [Lesson](../lessons/03_batch_returns.html) · [Calculation](../examples/03_batch_returns.py)

**Financial cross-check:** Remove one QQQ close but keep SPY intact. The missing quote should interrupt QQQ returns on both adjoining intervals without changing SPY. Do not use yesterday’s carried price as evidence of zero risk.

**Limit:** A blank return is unknown, not 0%. Do not remove incomplete dates before
calculating returns.

#### 04. Aggregate daily OHLCV into weekly bars

How would you summarize several trading sessions without losing the high or low?

**Saved evidence:** `Sessions` = **2** (row 1 of 5; captured 2026-11-27T15:10:50+00:00). [Lesson](../lessons/04_weekly_bars.html) · [Calculation](../examples/04_weekly_bars.py)

**Financial cross-check:** Reconcile session count to the dated input, not to the number of available closes or to five weekdays. An observed session with an unknown close can still contribute valid volume.

**Limit:** Week ending is a bucket label, not necessarily a trading date. Boundary weeks and holiday weeks may have fewer than five observations.

#### 05. Check split adjustments in price history

How does Yahoo represent NVIDIA’s split in June 2024?

**Saved evidence:** `Split recorded` = **False** (row 1 of 5; captured 2026-11-27T15:23:00+00:00). [Lesson](../lessons/05_split_events.html) · [Calculation](../examples/05_split_events.py)

**Financial cross-check:** Compare the supplied close move with the intentionally wrong double adjustment on the split row. Verify share basis independently; a large or small observed price move does not prove the basis.

**Limit:** Yahoo ordinary closes can already reflect splits. The absence of an event inside a narrow window does not establish as-traded share units.

#### 06. Keep missing dividends visible in a cash ledger

How many cash distributions did SPY record in each calendar quarter?

**Saved evidence:** `Cash / share USD` = **1.696** (row 1 of 4; captured 2026-11-27T15:23:02+00:00). [Lesson](../lessons/06_cash_distributions.html) · [Calculation](../examples/06_cash_distributions.py)

**Financial cross-check:** Compare quarter-end ex-dates with the separate cash-payment dates a spending budget needs. Try replacing a zero with a blank, then with a negative amount. Each withholds the quarterly total without erasing known positive events; the field counts distinguish the two cases.

**Limit:** Yahoo’s historical dividend event date is generally the ex-date, not the cash payment date. Missing trading bars can hide events.

#### 07. Rebase adjusted price series to a common start

How did SPY and IWM evolve from the first date both had a valid adjusted close?

**Saved evidence:** `SPY index` = **100.000** (row 1 of 23; captured 2026-11-27T15:23:03+00:00). [Lesson](../lessons/07_common_base.html) · [Calculation](../examples/07_common_base.py)

**Financial cross-check:** Re-anchor both funds on the same later observation. Moving the anchor can reverse a relative-performance headline without changing a single subsequent daily return.

**Limit:** A rebased price path is not a portfolio simulation. The chosen base date materially affects the comparison.

#### 08. Decompose a close-to-close return into two legs

How does an opening gap combine with the open-to-close move?

**Saved evidence:** `Compounded %` = **-1.962** (row 1 of 6; captured 2026-11-27T15:24:27+00:00). [Lesson](../lessons/08_overnight_session.html) · [Calculation](../examples/08_overnight_session.py)

**Financial cross-check:** Check the two dates before calling an opening gap overnight. Multiplying its growth factor by the session factor recovers the move between the observed closes, even across an omitted bar. Only the session leg belongs to the opening buyer.

**Limit:** The close-to-open leg is an overnight return only if the two bars are consecutive trading sessions. Calendar days reveal the span, not whether an exchange holiday or an omitted bar explains it. These price moves exclude dividends, spreads and execution costs. A daily open is a mark, not evidence of an executable fill.

### Exchange-local trading hours

#### 09. Read exchange-local regular session hours

When does the regular session begin and end in the exchange’s own timezone?

**Saved evidence:** `Regular hours` = **6.500** (row 1 of 5; captured 2026-11-27T15:11:40+00:00). [Lesson](../lessons/09_exchange_sessions.html) · [Calculation](../examples/09_exchange_sessions.py)

**Financial cross-check:** Compare a shortened day with a normal session using local trading times. Daily share volume can fall even when activity per open hour is unchanged.

**Limit:** Do not hard-code New York offsets: daylight saving rules and shortened sessions matter. Provider hours are not an authoritative holiday calendar.

### Identifiers, currencies and market calendars

#### 10. Search for a security without assuming identity

Which search hit denotes the listing you actually meant?

**Saved evidence:** `Equity candidate` = **True** (row 1 of 5; captured 2026-11-27T15:22:54+00:00). [Lesson](../lessons/10_symbol_search.html) · [Calculation](../examples/10_symbol_search.py)

**Financial cross-check:** Confirm exchange, currency and share class for the chosen result. A local share and a depositary receipt can describe the same business but represent different units and trading hours.

**Limit:** A ranked search hit is not proof of identity, liquidity, market-data coverage or historical listing continuity.

#### 11. Read Korean stock and ETF bars in KRW

How do you retain leading zeros, the .KS suffix and KRW units in a report?

**Saved evidence:** `Close KRW` = **—** (row 1 of 10; captured 2026-11-27T15:22:58+00:00). [Lesson](../lessons/11_korean_listings.html) · [Calculation](../examples/11_korean_listings.py)

**Financial cross-check:** Inspect a Korean listing on a day for which it lacks a close. An overseas market’s quote on that date cannot fill it, and two differently priced share classes are not ranked by cheapness.

**Limit:** These are KRW price levels for two known listings, not USD returns. Suffixes and share classes are meaningful.

#### 12. Translate a KRW equity mark with a dated FX quote

When USD/KRW rises, what happens to the USD value of a fixed KRW stock price?

**Saved evidence:** `Indicative USD` = **146.060** (row 1 of 8; captured 2026-11-27T15:22:59+00:00). [Lesson](../lessons/12_fx_translation.html) · [Calculation](../examples/12_fx_translation.py)

**Financial cross-check:** Hold the won share price fixed and weaken the won. The translated dollar price must fall. The Korea close and FX fixing need separate timestamps before claiming a hedge could be executed at that rate.

**Limit:** The equity and FX daily closes are not simultaneous. This translation is illustrative, not an executable FX hedge.

#### 13. Estimate a volume-weighted price from intraday bars

If 100 shares trade around $10 and 300 around $20, what price best represents all 400 shares? The volume-weighted answer is $17.50, not $15.

**Saved evidence:** `VWAP proxy` = **712.837** (row 1 of 10; captured 2026-11-27T15:23:01+00:00). [Lesson](../lessons/13_intraday_vwap.html) · [Calculation](../examples/13_intraday_vwap.py)

**Financial cross-check:** On one session, replace the highest-volume bar’s typical price with its high or low and inspect the effect. A proxy based on bar summaries cannot establish the price an actual order would have received.

**Limit:** This estimates VWAP (volume-weighted average price) from bars, not individual trades. The latest bar is not necessarily the last bar of the session.

#### 14. Expose missing dates in a cross-market join

Which US and Korean prices actually coexist on the same date label?

**Saved evidence:** `Coverage` = **paired date** (row 1 of 7; captured 2026-11-27T15:24:35+00:00). [Lesson](../lessons/14_calendar_alignment.html) · [Calculation](../examples/14_calendar_alignment.py)

**Financial cross-check:** Separate matching date labels from simultaneously tradable prices. A US close on the same date may still be future information for a decision at the Korean close.

**Limit:** An absent quote may mean a holiday or a provider gap. Equal local date labels do not imply simultaneous closing times. A past close is not yet usable if the input record has not arrived.

### Bar quality and prior-only inputs

#### 15. Reject malformed OHLCV bars before analysis

Which daily rows should be investigated before computing returns?

**Saved evidence:** `Audit` = **OK** (row 1 of 5; captured 2026-11-27T15:24:34+00:00). [Lesson](../lessons/15_bar_audit.html) · [Calculation](../examples/15_bar_audit.py)

**Financial cross-check:** Verify that a quarantined price bar blocks moves on both sides of its date. A volume-only issue is distinct. This observed-date audit cannot detect an exchange session wholly absent from the feed.

**Limit:** By default the audit checks only dates in the response. Use an independent session calendar to find wholly missing rows. Plausible but incorrect prices can still pass.

#### 16. Compare volume with a prior-only baseline

Was today’s volume unusual compared with the preceding five comparable observations?

**Saved evidence:** `Volume multiple` = **1.481** (row 1 of 6; captured 2026-11-27T15:24:36+00:00). [Lesson](../lessons/16_lagged_volume.html) · [Calculation](../examples/16_lagged_volume.py)

**Financial cross-check:** Compare today against the prior five observations without including the spike itself. When session types are supplied, verify that early closes and partial snapshots affect neither the benchmark nor the result.

**Limit:** A partial session and an early close mechanically reduce volume. The final volume is not available at the start of the session.

### Auditable watchlists and scorecards

#### 17. Export a price watchlist with missing symbols

Can you build a small price report without concealing a stale or absent ticker?

**Saved evidence:** `Status` = **at panel end** (row 1 of 3; captured 2026-11-27T15:11:45+00:00). [Lesson](../lessons/17_watchlist.html) · [Calculation](../examples/17_watchlist.py)

**Financial cross-check:** Compare the ticker’s last date with the panel end. Then compare that panel end with the decision date: an entire stale panel can still give every available ticker a matching date.

**Limit:** At panel end means aligned within this response, not guaranteed current by an exchange calendar. Price change excludes cash distributions and is not a trading recommendation.

#### 18. Build an ETF scorecard with a coverage gate

Can you export comparative risk and return without hiding incomplete price histories?

**Saved evidence:** `Excess vs SPY pp` = **0.000** (row 1 of 4; captured 2026-11-27T15:24:38+00:00). [Lesson](../lessons/18_research_scorecard.html) · [Calculation](../examples/18_research_scorecard.py)

**Financial cross-check:** Check both legs’ coverage for excess return and tracking error. Two funds with the same endpoint return can have very different active risk, which measures the dispersion of daily return differences.

**Limit:** Panel coverage is not an exchange-calendar audit. Volatility is annualized using 252 observations; adjusted-price changes are descriptive, not simulated or executable portfolio returns.

## Companies, funds and research

### Valuations, sectors and screens

#### 19. Interpret current and historical P/E snapshots

How does today’s trailing P/E compare with the values shown for earlier quarters?

**Saved evidence:** `Forward P/E` = **24.038** (row 1 of 3; captured 2026-11-27T15:10:51+00:00). [Lesson](../lessons/19_valuations.html) · [Calculation](../examples/19_valuations.py)

**Financial cross-check:** Hold price fixed and lower expected earnings. The forward multiple rises without the investor earning anything. Check that both earnings denominators are positive and on comparable accounting bases before comparing them.

**Limit:** Quarter-end labels are not publication timestamps. A table retrieved today is not a point-in-time backtest input.

#### 20. Scope a provider sector to a region

Which companies does Yahoo list in its UK technology sector view?

**Saved evidence:** `Market weight %` = **23.281** (row 1 of 8; captured 2026-11-27T15:10:52+00:00). [Lesson](../lessons/20_regional_sector.html) · [Calculation](../examples/20_regional_sector.py)

**Financial cross-check:** Identify the provider’s sector and region before naming a leader. A large weight in this slice does not imply a large share of the global industry, its revenues or its profits.

**Limit:** A region-scoped sector listing is a current provider view, not a historical membership file or a list of portfolio weights.

#### 21. Filter a dividend-paying stock screen

How do you ask Yahoo for five matching stocks instead of downloading hundreds?

**Saved evidence:** `Symbol` = **ZWS** (row 1 of 5; captured 2026-11-27T15:11:39+00:00). [Lesson](../lessons/21_dividend_screen.html) · [Calculation](../examples/21_dividend_screen.py)

**Financial cross-check:** The returned five are a screen, not a ranking by yield. For an income decision, obtain cash dividends, price and payment history; do not infer the missing inputs from order or ticker alone.

**Limit:** A trailing payment is not a promise of a future dividend. A missing response is not evidence that no companies pay dividends.

### EPS basis and event calendars

#### 22. Match GAAP and normalized EPS estimates

How different are GAAP and normalized analyst estimates at the same reported horizon?

**Saved evidence:** `Normalized minus GAAP` = **0.096** (row 1 of 4; captured 2026-11-27T15:11:41+00:00). [Lesson](../lessons/22_eps_basis.html) · [Calculation](../examples/22_eps_basis.py)

**Financial cross-check:** Reconcile both earnings numbers to the same company, currency and fiscal horizon. The adjustment gap is not earnings growth and is not itself evidence of recurring cash earnings.

**Limit:** These are changing analyst estimates, not reported earnings. Missing coverage is not zero EPS; do not fill either estimate with zero.

#### 23. Inspect the completeness of a watchlist calendar

Can you see which calendar fields Yahoo supplied for each requested ticker?

**Saved evidence:** `Date fields supplied` = **3** (row 1 of 2; captured 2026-11-27T15:11:42+00:00). [Lesson](../lessons/23_watchlist_events.html) · [Calculation](../examples/23_watchlist_events.py)

**Financial cross-check:** Count populated fields, not the dates printed within each field. A reported earnings window has different timing risk from a confirmed release; an ex-date has different cash implications from payday.

**Limit:** Calendars are vendor estimates and can move. Repeated parallel metadata fetches can trigger rate limits; work with short lists.

### Financial statements and cash conversion

#### 24. Compare fiscal-year revenue on matching periods

How fast did Microsoft’s reported annual sales grow?

**Saved evidence:** `YoY %` = **—** (row 1 of 4; captured 2026-11-27T15:21:45+00:00). [Lesson](../lessons/24_revenue_growth.html) · [Calculation](../examples/24_revenue_growth.py)

**Financial cross-check:** Verify the displayed prior fiscal end and positive growth base. Inspect the filing periods before comparing 52/53-week years or changes in fiscal dates; a nearby observation is not an automatic substitute.

**Limit:** Fiscal year-end is not the filing date. These historical figures may incorporate restatements.

#### 25. Bridge gross and operating profit margins

How much of a sales dollar remains after production costs and operating expenses?

**Saved evidence:** `Gap pp` = **27.147** (row 1 of 4; captured 2026-11-27T15:21:46+00:00). [Lesson](../lessons/25_profit_margins.html) · [Calculation](../examples/25_profit_margins.py)

**Financial cross-check:** Translate the gross-to-operating gap into cents per sales dollar. Reconcile the annual dollar change with both effects when both margins are available. Remove one revenue figure: the effects should disappear, but the reported income difference should remain. Missing fiscal years do not become a two-year annual bridge.

**Limit:** A margin bridge is descriptive. Different business mixes and accounting policies complicate comparisons.

#### 26. Reconcile working capital and the current ratio

Can a company show growing working capital while its current ratio falls?

**Saved evidence:** `Current ratio` = **—** (row 1 of 5; captured 2026-11-27T15:21:47+00:00). [Lesson](../lessons/26_liquidity.html) · [Calculation](../examples/26_liquidity.py)

**Financial cross-check:** Reconcile the dollar change to the two signed balance-sheet effects. The current ratio can fall even when working capital rises; neither metric shows when receivables arrive or bills come due.

**Limit:** This is a balance-sheet snapshot, not a cash-flow forecast or a guarantee that assets can be sold quickly.

#### 27. Rebuild free cash flow from signed capex

Does operating cash flow plus signed capital expenditure reproduce Yahoo’s FCF line?

**Saved evidence:** `Difference USD bn` = **—** (row 1 of 5; captured 2026-11-27T15:21:48+00:00). [Lesson](../lessons/27_free_cash_flow.html) · [Calculation](../examples/27_free_cash_flow.py)

**Financial cross-check:** Check the cash-flow arithmetic and the capex convention separately. A positive capex value can agree with the reported FCF, but numerical agreement does not validate the sign or economic definition.

**Limit:** FCF definitions vary. A mismatch is a reason to inspect the statement; do not silently force the difference to zero.

#### 28. Compare basic and diluted weighted-average shares

How many additional weighted-average shares enter diluted EPS?

**Saved evidence:** `Increment %` = **0.349** (row 1 of 4; captured 2026-11-27T15:21:49+00:00). [Lesson](../lessons/28_share_dilution.html) · [Calculation](../examples/28_share_dilution.py)

**Financial cross-check:** Compare the share-count increment with the fixed-earnings EPS reduction. Different denominators produce different percentages; neither measures how much the company actually issued by year-end.

**Limit:** Weighted-average shares are not period-end shares outstanding. Potentially anti-dilutive instruments may be excluded.

#### 29. Compare operating cash flow with earnings

How much operating cash did Microsoft report for each dollar of net income?

**Saved evidence:** `Cash / earnings` = **—** (row 1 of 5; captured 2026-11-27T15:21:51+00:00). [Lesson](../lessons/29_cash_conversion.html) · [Calculation](../examples/29_cash_conversion.py)

**Financial cross-check:** Compare the size of the dollar gap with the earnings base. A very small positive earnings value can make the multiple extreme; a loss still permits a dollar gap but not a positive-earnings conversion ratio.

**Limit:** A large ratio can reflect temporary working-capital movements. It is not proof of earnings quality.

### Analyst estimates and revisions

#### 30. Measure sales-estimate dispersion and coverage

How wide is the analyst sales range relative to the consensus?

**Saved evidence:** `Range / avg %` = **2.364** (row 1 of 4; captured 2026-11-27T15:21:52+00:00). [Lesson](../lessons/30_sales_estimates.html) · [Calculation](../examples/30_sales_estimates.py)

**Financial cross-check:** Distinguish a zero range with several reported contributors from a blank range with only one. A high–low range is not a probability interval; the endpoints are estimates, not quantiles.

**Limit:** High minus low is not a confidence interval. The contributor set can differ across horizons.

#### 31. Compare EPS estimate snapshots for one horizon

Did the current GAAP EPS estimate move up or down from its 30-day snapshot?

**Saved evidence:** `30-day EPS change` = **0.020** (row 1 of 4; captured 2026-11-27T15:21:53+00:00). [Lesson](../lessons/31_eps_vintages.html) · [Calculation](../examples/31_eps_vintages.py)

**Financial cross-check:** Compare a fixed fiscal horizon across vintages. Preserve changes in currency per share, especially near zero; retrospective vintage fields do not recreate a timestamped investable feed.

**Limit:** An estimate labelled “30 days ago” describes what the source reports at collection time. It does not prove which estimate a researcher could see on that earlier date.

#### 32. Measure the breadth of EPS revisions

Are upward or downward revisions more numerous?

**Saved evidence:** `Net breadth %` = **26.316** (row 1 of 4; captured 2026-11-27T15:21:54+00:00). [Lesson](../lessons/32_revision_breadth.html) · [Calculation](../examples/32_revision_breadth.py)

**Financial cross-check:** Read upward and downward counts together with total activity. One upward revision and no cuts gives maximum breadth but little breadth of evidence; zero activity does not mean balanced opinions.

**Limit:** Counts capture direction, not revision size. Do not add the overlapping 7-day and 30-day windows or treat differences between successive snapshots as new revisions.

#### 33. Check a reported earnings surprise against its basis

By how much did reported GAAP EPS differ from its estimate?

**Saved evidence:** `Surprise %` = **34.076** (row 1 of 4; captured 2026-11-27T15:21:55+00:00). [Lesson](../lessons/33_earnings_surprises.html) · [Calculation](../examples/33_earnings_surprises.py)

**Financial cross-check:** In the synthetic archive, check when each consensus became available, not just when it was observed. Look for a withheld surprise when the only forecast arrived late. Separately, a smaller-than-forecast loss can still be an earnings beat.

**Limit:** The quarter label is not the release timestamp. Live and saved Yahoo rows lack a verified pre-release consensus timestamp. Even with an archive, the actual EPS is an outcome known after the decision, not an input to a strategy.

#### 34. Convert recommendation counts into proportions

What share of published recommendations are buys or strong buys?

**Saved evidence:** `Buy share %` = **94.828** (row 1 of 4; captured 2026-11-27T15:21:56+00:00). [Lesson](../lessons/34_rating_mix.html) · [Calculation](../examples/34_rating_mix.py)

**Financial cross-check:** Compare the buy numerator and total coverage between snapshots. A buy share can rise because non-buy analysts disappear, without any analyst upgrading the company.

**Limit:** These are snapshots of a changing analyst population; a change in the mix does not identify a particular upgrade.

#### 35. Compare analyst targets to one price mark

How far are high, median and low targets from the same quoted price?

**Saved evidence:** `Distance %` = **-10.370** (row 1 of 4; captured 2026-11-27T15:21:57+00:00). [Lesson](../lessons/35_target_range.html) · [Calculation](../examples/35_target_range.py)

**Financial cross-check:** Recompute the distance from a common quote. For two dated snapshots, reconcile the quote and target effects before calling a lower distance a downgrade. These are price-only scenarios, not expected returns.

**Limit:** Target distance is not an expected return or a probability. A changing summary may reflect contributor changes rather than revisions by the same analysts; the live response is not a vintage archive.

### Fund holdings and overlap

#### 36. Read a fund’s disclosed asset allocation

How much of SPY is reported as equities, cash or other assets?

**Saved evidence:** `Weight %` = **99.940** (row 1 of 6; captured 2026-11-27T15:22:51+00:00). [Lesson](../lessons/36_asset_mix.html) · [Calculation](../examples/36_asset_mix.py)

**Financial cross-check:** Sum the reported allocations without rescaling them. If the total is not exactly 100%, check rounding, unreported categories and the reporting date before assigning the residual to cash.

**Limit:** Keep reported zero distinct from unknown. The provider’s values need not add to 100%; do not assume the remaining weight is cash.

#### 37. Measure concentration without rescaling top holdings

How much of QQQ is accounted for by its first three disclosed positions?

**Saved evidence:** `Cumulative %` = **8.159** (row 1 of 10; captured 2026-11-27T15:22:52+00:00). [Lesson](../lessons/37_holdings_concentration.html) · [Calculation](../examples/37_holdings_concentration.py)

**Financial cross-check:** Keep top-holding weights relative to the whole fund. Renormalizing the disclosed list to 100% would make a partial report appear to describe all the shareholder’s exposure.

**Limit:** Only a published subset is visible. Do not treat this list as the fund’s complete portfolio. An unavailable weight can change the ranking even when other weights are valid.

#### 38. Compare sector tilts across two fund snapshots

Where does QQQ have more or less sector exposure than SPY?

**Saved evidence:** `Tilt pp` = **19.780** (row 1 of 11; captured 2026-11-27T15:22:53+00:00). [Lesson](../lessons/38_sector_tilts.html) · [Calculation](../examples/38_sector_tilts.py)

**Financial cross-check:** A positive QQQ-minus-SPY tilt is active exposure in percentage points. To attribute a performance difference you also need sector returns, timing and within-sector holdings.

**Limit:** Two funds can report their weights on different dates. A difference in sector weights compares allocations; it does not tell you how much that sector contributed to either fund’s return.

#### 39. Interpret weights in an industry peer list

How do the largest disclosed semiconductor peers compare in a US-region query?

**Saved evidence:** `Leader = 1` = **1.000** (row 1 of 8; captured 2026-11-27T15:22:56+00:00). [Lesson](../lessons/39_industry_peers.html) · [Calculation](../examples/39_industry_peers.py)

**Financial cross-check:** Divide by the largest disclosed industry weight to check relative size. A leader score of one is a normalization, not 100% economic market share or a valuation recommendation.

**Limit:** The region parameter scopes the request; it does not verify each firm’s domicile. This is a current industry classification, not index membership. Relative-to-leader ratios are not portfolio weights. An unknown weight anywhere in the returned set can invalidate its ranking.

#### 40. Bound fund overlap from incomplete holdings

What shared weight can you document for SPY and QQQ, and how much more might the undisclosed holdings add?

**Saved evidence:** `Cumulative overlap %` = **7.701** (row 1 of 7; captured 2026-11-27T15:22:57+00:00). [Lesson](../lessons/40_fund_overlap.html) · [Calculation](../examples/40_fund_overlap.py)

**Financial cross-check:** Sum the smaller weights to get documented overlap. Then ask how much remaining fund weight can match names shown by only one fund. A conditional upper bound is not a forecast of total overlap.

**Limit:** These bounds are conditional on exact whole-fund weights for the same date and comparable identifiers in fully invested, long-only portfolios. The provider snapshot does not establish those conditions.

### Equity thesis and paper ticket

#### 41. Compare MSFT valuation with two peers

A note calls Microsoft expensive. Does that still hold when you compare what one dollar of next-year earnings costs at Microsoft, Apple and Alphabet?

**Saved evidence:** `Premium %` = **-21.449** (row 1 of 3; captured 2026-11-27T16:06:44+00:00). [Lesson](../lessons/41_peer_valuation.html) · [Calculation](../examples/41_peer_valuation.py)

**Financial cross-check:** Change one of the two comparison companies, keeping Microsoft’s earnings and price unchanged. Its measured premium can change because of the comparator, not because its business became more expensive.

**Limit:** This is a three-company comparison, not a sector percentile or a Seeking Alpha grade. Fiscal year ends differ, and a premium can reflect growth, margins or risk rather than mispricing.

#### 42. Write MSFT price scenarios with explicit EPS assumptions

Separate two ways a valuation thesis can fail: earnings disappoint, or investors pay less for each dollar of earnings.

**Saved evidence:** `Break-even EPS USD` = **24.496** (row 1 of 3; captured 2026-11-27T16:06:46+00:00). [Lesson](../lessons/42_price_scenarios.html) · [Calculation](../examples/42_price_scenarios.py)

**Financial cross-check:** Divide the observed price by the assumed multiple. Ask whether that required earnings figure is plausible before calling a scenario cheap; the price gap is not a probability-weighted expected return.

**Limit:** The multiples are teaching assumptions, not analyst targets. The cases have no assigned probabilities or holding period; price gaps exclude dividends and costs and are not expected returns.

#### 43. Test whether cash flow covers payouts and repurchases

An income thesis can survive a cut to buybacks. Which payout actually puts pressure on cash left after investment?

**Saved evidence:** `Cash left USD bn` = **18.271** (row 1 of 4; captured 2026-11-27T16:06:47+00:00). [Lesson](../lessons/43_payout_funding.html) · [Calculation](../examples/43_payout_funding.py)

**Financial cross-check:** Distinguish cash remaining after dividends from cash after both dividends and repurchases. A negative residual can be financed with borrowing or existing cash; it is not proof a dividend was missed.

**Limit:** A negative cushion means these two uses exceeded that year's free cash flow, not insolvency or a dividend cut. Cash reserves, borrowing, stock issuance and other uses of cash are outside this bridge.

#### 44. Align an earnings release with the next opening gap

Before holding MSFT through earnings, compare what it reported with how its shares actually opened relative to QQQ.

**Saved evidence:** `Relative gap pp` = **2.984** (row 1 of 4; captured 2026-11-27T16:06:59+00:00). [Lesson](../lessons/44_earnings_reaction.html) · [Calculation](../examples/44_earnings_reaction.py)

**Financial cross-check:** Verify the release time and compare the stock’s opening gap with QQQ on the same interval. A beat followed by a relative decline is possible; the comparison cannot separate guidance, market news and prior expectations.

**Limit:** These are retrospective associations. Without explicit calendar fields, the fixed 16:00 screen misses earlier after-close releases on shortened sessions, and the next observed row can skip an omitted session. Supplied dates are checked for consistency, not verified against an exchange calendar. Verify the release timestamp independently. QQQ contains MSFT, and subtracting its gap does not isolate the effect of earnings.

#### 45. Size a paper order against cash and gap risk

If MSFT clears its recent high next session, what size fits a hypothetical cash account, and what happens if it gaps through the stop?

**Saved evidence:** `Net P/L USD` = **-39.120** (row 1 of 3; captured 2026-11-27T16:07:00+00:00). [Lesson](../lessons/45_paper_trade_ticket.html) · [Calculation](../examples/45_paper_trade_ticket.py)

**Financial cross-check:** Compare the planned stop fill with the lower gap exit using the same shares. A cash limit prevents borrowing at entry; a stop does not put a floor under the exit price or guarantee the planned loss budget.

**Limit:** This is a conditional next-session worksheet, not an order or a backtest. Levels assume no intervening split. The trigger may never trade, the stop is not guaranteed, and the gap scenario is not a worst-case bound.

## Returns, uncertainty and risk

### Volatility, drawdown and dependence

#### 46. Estimate annualized volatility from full return windows

How different are the recent 10- and 20-observation volatility estimates for SPY?

**Saved evidence:** `20-day vol %` = **23.453** (row 1 of 6; captured 2026-11-27T15:24:22+00:00). [Lesson](../lessons/46_realized_volatility.html) · [Calculation](../examples/46_realized_volatility.py)

**Financial cross-check:** Compare ten- and twenty-return windows around the same shock. Volatility can jump after a rally; its square-root-of-time annualization is a convention, not a forecast of a one-year loss.

**Limit:** Annualization assumes a trading-day convention and stable return variance; it is not a forecast or option-implied volatility.

#### 47. Measure peak-to-trough drawdown along a price path

How far below its earlier high did QQQ trade inside this sample?

**Saved evidence:** `Drawdown %` = **-19.905** (row 1 of 6; captured 2026-11-27T15:24:23+00:00). [Lesson](../lessons/47_drawdown.html) · [Calculation](../examples/47_drawdown.py)

**Financial cross-check:** Locate the prior peak as well as the trough. Two rows near the bottom may belong to one episode; the six deepest dates are not six independent crashes.

**Limit:** The default window has no knowledge of preceding peaks. This is sample drawdown, not lifetime maximum drawdown.

#### 48. Include overnight gaps in true range

What does true range capture that high minus low misses?

**Saved evidence:** `True range` = **24.250** (row 1 of 6; captured 2026-11-27T15:24:24+00:00). [Lesson](../lessons/48_true_range.html) · [Calculation](../examples/48_true_range.py)

**Financial cross-check:** Construct a narrow trading day following a large opening gap. Its true range should exceed its high–low range. The trailing mean is a price-unit measure; normalize before comparing very different share prices.

**Limit:** This is a simple 14-session average in price units, not Wilder’s smoothed ATR. Price jumps around corporate actions need investigation.

#### 49. Report correlations with paired sample counts

How closely did stock, Treasury and gold ETF daily returns move together?

**Saved evidence:** `Paired returns` = **64** (row 1 of 3; captured 2026-11-27T15:24:25+00:00). [Lesson](../lessons/49_return_correlation.html) · [Calculation](../examples/49_return_correlation.py)

**Financial cross-check:** Compare pair counts before comparing correlations. Different pairs can use different sessions, and pairwise estimates on different rows need not form a valid portfolio covariance matrix.

**Limit:** Correlation of price levels is not return correlation. Different pairwise samples may not produce a consistent portfolio covariance matrix.

#### 50. Estimate benchmark beta on aligned returns

How large was QQQ’s historical response to a one-unit move in SPY?

**Saved evidence:** `QQQ beta vs SPY` = **1.485** (row 1 of 1; captured 2026-11-27T15:24:26+00:00). [Lesson](../lessons/50_benchmark_beta.html) · [Calculation](../examples/50_benchmark_beta.py)

**Financial cross-check:** A beta above one measures sensitivity, not a guaranteed amplified return. Inspect benchmark variance and dates; a flat or nearly flat market window cannot support a reliable hedge ratio.

**Limit:** This is a short-window regression slope of raw returns, not a CAPM estimate with a risk-free rate, and not guaranteed future exposure.

### Compounding, tails and path risk

#### 51. Reconcile simple and log compounded returns

Why can log returns be added across time but simple returns cannot?

**Saved evidence:** `Compounded %` = **58.243** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/51_log_compounding.html) · [Calculation](../examples/51_log_compounding.py)

**Financial cross-check:** Use the ratio of the final to the initial adjusted price as an independent check. Adding two offsetting percentage changes does not generally recover the change in a dollar of wealth.

**Limit:** All three columns use the same observations; the sum of simple returns is not a portfolio growth rate.

#### 52. Quantify arithmetic versus compounded growth

How much does dispersion reduce the constant daily rate equivalent to the observed path?

**Saved evidence:** `Gap bp` = **0.326** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/52_growth_drag.html) · [Calculation](../examples/52_growth_drag.py)

**Financial cross-check:** Compare a steady path with an alternating path of equal arithmetic mean. Test whether the second-order estimate still matches the exact compounded gap when daily moves are large.

**Limit:** This gap describes observed variability; it is not a separate cost to subtract from realized wealth.

#### 53. Weight winning and losing payoffs into expectancy

Can an asset have many winning days but a small average return?

**Saved evidence:** `Loss contribution bp` = **-26.179** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/53_payoff_expectancy.html) · [Calculation](../examples/53_payoff_expectancy.py)

**Financial cross-check:** Add the signed contributions to recover the unconditional mean. Compare the hit rate with its break-even threshold only on a matched nonflat basis; large losses can offset many wins.

**Limit:** These are contributions per observed day, not average gains conditional on a win.

#### 54. Measure downside deviation against a zero hurdle

What changes when only shortfalls below zero count as risk?

**Saved evidence:** `Downside %` = **8.556** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/54_downside_deviation.html) · [Calculation](../examples/54_downside_deviation.py)

**Financial cross-check:** Keep all sessions in each shortfall denominator. Changing the hurdle requires changing both the excess-return numerator and shortfall denominator, not filtering to losing days.

**Limit:** Both Sortino ratios use a 252-observation convention. The positive hurdle is a fixed classroom assumption, not a cash-rate series.

#### 55. Distinguish empirical VaR from tail-average loss

Where does the loss tail begin, and how severe were the days beyond it?

**Saved evidence:** `Tail days` = **26** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/55_tail_losses.html) · [Calculation](../examples/55_tail_losses.py)

**Financial cross-check:** Compare whole days admitted by the interpolated threshold with the exact 5% tail mass. They need not match, especially at a tie. Neither result supplies more observations just because a weight is fractional.

**Limit:** Historical tail estimates are sensitive to the window, quantile convention and scarcity of extremes.

#### 56. Find the worst overlapping five-session return

How does an observed multi-session loss differ from a worst single day?

**Saved evidence:** `Five-day end` = **2024-08-07** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/56_multiday_loss.html) · [Calculation](../examples/56_multiday_loss.py)

**Financial cross-check:** Reconstruct the compounded return from the reported endpoints. A rolling stress window can straddle two disjoint blocks, and overlapping bad windows need not be separate crises.

**Limit:** Adjacent five-day windows overlap. Do not count them as independent stress events.

#### 57. Count open and completed underwater spells

How long did each asset remain underwater without touching its high again?

**Saved evidence:** `Current spell` = **16** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/57_underwater_duration.html) · [Calculation](../examples/57_underwater_duration.py)

**Financial cross-check:** Compare the current observed age with the longest completed recovery. An open spell can be the longest seen without telling you how long recovery will take. Read depth and duration separately.

**Limit:** Counts use observed sessions, not calendar days. Peaks before the sample are unknown.

#### 58. Measure persistent drawdowns with the Ulcer Index

Can two assets with similar worst losses differ in how much time they spend near the bottom?

**Saved evidence:** `Ulcer index %` = **2.669** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/58_ulcer_index.html) · [Calculation](../examples/58_ulcer_index.py)

**Financial cross-check:** Multiply underwater-only RMS depth by the square root of the fraction of observed marks underwater. This separates depth and persistence; an always-at-peak path has index zero and no conditional depth.

**Limit:** Depths are positive magnitudes and use peaks seen within this sample only.

#### 59. Inspect serial dependence in signs and magnitudes

Do the direction and size of past SPY moves show the same serial pattern?

**Saved evidence:** `Pairs` = **500** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/59_serial_dependence.html) · [Calculation](../examples/59_serial_dependence.py)

**Financial cross-check:** Use identical pairs at each lag to distinguish signed moves from magnitude persistence. Selecting the largest coefficient after scanning lags is not an independently tested signal.

**Limit:** Scanning many lags increases the chance of finding an apparently interesting coefficient.

#### 60. Compare variance scaling across disjoint blocks

Does multi-day log-return variance scale in proportion to the horizon?

**Saved evidence:** `Complete blocks` = **100** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/60_variance_ratio.html) · [Calculation](../examples/60_variance_ratio.py)

**Financial cross-check:** Recompute both variances on each anchor’s own complete dates. Contrast the anchors without choosing one after seeing the ratios; a ratio near one does not establish independence.

**Limit:** This is a descriptive non-overlapping variance ratio, not a heteroskedasticity-robust hypothesis test.

### Risk forecasts and backtests

#### 61. Forecast tomorrow’s variance with a lagged EWMA

How does an exponentially decaying variance forecast respond to a large move?

**Saved evidence:** `Forecast daily %` = **0.691** (row 1 of 20; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/61_ewma_forecast.html) · [Calculation](../examples/61_ewma_forecast.py)

**Financial cross-check:** Check both forecasts against their last input date. The shock updates the next observed forecast at two different speeds; neither forecast for the shock date can use it.

**Limit:** The uncentered recursion assumes negligible daily mean. The seed and chosen decay affect early estimates.

#### 62. Score EWMA risk forecasts against a simple baseline

Does giving recent moves more weight improve tomorrow's variance forecast, or does it merely explain yesterday's turbulence?

**Saved evidence:** `Paired difference` = **-0.002** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/62_vol_clustering.html) · [Calculation](../examples/62_vol_clustering.py)

**Financial cross-check:** Start with the count of common scored dates. Subtract expanding-history loss from EWMA loss and check the five-session block interval against zero. Magnitude correlation alone cannot tell which forecast scored better.

**Limit:** Squared daily return is a noisy observation of the conditional second moment, not observed latent volatility. The score compares two risk forecasts on this history; it says nothing about trade direction, profits or a universally best decay.

#### 63. Contrast MAD scale with conventional volatility

How much does the risk estimate depend on extreme returns?

**Saved evidence:** `MAD vol %` = **11.271** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/63_robust_scale.html) · [Calculation](../examples/63_robust_scale.py)

**Financial cross-check:** Replace one return without changing the observation count. The robust estimate can stay unchanged while measured sample volatility jumps; neither result makes the hypothetical loss irrelevant.

**Limit:** A robust estimate describes central dispersion and can understate the size of genuine tail exposures.

#### 64. Split squared-return variation into up and down

What share of squared movement came from down days?

**Saved evidence:** `Down share %` = **44.031** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/64_partial_variance.html) · [Calculation](../examples/64_partial_variance.py)

**Financial cross-check:** Compare down-day frequency with its squared-movement share. Use the conditional RMS moves and frequencies to reconstruct the two contributions about zero.

**Limit:** Uses daily observations around zero; it is not intraday realized semivariance.

#### 65. Compare realized and bipower variation at daily frequency

How much of the sampled variation is not matched by adjacent absolute moves?

**Saved evidence:** `Positive gap share %` = **7.919** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/65_bipower_proxy.html) · [Calculation](../examples/65_bipower_proxy.py)

**Financial cross-check:** Inspect the neighbors of large moves. Reordering does not change the quadratic sum but can change the bipower estimate. A zero floored gap is not evidence of no jumps.

**Limit:** Daily closes are coarse observations. The positive gap is illustrative, not a statistically identified jump fraction.

#### 66. Estimate mean-return precision with HAC errors

How does allowing short-lag dependence change the standard error of the daily mean?

**Saved evidence:** `HAC SE bp` = **3.509** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/66_hac_precision.html) · [Calculation](../examples/66_hac_precision.py)

**Financial cross-check:** Compare zero, five and ten lags on identical returns. Check the highest-lag pair count before interpreting the change in uncertainty about the mean.

**Limit:** Both nonzero bandwidths are illustrative. HAC addresses certain dependence, not regime change or selection bias.

#### 67. Bootstrap mean returns in dependent blocks

How precisely does one dependent history estimate SPY’s mean return?

**Saved evidence:** `Block` = **1** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/67_block_bootstrap.html) · [Calculation](../examples/67_block_bootstrap.py)

**Financial cross-check:** Compare interval width and complete-block counts. A longer block preserves more neighbors but may leave too little history; a narrow interval is not a forecast range for individual returns.

**Limit:** Circular wrapping joins the end to the beginning. The interval assumes the window is informative about a stable process.

#### 68. Count joint lower-tail exceedances

Which ETFs also had weak days when SPY was in its own lower tail?

**Saved evidence:** `SPY tail days` = **51** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/68_tail_dependence.html) · [Calculation](../examples/68_tail_dependence.py)

**Financial cross-check:** Distinguish joint frequency among all days, frequency conditional on SPY’s tail, and expected overlap under independence. Count cutoff ties in the observed base rate; do not treat a large lift as a formal test.

**Limit:** Finite-threshold co-exceedance is not the limiting copula tail-dependence coefficient.

#### 69. Estimate beta separately on up and down days

Does QQQ have the same fitted market sensitivity on both sides of zero?

**Saved evidence:** `Pairs` = **212** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/69_downside_beta.html) · [Calculation](../examples/69_downside_beta.py)

**Financial cross-check:** Reconcile up, down and flat counts to the all-days fit. Compare beta against the ratio of mean returns, then check the pair count and benchmark dispersion before inferring an asymmetry.

**Limit:** This is conditional descriptive exposure, not a hedge you could select using tomorrow’s return sign.

#### 70. Freeze a hedge ratio and check later residual risk

Does a hedge fitted in an earlier period still reduce day-to-day dispersion?

**Saved evidence:** `Residual vol %` = **7.211** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/70_hedge_validation.html) · [Calculation](../examples/70_hedge_validation.py)

**Financial cross-check:** Compare the frozen hedge ratio with the observed holdout beta. A nonzero residual beta means benchmark exposure remains. Negative variance removed means the hedge made dispersion worse; neither result includes financing.

**Limit:** The diagnostic omits financing, borrowing constraints, trading costs and basis risk.

#### 71. Count rolling historical VaR breaches

How often did losses exceed a threshold actually available before the day began?

**Saved evidence:** `Forecasts` = **375** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/71_var_exceptions.html) · [Calculation](../examples/71_var_exceptions.py)

**Financial cross-check:** Compare overall coverage with the rate after a prior breach and the rate after a nonbreach. A plausible overall rate can hide streaks; check the pair counts before interpreting either rate.

**Limit:** Adjacent-transition rates are descriptive, not a test of independence or loss severity. Missing calendar sessions cannot be inferred from the price panel.

### Portfolio tail-risk desk

#### 72. Attribute portfolio expected shortfall by holding

A bond fund has losses of its own. Does it add to or absorb losses on the days a 60% SPY / 40% TLT portfolio suffers most?

**Saved evidence:** `Component ES pp` = **0.676** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/72_tail_contributions.html) · [Calculation](../examples/72_tail_contributions.py)

**Financial cross-check:** Sum both unrounded components, not the repeated portfolio total. If a bond gains on all portfolio tail dates its contribution must be negative, even when the bond has losing dates of its own.

**Limit:** These are fixed one-session exposures before costs, not the drifted weights of a buy-and-hold account. A short window leaves only a few observations in the tail; it cannot represent every possible crisis.

#### 73. Forecast portfolio tails with volatility filtering

At the close, how would the portfolio’s next-session loss limit change if old shocks were expressed in today’s risk units?

**Saved evidence:** `Filtered ES %` = **1.615** (row 1 of 252; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/73_filtered_tail.html) · [Calculation](../examples/73_filtered_tail.py)

**Financial cross-check:** Multiply an old shock by forecast volatility divided by its own prior volatility. Changing only the next close must change its realized loss but neither forecast for that close.

**Limit:** This filter changes the scale of past portfolio shocks, not their supply. It does not invent an unprecedented crash or model changing stock–bond dependence separately. The realized loss is not an input to its own forecast.

#### 74. Diagnose clustering in risk-limit exceptions

When losses have a continuous distribution, a calibrated 95% loss limit is exceeded about once in twenty sessions. Does a breach make another more likely the next session?

**Saved evidence:** `Hits` = **13** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/74_breach_clusters.html) · [Calculation](../examples/74_breach_clusters.py)

**Financial cross-check:** Add the four transition cells: there should be one fewer transition than evaluated sessions. Equal hit counts survive shuffling the dates; the hit-after-hit rate generally does not.

**Limit:** A single year contains few breaches. An unavailable transition probability is not zero. These are likelihood diagnostics, not regulatory pass marks; neither uses the size of a loss beyond the limit.

#### 75. Score paired VaR and expected-shortfall forecasts

Two models can call exactly the same breaches yet disagree about the losses beyond the limit. How can a risk desk compare both promises on the same sessions?

**Saved evidence:** `Mean difference` = **0.069** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/75_joint_tail_score.html) · [Calculation](../examples/75_joint_tail_score.py)

**Financial cross-check:** Subtract raw from filtered before resampling dates. Identical forecasts must have a zero difference and zero-width interval; changing both series from percent to decimals must not change their difference.

**Limit:** The score is not a return and the interval is not a probability of future victory. Resampling the observed score differences assumes enough stability across blocks; it neither refits the models nor creates an unseen crisis.

### VIX, VKOSPI and realized risk

#### 76. Translate VIX into a 30-day move scale

If VIX closes at 20, is the options market pricing a 20% fall over the next month? Translate the quote into a move size before giving it a direction.

**Saved evidence:** `30d move %` = **3.759** (row 1 of 63; captured 2026-11-27T23:31:40+00:00). [Lesson](../lessons/76_vix_implied_move.html) · [Calculation](../examples/76_vix_implied_move.py)

**Financial cross-check:** Keep VIX fixed and halve SPX. The implied percentage size stays fixed and the point size halves; neither column predicts the sign of the move.

**Limit:** The result is neither a price target nor a guaranteed trading range. These are closing index marks, not simultaneous executable option quotes or a return from owning VIX.

#### 77. Compare KOSPI closes with intraday range risk

Could a Korean equity index have a flat intraday range every day and still expose an overnight holder to risk? Compare two backward-looking measures on the broad KOSPI Composite.

**Saved evidence:** `Close minus range pp` = **3.911** (row 1 of 43; captured 2026-11-27T23:31:41+00:00). [Lesson](../lessons/77_kospi_realized_range.html) · [Calculation](../examples/77_kospi_realized_range.py)

**Financial cross-check:** Imagine every session trades at just one level, but that level jumps overnight. The high–low estimator is zero even though the close-to-close estimate need not be.

**Limit:** Intraday ranges do not observe a jump between yesterday’s close and today’s open. Neither historical estimator is the option-implied VKOSPI, which refers to a different underlying, the KOSPI 200.

#### 78. Test VKOSPI against later KOSPI 200 variance

Keep the VKOSPI quote at its original date. How does the variance priced by Korean index options compare with the squared KOSPI 200 returns observed over the following 30 calendar days?

**Saved evidence:** `Variance gap pt²` = **111.852** (row 1 of 63; captured 2026-11-27T23:31:42+00:00). [Lesson](../lessons/78_vkospi_forward_variance.html) · [Calculation](../examples/78_vkospi_forward_variance.py)

**Financial cross-check:** Subtract realized variance, not realized volatility, from the squared origin quote. Deleting an expected interior close withholds the realized leg in the student tape; a scheduled closure does not. A blank gap is not a perfect forecast.

**Limit:** An ex-post implied-minus-realized variance gap is neither a directly tradable profit nor proof of a variance risk premium. Daily closes miss intraday variation; adjacent origins usually share most of their future returns. When no calendar records are supplied, session coverage is unverified even for scored origins.

#### 79. Align VIX observations to a Seoul closing cutoff

Two screens show VIX and VKOSPI on the same calendar date. Which US closing mark could a researcher in Seoul actually have compared with the Korean volatility index that afternoon?

**Saved evidence:** `Gap pts` = **—** (row 1 of 63; captured 2026-11-27T23:31:43+00:00). [Lesson](../lessons/79_vix_at_seoul_close.html) · [Calculation](../examples/79_vix_at_seoul_close.py)

**Financial cross-check:** Look up the US close date before subtracting. If replacing the same-date US VIX changes the gap already reported for Seoul, future information has leaked in.

**Limit:** This compares two option-implied levels on different equity baskets and at different times. The difference is not a hedge ratio, arbitrage spread or proof that one market causes the other to move.

## Portfolio design and holdout

### Portfolio return and covariance inputs

#### 80. Turn adjusted ETF closes into weighted returns

If stocks rise and bonds fall on the same day, what happens to a dollar split between them?

**Saved evidence:** `Portfolio %` = **0.985** (row 1 of 501; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/80_weighted_returns.html) · [Calculation](../examples/80_weighted_returns.py)

**Financial cross-check:** Rescaling every price of one ETF leaves all its percentage changes unchanged.

**Limit:** These are hypothetical daily rebalanced returns before fees. Adjusted closes are not executable prices; do not add dividends a second time.

#### 81. Compare arithmetic and compounded return inputs

Is the return investors compounded the same number that goes into a mean–variance objective?

**Saved evidence:** `Arithmetic %` = **23.916** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/81_mean_vs_growth.html) · [Calculation](../examples/81_mean_vs_growth.py)

**Financial cross-check:** Two opposite percentage moves average to zero but leave wealth below its initial level.

**Limit:** Annualized estimates describe this sample, not a promised next-year return. The 252-session convention is not an exact calendar CAGR.

#### 82. Expand a portfolio variance into six terms

Where does portfolio risk come from when three individual volatilities do not add up?

**Saved evidence:** `Variance term %²` = **41.079** (row 1 of 6; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/82_covariance_bridge.html) · [Calculation](../examples/82_covariance_bridge.py)

**Financial cross-check:** Reconcile the sum to 252 times the daily sample variance of the weighted return, using percent returns on both sides.

**Limit:** A negative covariance term offsets variance; it is not a negative standalone variance or a guaranteed hedge.

#### 83. Hold marginal risk fixed and change correlation

What would disappear if all three funds moved in lockstep?

**Saved evidence:** `Vol %` = **9.668** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/83_correlation_worlds.html) · [Calculation](../examples/83_correlation_worlds.py)

**Financial cross-check:** Under perfect positive correlation, calculate volatility by weighting individual standard deviations directly.

**Limit:** Zero and perfect correlations are scenarios. Neither is a forecast inferred from the latest close.

### Weights, covariance and risk budgets

#### 84. Track buy-and-hold portfolio weight drift

Why does an initially equal allocation stop being equal without a trade?

**Saved evidence:** `Drift pp` = **1.898** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/84_weight_drift.html) · [Calculation](../examples/84_weight_drift.py)

**Financial cross-check:** Subtract each portfolio’s own starting weight to isolate drift. Comparing end weights across portfolios also reflects the different beginning allocations, not just asset moves.

**Limit:** Treats adjusted prices as reinvested wealth proxies. No taxes, flows or execution costs.

#### 85. Compare constant mix with unbalanced holdings

Do two equal-weight portfolios stay equivalent if only one rebalances?

**Saved evidence:** `Constant mix` = **100.000** (row 1 of 25; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/85_rebalance_paths.html) · [Calculation](../examples/85_rebalance_paths.py)

**Financial cross-check:** Add the cumulative allocation and compounding effects to recover the wealth gap per 100 starting units. Any gross advantage must still pay for the extra trading.

**Limit:** Daily rebalancing is frictionless in this comparison. Any difference is path-dependent, not a guaranteed rebalancing premium.

#### 86. Allocate inverse-volatility weights as a benchmark

How does inverse volatility redistribute a fixed capital budget?

**Saved evidence:** `Inverse vol %` = **29.430** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/86_inverse_vol_weights.html) · [Calculation](../examples/86_inverse_vol_weights.py)

**Financial cross-check:** Compare inverse-vol capital weights with actual risk shares under the same covariance. Equal weight times standalone volatility is not an equal risk contribution when correlation patterns differ.

**Limit:** Full-window calibration is retrospective. The weights are not an out-of-sample performance result.

#### 87. Reconcile Euler risk contributions to total volatility

Which equal-dollar sleeves account for the most portfolio risk?

**Saved evidence:** `Risk share %` = **24.445** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/87_euler_risk.html) · [Calculation](../examples/87_euler_risk.py)

**Financial cross-check:** Sum the components to recover total volatility. Compare the existing risk share with the exact volatility change from a one-point weight increase funded by reducing the other sleeves.

**Limit:** Risk shares depend on the estimated covariance and may change sharply in a crisis.

#### 88. Compare diversification ratios across weight choices

How much smaller is portfolio volatility than the weighted sum of standalone risks?

**Saved evidence:** `Diversification ratio` = **1.000** (row 1 of 5; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/88_diversification_ratio.html) · [Calculation](../examples/88_diversification_ratio.py)

**Financial cross-check:** Hold weights and standalone volatilities fixed. Check that setting correlation to +1 removes the diversification benefit without changing either single-asset endpoint.

**Limit:** A higher diversification ratio does not imply higher expected return or smaller maximum drawdown.

#### 89. Shrink a noisy covariance estimate

How does shrinking correlations toward zero affect numerical conditioning?

**Saved evidence:** `Condition number` = **31.953** (row 1 of 5; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/89_covariance_shrinkage.html) · [Calculation](../examples/89_covariance_shrinkage.py)

**Financial cross-check:** Compare the original and shrunk matrices, then compare later risk for the two frozen synthetic allocations. The better-conditioned fit has higher volatility in one fictional path and lower volatility in the other.

**Limit:** A better condition number is numerical evidence, not proof of better future allocations.

#### 90. Inspect concentration in covariance components

How many independent directions explain most standardized ETF movement?

**Saved evidence:** `Explained %` = **50.110** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/90_pca_concentration.html) · [Calculation](../examples/90_pca_concentration.py)

**Financial cross-check:** Reconcile each set of component shares to its own total variance. A dominant direction describes shared movement; changes between the two fits can reflect asset volatility rather than stronger co-movement.

**Limit:** Principal components are statistical directions, not identified economic factors or executable portfolios.

#### 91. Solve constrained two-asset minimum variance

When does a long-only minimum-variance solution land on a boundary?

**Saved evidence:** `SPY %` = **50.000** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/91_min_variance.html) · [Calculation](../examples/91_min_variance.py)

**Financial cross-check:** Verify which cap restricts the optimum and compare the fitted volatility with the long-only minimum. This is the cost under the same estimated covariance, not a permanent trade-off.

**Limit:** The unconstrained solution can short or lever; it is a comparison, not a suggested allocation.

#### 92. Balance correlated assets by risk contribution

Can four long-only sleeves each supply the same fraction of total portfolio variance?

**Saved evidence:** `Budget %` = **25.000** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/92_equal_risk_budget.html) · [Calculation](../examples/92_equal_risk_budget.py)

**Financial cross-check:** Compare fitted risk shares with each target, then check how all capital weights change when the first relative target doubles. These shares depend on the fitted covariance, not future realized correlations.

**Limit:** This is a full-window illustration with a positive definite symmetric covariance. The main solver does not impose capital caps.

#### 93. Attribute one portfolio stress day to holdings

On the worst portfolio day, did every sleeve lose money? Does the stress date change when starting weights differ from equal weight?

**Saved evidence:** `Contribution pp` = **-0.745** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/93_stress_attribution.html) · [Calculation](../examples/93_stress_attribution.py)

**Financial cross-check:** Add contributions on the portfolio’s own stress date using weights known at the prior close. Using different dates or end-of-day weights does not reconcile the observed scenario.

**Limit:** Historical worst day is selected after the fact, not a future loss bound. This is one-period attribution, not a trading ledger; unallocated cash earns zero and trading costs are omitted.

### Feasible sets, frontiers and objectives

#### 94. Map the feasible stock–bond weight set

Why does average return follow a straight line in stock weight while risk can bend?

**Saved evidence:** `Vol %` = **16.388** (row 1 of 31; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/94_two_fund_locus.html) · [Calculation](../examples/94_two_fund_locus.py)

**Financial cross-check:** The bond-only endpoint must reproduce the TLT standalone volatility even though gold was downloaded too.

**Limit:** These are gross sample estimates for daily-reset weights; the points include inefficient mixes.

#### 95. Test whether adding gold expands feasible choices

What changes if gold becomes eligible but nobody has to buy it?

**Saved evidence:** `Vol %` = **10.576** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/95_expand_feasible_set.html) · [Calculation](../examples/95_expand_feasible_set.py)

**Financial cross-check:** The expanded minimum cannot exceed the restricted minimum because zero gold is feasible in both searches.

**Limit:** Minimum means minimum on this long-only grid for this sample. Estimated risk may rise on new dates.

#### 96. Plot the long-only efficient frontier

Which portfolios survive when a saver wants more return and less risk?

**Saved evidence:** `Mean %` = **16.135** (row 1 of 32; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/96_efficient_frontier.html) · [Calculation](../examples/96_efficient_frontier.py)

**Financial cross-check:** A lower mean at the same risk is never a second efficient point.

**Limit:** This is the nondominated boundary of a finite grid under historical estimates, not the exact continuous frontier or a forecast.

#### 97. Find the least-risk portfolio meeting a return floor

Does an ambitious required return leave any feasible allocation?

**Saved evidence:** `Vol %` = **9.512** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/97_return_floor.html) · [Calculation](../examples/97_return_floor.py)

**Financial cross-check:** A floor one percentage point above the best asset mean must leave zero eligible portfolios.

**Limit:** A feasible estimated floor is not a promised realized return. An absent allocation means infeasible, not zero volatility.

#### 98. Trade expected return against variance in utility

Can two investors agree about every ETF and still rationally choose different mixes?

**Saved evidence:** `Vol %` = **12.819** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/98_variance_utility.html) · [Calculation](../examples/98_variance_utility.py)

**Financial cross-check:** Recalculate the utility after dividing displayed mean and volatility by 100; square volatility, not mean.

**Limit:** Utility is a model of preferences, not a dollar profit or a guarantee. The calculation uses decimal returns, not percent-scaled inputs.

#### 99. Find a tangency fund for an assumed cash rate

Which risky mix gives the most estimated excess return per unit of risk?

**Saved evidence:** `Sharpe` = **2.140** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/99_tangency_rate.html) · [Calculation](../examples/99_tangency_rate.py)

**Financial cross-check:** A risky mean exactly equal to the cash rate cannot produce a positive excess-return slope.

**Limit:** Cash rates are assumptions, not Treasury quotes. A zero-volatility positive excess has no finite slope; the lab refuses that case.

### Cash, constraints and asset pricing

#### 100. Combine a risky fund with a cash position

What does a 50% cash allocation do to expected return and volatility?

**Saved evidence:** `Mean %` = **2.000** (row 1 of 5; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/100_capital_allocation_line.html) · [Calculation](../examples/100_capital_allocation_line.py)

**Financial cross-check:** Half the risky holding halves the premium over cash, not the total expected return.

**Limit:** Cash is modeled as constant. No borrowing, changing cash yields, fees or inflation are included.

#### 101. Separate portfolio choice from client risk tolerance

Can cautious and adventurous investors use the same risky fund?

**Saved evidence:** `Risky %` = **100.000** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/101_two_fund_separation.html) · [Calculation](../examples/101_two_fund_separation.py)

**Financial cross-check:** The riskier client cannot allocate above 100% here even if the unconstrained utility optimum calls for leverage.

**Limit:** Separation requires the same beliefs, opportunity set and cash rate. A binding no-borrowing rule may make two clients look identical.

#### 102. Measure the opportunity cost of a weight cap

What return–risk trade-off is lost when no ETF may exceed half the account?

**Saved evidence:** `Sharpe` = **1.945** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/102_weight_cap.html) · [Calculation](../examples/102_weight_cap.py)

**Financial cross-check:** A capped optimum cannot beat the uncapped optimum on the identical grid and inputs.

**Limit:** The cap limits capital concentration, not each sleeve’s loss contribution. Any Sharpe cost is an in-sample comparison.

#### 103. Infer premia consistent with a policy allocation

Instead of asking for weights given expected returns, what returns make an existing portfolio look optimal?

**Saved evidence:** `Implied premium %` = **3.745** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/103_implied_premia.html) · [Calculation](../examples/103_implied_premia.py)

**Financial cross-check:** Only the model-implied premium scales with assumed risk aversion; the realized sample mean does not.

**Limit:** These are reverse-optimized premia under a model, not observed equilibrium returns. The policy weights are assumed, not market capitalizations.

#### 104. Compare CAPM-implied and realized returns

Does an ETF that is volatile on its own necessarily have a high market beta?

**Saved evidence:** `Gap pp` = **0.000** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/104_security_market_line.html) · [Calculation](../examples/104_security_market_line.py)

**Financial cross-check:** The market-proxy row must have beta one and zero gap unless the proxy has constant returns.

**Limit:** SPY is an equity proxy, not the entire market portfolio. The in-sample gap is not evidence of skill or a tradable alpha.

### Estimation risk and portfolio holdout

#### 105. Shrink noisy expected returns before optimization

What happens when we trust the differences between asset means less?

**Saved evidence:** `Vol %` = **12.819** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/105_mean_shrinkage.html) · [Calculation](../examples/105_mean_shrinkage.py)

**Financial cross-check:** At full shrinkage compare the resulting variance, not just the weights, with the global grid minimum.

**Limit:** The shrinkage strengths are examples, not fitted hyperparameters. A quieter allocation is not proof of a better forecast.

#### 106. Quantify uncertainty around a fitted mean return

How precisely can a short daily history identify an annual equity or bond premium?

**Saved evidence:** `SE pp` = **9.091** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/106_premium_uncertainty.html) · [Calculation](../examples/106_premium_uncertainty.py)

**Financial cross-check:** The annual mean estimate and its standard error both scale by 252 from daily units, not by the square root of 252.

**Limit:** The interval assumes independent, identically distributed daily returns and a normal approximation. It is not a prediction interval or a robust test under serial dependence.

#### 107. Vary the estimation window with a fixed decision date

How sensitive is a portfolio to the amount of history used to fit it?

**Saved evidence:** `SPY %` = **100.000** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/107_estimation_window.html) · [Calculation](../examples/107_estimation_window.py)

**Financial cross-check:** A revised 2024 close cannot change either estimate when both training datasets end in 2023.

**Limit:** Window sensitivity is not a contest to select the better window after looking at later returns. Different windows estimate different market histories.

#### 108. Test frozen covariance on later outcomes

Did the mix with the least fitted risk actually fluctuate least in the holdout?

**Saved evidence:** `Realized vol %` = **10.382** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/108_frozen_risk.html) · [Calculation](../examples/108_frozen_risk.py)

**Financial cross-check:** Shocking a holdout price may change realized volatility but cannot change the fitted volatility.

**Limit:** This tests one later period and three fixed books, not independent trials. Realized volatility ignores trading costs and does not measure all losses.

#### 109. Compare optimized weights with equal weight after fees

After paying for the same daily rebalance policy, did optimization beat a simple three-way split?

**Saved evidence:** `Net vs equal USD` = **9.713** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/109_portfolio_holdout.html) · [Calculation](../examples/109_portfolio_holdout.py)

**Financial cross-check:** A positive ending gain can coexist with a negative net dollar gap versus equal weight.

**Limit:** Gross and net are simulated total-return wealth. Trading at adjusted-close returns is an approximation, the final positions are marked not liquidated, and one holdout is not validation of an investment strategy.

## Signals, validation and execution

### Signals and factor diagnostics

#### 110. Rank momentum after skipping the latest month

How does skipping recent returns change a trailing momentum ranking?

**Saved evidence:** `Skip rank` = **1.000** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/110_skip_month.html) · [Calculation](../examples/110_skip_month.py)

**Financial cross-check:** Use the three observed closes to multiply the two subwindow growth factors. Compare ranks on the same asset universe, and attribute the rank shift to returns excluded from the score.

**Limit:** A four-ETF cross-section is for demonstration. Lookbacks are trading-session approximations, not calendar months.

#### 111. Measure momentum after removing market exposure

How much of a recent QQQ move is left after applying an earlier market model?

**Saved evidence:** `Residual sum pp` = **0.890** (row 1 of 21; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/111_residual_momentum.html) · [Calculation](../examples/111_residual_momentum.py)

**Financial cross-check:** Verify the calibration cutoff precedes the scoring interval. Contrast the genuine frozen residual sum with the forced zero from refitting on the same outcomes.

**Limit:** A one-factor residual can still contain omitted-factor, sector and estimation risk.

#### 112. Standardize a move using only earlier prices

How unusual was today’s return relative to the preceding 20 observations?

**Saved evidence:** `Prior SD %` = **0.749** (row 1 of 20; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/112_prior_zscore.html) · [Calculation](../examples/112_prior_zscore.py)

**Financial cross-check:** Check the historical scale when a move has a large z-score. An ordinary percentage move can look extreme after a quiet window; the score is not a normal-distribution tail probability by default.

**Limit:** Neither score is a tail probability. The prior-only score is known after the current return is observed,
not before it.

#### 113. Compare signal delays on matched return dates

How sensitive is a trend illustration to when a closing signal can first be traded?

**Saved evidence:** `Delayed` = **100.000** (row 1 of 43; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/113_trend_delay.html) · [Calculation](../examples/113_trend_delay.py)

**Financial cross-check:** Trace a disagreement row back to both signal closes and the common start of the earned interval. Reconcile the signed return difference without assuming a real fill at either close.

**Limit:** The first path assumes idealized execution at the signal close. Both omit costs and pay zero on cash.

#### 114. Distinguish a breakout event from a held position

How does a breakout system remember its position between entry and exit events?

**Saved evidence:** `Held for interval` = **1.000** (row 1 of 30; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/114_breakout_state.html) · [Calculation](../examples/114_breakout_state.py)

**Financial cross-check:** Inspect the prior channels and the held decision date. Count the continued exposures the one-shot flag misses, without changing the execution delay in either path.

**Limit:** These are binary research states, not order fills. False breakouts and execution costs are unmodeled.

#### 115. Measure price-path efficiency without a direction bet

Which asset travelled most directly from its start to its finish?

**Saved evidence:** `Efficiency` = **0.096** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/115_path_efficiency.html) · [Calculation](../examples/115_path_efficiency.py)

**Financial cross-check:** Reconcile the signed move, travelled distance and canceled distance over all 63 intervals. A path and its sign-reversed version have identical efficiency and opposite net movement.

**Limit:** An efficient historical path is not evidence that the trend will continue.

#### 116. Export all eligible cross-sectional rank-IC dates

Do trailing cross-sectional ranks agree with subsequent return ranks?

**Saved evidence:** `Rank IC` = **-0.400** (row 1 of 80; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/116_rank_ic.html) · [Calculation](../examples/116_rank_ic.py)

**Financial cross-check:** Trace one signal date through the delayed entry and common exit. Test whether the excluded interval changes the ranking. In the separate sector case, distinguish overall ranks from ordering the names within each sector.

**Limit:** Four names yield a coarse, noisy IC; cross-asset ranks are not an investable long-short portfolio.

#### 117. Count transitions between frozen volatility states

How often does a high-volatility classification persist to the next observation?

**Saved evidence:** `Transitions` = **415** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/117_state_transitions.html) · [Calculation](../examples/117_state_transitions.py)

**Financial cross-check:** For both windows use transitions out of each starting state as its denominator. Verify both calibration cutoffs precede the same evaluation dates and that the boundary transition is excluded.

**Limit:** Adjacent rolling windows share observations; apparent state persistence need not imply a tradable regime.

#### 118. Retain every eligible spaced selloff event

What followed unusually negative sessions without repeatedly counting the same recovery?

**Saved evidence:** `Forward %` = **0.905** (row 1 of 27; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/118_event_study.html) · [Calculation](../examples/118_event_study.py)

**Financial cross-check:** Trace event, entry and exit separately. Reconcile raw completed triggers to kept and excluded outcomes, and do not count a trigger without an observed exit as a completed event.

**Limit:** Exports all completed events retained by the spacing rule, or a counts-only row when none can be scored. Conditional outcomes are descriptive, not causal evidence of a rebound.

#### 119. Attribute ETF returns to a fitted factor model

How much of QQQ’s sample mean is associated with stock, Treasury and gold proxies?

**Saved evidence:** `Mean contribution bp` = **1.765** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/119_factor_attribution.html) · [Calculation](../examples/119_factor_attribution.py)

**Financial cross-check:** Reconcile both sets of contributions to the same fitted mean. Check the maximum fitted difference before interpreting changes in factor attribution as economic evidence.

**Limit:** ETF proxies overlap and are not independent economic risk factors. The intercept is not proof of skill or investable alpha.

### Research holdouts and falsification

#### 120. Compare training fit with a dated holdout

Does yesterday’s return improve a one-step forecast relative to a frozen training mean?

**Saved evidence:** `Relative R2` = **0.002** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/120_forecast_holdout.html) · [Calculation](../examples/120_forecast_holdout.py)

**Financial cross-check:** Compare errors against the frozen training-mean benchmark on the same dates. Do not substitute the realized test mean when judging whether the model beat an available forecast.

**Limit:** This prediction uses a prior close to forecast a later return. It does not model a trading fill or profit.

#### 121. Score expanding-window forecast errors by fold

Is the historical mean consistently better than forecasting zero across sequential test blocks?

**Saved evidence:** `N` = **63** (row 1 of 6; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/121_rolling_origin.html) · [Calculation](../examples/121_rolling_origin.py)

**Financial cross-check:** Weight fold errors by their observation counts when comparing pooled forecasts. A short final fold is useful evidence but should not count as much as a complete block.

**Limit:** Adjacent folds sample adjacent market regimes and are not independent experiments.

#### 122. Purge training labels crossing the test boundary

Which apparently historical observations already contain outcomes from a test period?

**Saved evidence:** `Purged` = **1** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/122_purged_labels.html) · [Calculation](../examples/122_purged_labels.py)

**Financial cross-check:** Reconcile candidate signals to safe, purged and unavailable counts. Label endpoints equal to the test boundary are not safe under the strict timing policy.

**Limit:** This is a boundary audit, not a model performance estimate. Additional embargo rules depend on the feature and sampling process.

#### 123. Challenge active timing with a block-sign placebo

Could the sign of the measured active mean be fragile across market blocks?

**Saved evidence:** `Blocks` = **45** (row 1 of 3; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/123_block_placebo.html) · [Calculation](../examples/123_block_placebo.py)

**Financial cross-check:** Read the placebo probability under the stated block-sign null. The result is not the probability the rule has no skill, and it does not correct for other rules tried before choosing this one.

**Limit:** The null is conditional and approximate. Selecting the rule after viewing the result invalidates the nominal interpretation.

#### 124. Freeze a lookback before reading holdout returns

What happens when a trend lookback is selected once in training and then frozen?

**Saved evidence:** `Lookback` = **100** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/124_frozen_selection.html) · [Calculation](../examples/124_frozen_selection.py)

**Financial cross-check:** Record the cutoff and selected lookback before opening the holdout. Appending observations must not expand the selection window or move old holdout rows into training.

**Limit:** This is one illustrative split with frictionless execution and zero cash yield. Repeated redesign after viewing the holdout is not out-of-sample research.

### Knowable labels and funded execution

#### 125. Separate overnight return from an open-to-close label

SPY can show a positive adjusted close-to-close return while someone who buys at the open loses money. Which return should a daytime trading model learn?

**Saved evidence:** `Session bp` = **-88.948** (row 1 of 13; captured 2026-11-27T16:19:53+00:00). [Lesson](../lessons/125_execution_labels.html) · [Calculation](../examples/125_execution_labels.py)

**Financial cross-check:** Divide the ordinary exit by the ordinary entry. If the adjusted close-to-close label has a different sign, identify which part came before the opening buyer held the share.

**Limit:** An adjusted open is a comparison value, not a quoted fill. The opening buyer does not earn the preceding overnight move. Revised bars are not a point-in-time tape.

#### 126. Calculate turnover from drifted pre-trade weights

Why is turnover nonzero even when an allocation target never changes?

**Saved evidence:** `Drift-aware traded %` = **100.000** (row 1 of 24; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/126_drift_turnover.html) · [Calculation](../examples/126_drift_turnover.py)

**Financial cross-check:** Reconcile purchases plus sales to gross traded notional. In the synthetic cap example verify that only filled trades alter the account, and that cash changes when the legs fill unevenly.

**Limit:** These are rebalance-event fractions of pre-trade wealth, not annual fund turnover disclosures. A close-to-close replay cannot size a trade at the next open.

#### 127. Stress fixed rebalancing against different fees

At what rate do trading frictions erode a constant-mix illustration?

**Saved evidence:** `Drag pp` = **0.000** (row 1 of 4; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/127_cost_sensitivity.html) · [Calculation](../examples/127_cost_sensitivity.py)

**Financial cross-check:** Reconcile terminal drag to cash fees and the returns those fees would have earned, all per 100 starting units. Cash fees are not negative, but foregone P&L can be.

**Limit:** Flat proportional fees omit spreads that vary with liquidity, market impact, taxes and financing.

#### 128. Cap a volatility-targeted position without leverage

How closely does a capped exposure rule approach a 10% annual volatility target?

**Saved evidence:** `Realized vol %` = **12.584** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/128_capped_vol_target.html) · [Calculation](../examples/128_capped_vol_target.py)

**Financial cross-check:** Compare realized volatility on matched dates. Separate sizing-time shortfall (a positive estimate that would need leverage, or a zero estimate) from realized volatility that misses the target despite the forecast.

**Limit:** Zero cash return, no fees and no leverage in the base rule. Trailing volatility cannot guarantee future realized volatility.

#### 129. Audit a funded walk-forward ETF allocation

Can you compare a forecast-driven allocation with a fair baseline after costs, without using future prices?

**Saved evidence:** `Traded notional per 100` = **257.202** (row 1 of 2; captured 2026-11-27T15:50:59+00:00). [Lesson](../lessons/129_walkforward_audit.html) · [Calculation](../examples/129_walkforward_audit.py)

**Financial cross-check:** Compare both allocation policies on identical return dates and costs. Trace one rebalance from trailing observations through the modeled trade. Multiply each traded fraction by its own opening wealth before comparing total notional and fees.

**Limit:** Two years of four US-listed ETFs is a teaching sample, not evidence of robust alpha. Bps fees are assumed, adjusted prices can be revised, and no taxes, impact or funding yield are modeled.

#### 130. Reconcile a lagged trend signal to a cash account

If SPY rose over the last five sessions, what would a next-open order actually have earned after both fees?

**Saved evidence:** `Trailing 5d bp` = **-144.779** (row 1 of 250; captured 2026-11-27T16:19:53+00:00). [Lesson](../lessons/130_trend_tickets.html) · [Calculation](../examples/130_trend_tickets.py)

**Financial cross-check:** Raise only the next open above the order limit. The previous close’s signal and requested shares must stay fixed, but executed shares and both fees should become zero.

**Limit:** Daily bars do not establish that an auction would have filled the requested size. Both trading accounts are flat overnight; daily entry is not buy-and-hold.

### Chronological machine-learning forecasts

#### 131. Find nearest market sessions in training-scaled features

If today resembles an earlier stock-and-bond session, what happened after those analogues, and how different were their outcomes?

**Saved evidence:** `Neighbor date` = **2024-06-17** (row 1 of 5; captured 2026-11-27T16:13:06+00:00). [Lesson](../lessons/131_market_neighbors.html) · [Calculation](../examples/131_market_neighbors.py)

**Financial cross-check:** Check the dates behind the five neighbors. If several sit in the same market episode, five close matches may represent only one kind of market experience.

**Limit:** The neighbors need not be independent; consecutive dates share lookback windows. One query explains a forecast, not an estimate of forecasting skill.

#### 132. Benchmark a ridge return forecast against zero

Can three market signals forecast SPY’s next daily return better than guessing zero?

**Saved evidence:** `RMSE pp` = **0.909** (row 1 of 3; captured 2026-11-27T16:13:08+00:00). [Lesson](../lessons/132_ridge_returns.html) · [Calculation](../examples/132_ridge_returns.py)

**Financial cross-check:** Read the paired squared-error gain beside each baseline. Positive favors ridge, but an interval including zero leaves the apparent improvement inconclusive. A short holdout still shows the point estimate; a blank interval is not a zero-width interval.

**Limit:** These scores measure forecast errors. They do not tell you how much a trade would earn.

#### 133. Check held-out direction-probability calibration

When a logistic model says SPY is likely to rise next session, how often does that happen on later dates it never saw?

**Saved evidence:** `Days` = **2** (row 1 of 3; captured 2026-11-27T16:13:09+00:00). [Lesson](../lessons/133_direction_calibration.html) · [Calculation](../examples/133_direction_calibration.py)

**Financial cross-check:** Compare the number of forecasts in each probability band with the observed up rate. A band with very few days provides little evidence that a forecast of that size is well calibrated.

**Limit:** Reliability is not profitability or proof of discrimination. The exercise describes probabilities for an adjusted close-to-close return, not tradable odds.

#### 134. Benchmark predicted move sizes against history

Can a shallow random forest anticipate how far SPY will move, without trying to call up or down?

**Saved evidence:** `Bias pp` = **-0.030** (row 1 of 2; captured 2026-11-27T16:13:17+00:00). [Lesson](../lessons/134_forest_move_size.html) · [Calculation](../examples/134_forest_move_size.py)

**Financial cross-check:** Compare average predicted and observed absolute move, then compare individual errors. Over- and underestimates can cancel in average bias even when the daily sizing forecast is poor.

**Limit:** Absolute daily return is a noisy observed move, not implied volatility, a confidence bound or the annualized standard deviation. A good average forecast can still miss a large shock.

#### 135. Assign market states using frozen cluster centers

Can stock volatility and bond momentum separate SPY sessions into two recognizable groups without using tomorrow’s outcome?

**Saved evidence:** `Test N` = **53** (row 1 of 2; captured 2026-11-27T16:13:19+00:00). [Lesson](../lessons/135_frozen_market_states.html) · [Calculation](../examples/135_frozen_market_states.py)

**Financial cross-check:** Inspect how often each training-defined cluster actually appeared later. A group with a higher training volatility center need not predict a larger next move; do not rename it using the test outcomes.

**Limit:** A cluster is a geometric grouping, not an observed economic regime. A state named higher-vol need not have a larger next move in the holdout.

#### 136. Score a direction model on successive future blocks

Does a logistic forecast beat the historical up frequency consistently, or does a single favorable stretch hide weak performance elsewhere?

**Saved evidence:** `Baseline Brier` = **0.254** (row 1 of 5; captured 2026-11-27T16:13:21+00:00). [Lesson](../lessons/136_walkforward_probabilities.html) · [Calculation](../examples/136_walkforward_probabilities.py)

**Financial cross-check:** Weight each fold’s squared probability error by its test count before comparing with the baseline. A negative skill score means that the training up-frequency forecast was better on that measure, not that a short trade made money.

**Limit:** This is a replay of historical forecasts on revised adjusted closes, not a live trial. Do not pick parameters by looking for the best fold. A probability score is not strategy P/L.

#### 137. Compare forecast labels under identical executions

Does a ridge model trained on the return an opening buyer can earn beat the same model trained on the whole day? Does either improve on the five-day rule?

**Saved evidence:** `Net return %` = **-16.066** (row 1 of 4; captured 2026-11-27T16:19:53+00:00). [Lesson](../lessons/137_forecast_target_audit.html) · [Calculation](../examples/137_forecast_target_audit.py)

**Financial cross-check:** Check that both ridge rows use the same first signal, last fit outcome and session count. Compare their session error with the training mean before explaining any difference in net dollars by fills and fees.

**Limit:** Reusing a familiar evaluation year is a teaching comparison, not a new market trial. A smaller forecast error can coexist with a worse account. An unfilled opening order earns nothing, regardless of the label.

## Trading methods as electives

### ML forecasts to entry decisions

#### 138. Apply a two-sided fee hurdle to ridge entries

Does a forecast of a positive SPY session still warrant a trade after entry and exit costs?

**Saved evidence:** `Forecast bp` = **8.138** (row 1 of 250; captured 2026-11-27T16:19:53+00:00). [Lesson](../lessons/138_ridge_cost_hurdle.html) · [Calculation](../examples/138_ridge_cost_hurdle.py)

**Financial cross-check:** Put the predicted move beside the round-trip fee hurdle and inspect the following open against the limit. Clearing the first hurdle requests shares; it does not clear the second or earn the forecast.

**Limit:** Small return forecasts are sensitive to even modest execution costs. A simulated fill is not a broker transaction.

#### 139. Test a sparse Apple return forecast as an entry rule

Can a model discard redundant inputs yet still identify sessions worth owning?

**Saved evidence:** `Forecast bp` = **11.069** (row 1 of 250; captured 2026-11-27T16:19:55+00:00). [Lesson](../lessons/139_sparse_entry.html) · [Calculation](../examples/139_sparse_entry.py)

**Financial cross-check:** Compare the trades taken before and after omitting a highly correlated predictor in a training-only experiment. A Lasso coefficient of zero can mean another predictor supplied similar information, not that the economic effect vanished.

**Limit:** A zero coefficient is conditional on this penalty and the other predictors, not proof that the feature is useless. A simulated fill is not a broker transaction.

#### 140. Limit outlier influence in an NVIDIA entry forecast

Should a few exceptional NVIDIA sessions dictate the next entry decision?

**Saved evidence:** `Forecast bp` = **31.978** (row 1 of 250; captured 2026-11-27T16:19:57+00:00). [Lesson](../lessons/140_robust_entry.html) · [Calculation](../examples/140_robust_entry.py)

**Financial cross-check:** Inspect the largest realized losses alongside the Huber forecasts. Downweighting extreme residuals at fitting time must not remove the corresponding large gains or losses from the account.

**Limit:** Robust fitting is not downside protection; it can also downweight informative jumps. A simulated fill is not a broker transaction.

#### 141. Convert an IWM decision-tree leaf into an order

Which combinations of volume and market movement lead a small-cap tree to take a position?

**Saved evidence:** `Leaf mean bp` = **-39.158** (row 1 of 250; captured 2026-11-27T16:19:58+00:00). [Lesson](../lessons/141_tree_leaf.html) · [Calculation](../examples/141_tree_leaf.py)

**Financial cross-check:** Compare two close feature observations on opposite sides of a tree split. The sudden change in their forecasts is a property of the fitted tree, not evidence that fair value jumped.

**Limit:** A price just across a learned split can produce a different order even if conditions barely change. A simulated fill is not a broker transaction.

#### 142. Use neighboring Nasdaq sessions to gate entry

Do sessions with similar price and volume features tend to pay back the round-trip cost?

**Saved evidence:** `Success probability` = **0.581** (row 1 of 250; captured 2026-11-27T16:20:00+00:00). [Lesson](../lessons/142_neighbor_vote.html) · [Calculation](../examples/142_neighbor_vote.py)

**Financial cross-check:** Look for nearby historical sessions from the same turbulent week. A strong distance-weighted vote can come from a single episode rather than many independent demonstrations that the entry pays.

**Limit:** Consecutive neighbors share history and their votes are not independent evidence. A simulated fill is not a broker transaction.

#### 143. Average randomized trees for a Microsoft entry

Does averaging many deliberately different trees make a usable MSFT entry forecast?

**Saved evidence:** `Forest mean bp` = **5.893** (row 1 of 250; captured 2026-11-27T16:20:02+00:00). [Lesson](../lessons/143_random_splits.html) · [Calculation](../examples/143_random_splits.py)

**Financial cross-check:** Several trees can agree because they share the same training data and miss the same market shock. Compare their averaged forecast with the plain entry benchmark after costs, not with the least accurate tree.

**Limit:** Averaging reduces variation between trees but cannot remove bias common to all of them. A simulated fill is not a broker transaction.

#### 144. Add boosted residuals to a SPY entry forecast

Can shallow trees correct the systematic misses of a simple SPY forecast?

**Saved evidence:** `Boosted bp` = **3.139** (row 1 of 250; captured 2026-11-27T16:20:03+00:00). [Lesson](../lessons/144_boosted_residuals.html) · [Calculation](../examples/144_boosted_residuals.py)

**Financial cross-check:** Inspect whether later boosting stages reduce errors on later, unseen dates as well as in training. Do not pick the number of stages that would have made this published trading year look best.

**Limit:** More boosting stages can fit noise. Testing repeatedly on 2025 spends the same holdout. A simulated fill is not a broker transaction.

#### 145. Require agreement between two return forecasts

What happens when either a linear or a nonlinear Apple model can veto the order?

**Saved evidence:** `Weaker forecast bp` = **12.380** (row 1 of 250; captured 2026-11-27T16:20:05+00:00). [Lesson](../lessons/145_consensus_entry.html) · [Calculation](../examples/145_consensus_entry.py)

**Financial cross-check:** Compare fills with a one-model rule as well as against cash. Requiring agreement can beat a losing daily-entry benchmark simply by trading less, even if it selects no better days.

**Limit:** Agreement can reduce exposure without improving selection. Compare the trade count as well as equity. A simulated fill is not a broker transaction.

### Probability, payoff and sizing

#### 146. Map a win probability to a trading budget

Must a probability model always choose between all cash and a fully invested account?

**Saved evidence:** `Allocation` = **0.395** (row 1 of 250; captured 2026-11-27T16:20:51+00:00). [Lesson](../lessons/146_logistic_budget.html) · [Calculation](../examples/146_logistic_budget.py)

**Financial cross-check:** Trace a graded probability budget through requested and filled whole shares. The budget is not the fraction of trades expected to win, and a high probability need not imply a large expected dollar gain.

**Limit:** The scaling rule is a teaching assumption, not a calibrated utility optimum. A simulated fill is not a broker transaction.

#### 147. Test Gaussian Bayes evidence before entering

When do Nasdaq momentum, volatility and volume jointly favor an intraday position?

**Saved evidence:** `Success probability` = **0.502** (row 1 of 250; captured 2026-11-27T16:20:53+00:00). [Lesson](../lessons/147_bayes_evidence.html) · [Calculation](../examples/147_bayes_evidence.py)

**Financial cross-check:** If two indicators contain nearly the same information, multiplying their likelihoods can count one clue twice. Check reliability on untouched dates before reading a high score as high conviction.

**Limit:** Conditional independence is a strong approximation for overlapping market indicators; confidence can be exaggerated. A simulated fill is not a broker transaction.

#### 148. Use a shrinkage class boundary for entry

Does accounting for correlated predictors change which small-cap sessions are worth buying?

**Saved evidence:** `Success probability` = **0.446** (row 1 of 250; captured 2026-11-27T16:20:55+00:00). [Lesson](../lessons/148_covariance_boundary.html) · [Calculation](../examples/148_covariance_boundary.py)

**Financial cross-check:** Compare the variability of features on winning and losing training days. Shrinking a shared covariance makes the fit easier; it does not make the equal-covariance assumption true.

**Limit:** A common covariance matrix for winners and losers is a simplifying assumption, not a property guaranteed by markets. A simulated fill is not a broker transaction.

#### 149. Calibrate a nonlinear score before funding it

Can an SVM confidence score be converted into an interpretable probability without using the test year?

**Saved evidence:** `Calibrated probability` = **0.531** (row 1 of 250; captured 2026-11-27T16:20:56+00:00). [Lesson](../lessons/149_calibrated_margin.html) · [Calculation](../examples/149_calibrated_margin.py)

**Financial cross-check:** Keep the classifier fit, probability calibration and replay dates separate. Calibrating the margin on the trading year would spend the very observations meant to test the probabilities.

**Limit:** A small calibration set or changing market regime can make apparently precise probabilities unreliable. A simulated fill is not a broker transaction.

#### 150. Budget for payoff size as well as win frequency

Could Apple rise more often than it falls and still have a negative expected payoff?

**Saved evidence:** `Expected gross bp` = **17.984** (row 1 of 250; captured 2026-11-27T16:20:58+00:00). [Lesson](../lessons/150_payoff_asymmetry.html) · [Calculation](../examples/150_payoff_asymmetry.py)

**Financial cross-check:** Compare an often-winning small payoff with a rarer large loss. Multiplying the two estimated payoff sizes by their probabilities before costs can overturn what the win rate alone suggests.

**Limit:** Conditional payoff sizes are held constant within each sign; large losses can be underestimated. A simulated fill is not a broker transaction.

#### 151. Size SPY orders against a lower-tail estimate

How much capital fits a one-percent account risk budget if the next session resembles a bad historical day?

**Saved evidence:** `Lower decile bp` = **-126.834** (row 1 of 250; captured 2026-11-27T16:21:00+00:00). [Lesson](../lessons/151_quantile_sizing.html) · [Calculation](../examples/151_quantile_sizing.py)

**Financial cross-check:** Count how often the realized intraday return falls below the fitted lower decile. Such losses are expected sometimes; a decile forecast is not a hard stop-loss price.

**Limit:** A tenth percentile is not a maximum loss. The position can lose more than the target budget. A simulated fill is not a broker transaction.

#### 152. Add a calibration-residual loss buffer

How can a Nasdaq position shrink when forecast errors, rather than predicted average returns, dominate risk?

**Saved evidence:** `Buffered return bp` = **-122.183** (row 1 of 250; captured 2026-11-27T16:21:01+00:00). [Lesson](../lessons/152_residual_buffer.html) · [Calculation](../examples/152_residual_buffer.py)

**Financial cross-check:** Compare the calibration buffer with later overprediction errors. If errors become larger during a new regime, deducting the historical buffer may still leave far more downside than the sizing rule suggests.

**Limit:** This empirical residual buffer has no guaranteed coverage under dependent, shifting market conditions. A simulated fill is not a broker transaction.

#### 153. Use local loss tails to size Microsoft orders

Is the average of several bad analogues a better guide to exposure than a typical day?

**Saved evidence:** `Local tail mean bp` = **-237.389** (row 1 of 250; captured 2026-11-27T16:21:03+00:00). [Lesson](../lessons/153_neighbor_tail.html) · [Calculation](../examples/153_neighbor_tail.py)

**Financial cross-check:** Inspect the worst six neighbors and their dates. Replacing one observation can change the local loss budget substantially; these six losses are a thin basis for sizing an account.

**Limit:** Only six observations define each tail average; repeated or overlapping neighbors reduce the effective sample. A simulated fill is not a broker transaction.

### Regimes, refits and cost stress

#### 154. Reject novel NVIDIA sessions as an entry policy

What happens if the system refuses to submit its usual opening order in unfamiliar conditions?

**Saved evidence:** `Inlier score` = **0.104** (row 1 of 250; captured 2026-11-27T16:21:05+00:00). [Lesson](../lessons/154_novelty_veto.html) · [Calculation](../examples/154_novelty_veto.py)

**Financial cross-check:** Compare returns on both admitted and vetoed dates. A low inlier score identifies an unusual set of features, not a negative future return; skipping a rebound has an opportunity cost.

**Limit:** Unusual is not synonymous with bearish. The filter may remove some of the best days. A simulated fill is not a broker transaction.

#### 155. Keep a zero-fill market-state policy in the audit

Is it preferable to stay in cash in particular combinations of volatility, range and volume?

**Saved evidence:** `State payoff bp` = **-7.050** (row 1 of 250; captured 2026-11-27T16:21:06+00:00). [Lesson](../lessons/155_state_policy.html) · [Calculation](../examples/155_state_policy.py)

**Financial cross-check:** If no state clears the hurdle, reconcile requested and filled trades to the cash balance. A flat account in that case means no participation, not perfect forecasts or an absence of market risk.

**Limit:** A cluster ID is arbitrary. The payoff attached to a training cluster is not a stable economic regime premium. A simulated fill is not a broker transaction.

#### 156. Compress Nasdaq inputs before a return forecast

Do three broad combinations of inputs carry enough information to drive a trade?

**Saved evidence:** `Component forecast bp` = **1.764** (row 1 of 250; captured 2026-11-27T16:21:08+00:00). [Lesson](../lessons/156_component_forecast.html) · [Calculation](../examples/156_component_forecast.py)

**Financial cross-check:** Compare a retained high-variance component with a discarded low-variance direction. Capturing most feature movement is not the same as capturing most information about tomorrow’s return.

**Limit:** PCA preserves feature variation, not predictability. A low-variance component can contain useful information. A simulated fill is not a broker transaction.

#### 157. Refit a Microsoft classifier on a frozen schedule

What information is a repeatedly refitted classifier actually allowed to use?

**Saved evidence:** `Last fit outcome` = **2024-12-30** (row 1 of 250; captured 2026-11-27T16:21:10+00:00). [Lesson](../lessons/157_rolling_refresh.html) · [Calculation](../examples/157_rolling_refresh.py)

**Financial cross-check:** Check that the last training outcome precedes each block and stays unchanged inside it. A shift in forecasts between updates can reflect changing inputs rather than a newly fitted classifier.

**Limit:** Refreshing more often increases estimation noise and does not guarantee a faster or more profitable response. A simulated fill is not a broker transaction.

#### 158. Choose an entry gate before the replay year

Can a trade threshold be selected without spending the final evaluation period?

**Saved evidence:** `Probability minus gate` = **-0.050** (row 1 of 250; captured 2026-11-27T16:21:12+00:00). [Lesson](../lessons/158_validation_gate.html) · [Calculation](../examples/158_validation_gate.py)

**Financial cross-check:** Identify which dates selected the gate and which evaluated it. A gate chosen because it had the best net return among three candidates can still have won calibration by chance.

**Limit:** Searching three thresholds still creates selection risk even when the test year is untouched. A simulated fill is not a broker transaction.

#### 159. Reweight Apple training history toward recent dates

Can a forecaster adapt gradually rather than discarding all data older than a fixed cutoff?

**Saved evidence:** `Weighted forecast bp` = **18.263** (row 1 of 250; captured 2026-11-27T16:21:13+00:00). [Lesson](../lessons/159_decay_weighted.html) · [Calculation](../examples/159_decay_weighted.py)

**Financial cross-check:** Compare the influence of a recent shock with the same shock much earlier in training. Recency weighting can adapt faster but can also emphasize a regime just as it ends.

**Limit:** Recent regimes can reverse; weighting recent labels more heavily sacrifices effective sample size. A simulated fill is not a broker transaction.

#### 160. Separate predicted direction from sizing risk

When a directional signal is favorable, how much NVIDIA exposure can a volatile session support?

**Saved evidence:** `Predicted move bp` = **145.408** (row 1 of 250; captured 2026-11-27T16:21:15+00:00). [Lesson](../lessons/160_two_model_budget.html) · [Calculation](../examples/160_two_model_budget.py)

**Financial cross-check:** Examine a large expected absolute move with a positive entry signal. The risk model can reduce the budget even when the direction model likes the trade; neither output bounds tail losses.

**Limit:** An average absolute move is not a loss quantile. The 100 bp budget is a sizing scale, not a guaranteed bound. A simulated fill is not a broker transaction.

#### 161. Replay fixed entries at two fee levels

Does a seemingly usable SPY signal survive when the same decisions face more expensive fills?

**Saved evidence:** `Stress equity USD` = **10,000.000** (row 1 of 250; captured 2026-11-27T16:21:17+00:00). [Lesson](../lessons/161_execution_stress.html) · [Calculation](../examples/161_execution_stress.py)

**Financial cross-check:** Reconcile the fixed-cost ledgers on identical decisions. In the separate synthetic size case, reconcile the linear charge and nonlinear impact in dollars before comparing net edge across sizes.

**Limit:** The stress test holds the signal fixed, not the number of shares. Neither cost level represents an observed broker fill or a fitted market-impact model.

### Mean-reversion rules

#### 162. Test a prior-window mean-reversion entry

How far below its recent average must SPY close before this rule takes the other side?

**Saved evidence:** `Price z` = **-1.858** (row 1 of 250; captured 2026-11-27T16:28:14+00:00). [Lesson](../lessons/162_mean_reversion_zscore.html) · [Calculation](../examples/162_mean_reversion_zscore.py)

**Financial cross-check:** Compare a sharp dip in an otherwise flat market with the same standardized dip during a persistent decline. A large negative reading measures distance from the prior mean, not when buying pressure will arrive.

**Limit:** A low z-score describes an unusual price, not a probability that it will bounce. A persistent selloff can keep generating losing signals.

#### 163. Define and trade a two-change RSI washout

How does a two-day oscillator distinguish a sharp loss from a small gain after a down day?

**Saved evidence:** `Simple RSI 2` = **0.000** (row 1 of 250; captured 2026-11-27T16:28:16+00:00). [Lesson](../lessons/163_rsi2_reversal.html) · [Calculation](../examples/163_rsi2_reversal.py)

**Financial cross-check:** Compare two flat closes with two losing closes. Only the latter support an oversold reading; assigning zero when there was no movement would turn missing information into a buy order.

**Limit:** A flat two-day window has no defined ratio. The replay marks it unavailable rather than reading zero as oversold.

#### 164. Test three down closes as a next-open signal

Does a sequence of small losses tell a different story from one large loss?

**Saved evidence:** `Down closes of 3` = **3.000** (row 1 of 250; captured 2026-11-27T16:28:18+00:00). [Lesson](../lessons/164_three_down_closes.html) · [Calculation](../examples/164_three_down_closes.py)

**Financial cross-check:** Compare three tiny declines with three large ones, then inspect the fourth day of a losing streak. The count can trigger again despite growing cumulative losses; it is not a one-time bet per episode.

**Limit:** The count ignores the size of each loss. A persistent decline can produce a string of fresh entries.

#### 165. Require re-entry above a lower price band

What changes if a dip buyer waits for evidence of recovery instead of buying the first extreme close?

**Saved evidence:** `Band distance %` = **0.487** (row 1 of 250; captured 2026-11-27T16:28:19+00:00). [Lesson](../lessons/165_lower_band_reentry.html) · [Calculation](../examples/165_lower_band_reentry.py)

**Financial cross-check:** Compare each close with its own day’s band. A price can return inside because the band fell, even without a rebound; make sure the next opening trade is not credited for the signal day.

**Limit:** A moving band can fall toward price. A re-entry does not necessarily mean the price rose.

#### 166. Use weak closing location as a reversal signal

Does a weak close within today’s range precede a stronger next session?

**Saved evidence:** `Range position` = **0.267** (row 1 of 250; captured 2026-11-27T16:28:21+00:00). [Lesson](../lessons/166_weak_range_close.html) · [Calculation](../examples/166_weak_range_close.py)

**Financial cross-check:** Compare a narrow-range day and a wide-range day that both close at the low. The same ratio can correspond to very different dollar pressure; a zero range offers no location information.

**Limit:** A very narrow range can produce an extreme ratio. A zero range is undefined and never generates an order.

#### 167. Test a partial recovery after an opening gap

Does an overnight selloff followed by a partial same-day recovery carry into the next session?

**Saved evidence:** `Opening gap %` = **0.287** (row 1 of 250; captured 2026-11-27T16:28:22+00:00). [Lesson](../lessons/167_gap_recovery.html) · [Calculation](../examples/167_gap_recovery.py)

**Financial cross-check:** Separate the gap that qualified yesterday’s signal from the open where today’s order might fill. Check for ex-dividend dates before treating an ordinary-price gap as a change in investor expectations.

**Limit:** A price-only gap may reflect a dividend. This rule buys the next session, not the gap open that armed the signal.

#### 168. Compare price with a volume-weighted close anchor

Is price unusually low relative to where recent high-volume sessions closed?

**Saved evidence:** `Anchor USD` = **596.486** (row 1 of 250; captured 2026-11-27T16:28:24+00:00). [Lesson](../lessons/168_volume_weighted_anchor.html) · [Calculation](../examples/168_volume_weighted_anchor.py)

**Financial cross-check:** Compare the weighted close anchor with a genuine intraday trade-weighted price. This rule has daily bars only: high volume on one day assigns that day’s close more influence, not more execution evidence.

**Limit:** This daily-bar anchor weights entire days at their closing price. It is not intraday VWAP or a known executable price.

#### 169. Test a failed breakdown below prior support

Can a new low and a recovery above support be separated from a genuine closing breakdown?

**Saved evidence:** `Prior floor USD` = **580.910** (row 1 of 250; captured 2026-11-27T16:28:26+00:00). [Lesson](../lessons/169_failed_breakdown.html) · [Calculation](../examples/169_failed_breakdown.py)

**Financial cross-check:** Check the low and close against support fixed before the session. A bar that broke support and recovered is not proof an order could have bought at the low or exited at support.

**Limit:** The daily bar does not reveal a feasible fill at the floor or the time spent below it.

#### 170. Gate pullback entries on a longer trend

How does a long-term trend filter change a short-term pullback strategy?

**Saved evidence:** `Above SMA200 %` = **6.496** (row 1 of 250; captured 2026-11-27T16:28:27+00:00). [Lesson](../lessons/170_uptrend_pullback.html) · [Calculation](../examples/170_uptrend_pullback.py)

**Financial cross-check:** Count pullbacks that passed the long-trend filter and those it rejected. The filter changes how often capital is at risk; attributing the whole performance difference to better entry timing would be premature.

**Limit:** Long moving averages react slowly at turning points. Filtering losses can also discard profitable rebounds.

#### 171. Test a high-volume selloff with lagged volume

Does a down day with exceptional participation look different from an ordinary red day?

**Saved evidence:** `Volume multiple` = **1.454** (row 1 of 250; captured 2026-11-27T16:28:29+00:00). [Lesson](../lessons/171_volume_flush.html) · [Calculation](../examples/171_volume_flush.py)

**Financial cross-check:** Check the selloff against a volume baseline that excludes the selloff itself. Heavy turnover during a fall tells you positions changed hands, not that informed sellers have finished selling.

**Limit:** High volume is not proof of seller exhaustion; important news can attract volume and start a longer decline.

### Trend, breakouts and regime switches

#### 172. Trade a close above a prior channel high

When does a trend-following rule buy the move that a contrarian rule might fade?

**Saved evidence:** `Prior ceiling USD` = **609.070** (row 1 of 250; captured 2026-11-27T16:28:31+00:00). [Lesson](../lessons/172_channel_breakout.html) · [Calculation](../examples/172_channel_breakout.py)

**Financial cross-check:** Freeze the prior high before testing the breakout close. A strong overnight move after that close can cause the opening limit to expire; that rise is not earned by the simulated account.

**Limit:** This is a one-session breakout test, not the original multi-day Turtle system. An overnight jump before entry is not earned.

#### 173. Count EMA crossover orders separately from fills

If the fast EMA crosses above the slow EMA at today’s close, which session can you actually trade?

**Saved evidence:** `EMA spread` = **-0.441** (row 1 of 250; captured 2026-11-27T16:28:32+00:00). [Lesson](../lessons/173_ema_cross_event.html) · [Calculation](../examples/173_ema_cross_event.py)

**Financial cross-check:** A positive spread alone is not a new signal. Check the prior spread, then match the signal close to the next trade date, requested shares and filled shares. The crossing itself earns no return.

**Limit:** A crossover is not a fill. If the next open exceeds the buy limit, the order expires. A sideways market can produce repeated trades and fees; this rule does not hold until a bearish crossover.

#### 174. Wait for a breakout after a narrow range

Does a quiet session followed by a confirmed upside break give a useful entry signal?

**Saved evidence:** `Prior range USD` = **7.330** (row 1 of 250; captured 2026-11-27T16:28:34+00:00). [Lesson](../lessons/174_narrow_range_release.html) · [Calculation](../examples/174_narrow_range_release.py)

**Financial cross-check:** Mark yesterday’s narrow range before inspecting today’s closing confirmation. A high above yesterday’s high with a close back below it is not a signal and cannot justify a retrospective intraday fill.

**Limit:** This tests an end-of-day confirmation rule. A daily high crossing the level without a closing confirmation is not a signal.

#### 175. Test agreement across two momentum horizons

Does persistent strength earn enough during the day to justify repeatedly entering and exiting?

**Saved evidence:** `63-session return %` = **3.418** (row 1 of 250; captured 2026-11-27T16:28:35+00:00). [Lesson](../lessons/175_dual_horizon_momentum.html) · [Calculation](../examples/175_dual_horizon_momentum.py)

**Financial cross-check:** The 21-session return is also part of the 63-session return. Their agreement is not two independent votes; compare intraday ledger gains with the closing-price momentum that qualified the signal.

**Limit:** Momentum on closing prices includes overnight moves, but this ledger earns only intraday changes.

#### 176. Switch between frozen reversion and breakout rules

Can one explicit regime rule decide when to buy strength and when to buy weakness?

**Saved evidence:** `Branch` = **Breakout (margin %)** (row 1 of 250; captured 2026-11-27T16:28:37+00:00). [Lesson](../lessons/176_regime_switch.html) · [Calculation](../examples/176_regime_switch.py)

**Financial cross-check:** Sum fills, fees and net dollars separately for breakout and reversal dates, then reconcile to the single account. Switching branches changes exposure; the better-looking branch in this year has not been independently validated.

**Limit:** Branch choices and thresholds are teaching assumptions. Comparing them on the same year is not an independent validation.

## Options: quotes to payoff

### Option-chain quote quality

#### 177. Screen a call option chain for usable quotes

Which call strikes sit closest to the underlying quote, and do they have a usable spread?

**Saved evidence:** `Mid USD` = **3.195** (row 1 of 5; captured 2026-11-27T15:11:43+00:00). [Lesson](../lessons/177_option_chain.html) · [Calculation](../examples/177_option_chain.py)

**Financial cross-check:** Set the bid to zero while keeping the vendor IV. The midpoint must disappear; the remaining IV does not establish an executable quote. Check the screened IV separately.

**Limit:** A contract can have stale or missing quotes. Its midpoint is not an execution price, and one chain snapshot cannot tell you what the option was worth on earlier dates.

### Option liquidity, skew and term

#### 178. Scale option bid–ask spreads by midpoint

How wide is each near-the-money call spread relative to its own midpoint?

**Saved evidence:** `Spread / mid %` = **0.345** (row 1 of 7; captured 2026-11-27T15:24:29+00:00). [Lesson](../lessons/178_option_spreads.html) · [Calculation](../examples/178_option_spreads.py)

**Financial cross-check:** On the synthetic tape, find a narrow-looking quote whose two sides were not usable at the decision time. On the historical tape, convert the full relative spread back to dollars without assuming the displayed prices were executable.

**Limit:** Historical and live inputs do not establish when either side was available. Even a timestamp-qualified spread does not establish displayed size, quote persistence or a fill.

#### 179. Distinguish option volume from open interest

Can today’s trading volume exceed outstanding open interest?

**Saved evidence:** `Volume / OI` = **7.741** (row 1 of 2; captured 2026-11-27T15:24:30+00:00). [Lesson](../lessons/179_option_activity.html) · [Calculation](../examples/179_option_activity.py)

**Financial cross-check:** Check that each expiry, side and strike appears once before interpreting aggregate activity. An omitted contract is still possible; without open/close indicators this ratio cannot identify bullish buyers.

**Limit:** Volume is turnover and open interest is a stock of contracts, often on a different refresh clock. Their ratio is not net buying or closing flow. Completeness checks apply to returned contracts; they cannot prove that no strike was omitted.

#### 180. Compare put and call IV at matched contracts

Does the vendor report the same volatility for a call and put at the same strike?

**Saved evidence:** `Pair check` = **Near-zero IV; gap withheld** (row 1 of 7; captured 2026-11-27T15:24:32+00:00). [Lesson](../lessons/180_paired_iv.html) · [Calculation](../examples/180_paired_iv.py)

**Financial cross-check:** Retain the reported call and put before interpreting their difference. A near-zero leg can dominate the spread; a withheld gap is unknown, not zero or a signal to sell the other option.

**Limit:** Provider IV is model-derived; stale prices, tiny placeholder values and wide spreads can distort the comparison. This is not an arbitrage signal.

#### 181. Read IV across listed expiries without extrapolating

Is the near-spot call IV the same around one week and one month?

**Saved evidence:** `Days` = **7** (row 1 of 2; captured 2026-11-27T15:24:33+00:00). [Lesson](../lessons/181_iv_term_structure.html) · [Calculation](../examples/181_iv_term_structure.py)

**Financial cross-check:** Compare actual maturity and strike versus spot on both rows. A missing near-spot call IV must not turn a farther contract into the selected one, and separate quote times prevent a clean term comparison.

**Limit:** Snapshots across expiries are not simultaneous. This compares observed listed maturities, not interpolated constant-maturity volatility.

### Option volatility and strategy payoffs

#### 182. Compare SPY ATM implied and earlier realized volatility

A trader calls a one-month option expensive because SPY has barely moved this week. Does the comparison survive a longer lookback, and is either number the price of a trade?

**Saved evidence:** `IV minus RV pp` = **-13.743** (row 1 of 2; captured 2026-11-28T00:26:50+00:00). [Lesson](../lessons/182_chain_iv_vs_rv.html) · [Calculation](../examples/182_chain_iv_vs_rv.py)

**Financial cross-check:** Keep both asks and IVs fixed and shorten the RV lookback. The gap and the RV-sized straddle scenarios can change, but the cash debit and expiration break-evens cannot.

**Limit:** The IV is a two-contract proxy, not VIX. Trailing SPY price volatility is not the subsequent realized volatility to expiry. Neither the volatility gap nor the difference in variances is an option return, an observed variance risk premium or an instruction to sell.

#### 183. Calculate a long straddle’s fee-adjusted break-evens

You expect a large move but have no view on its direction. What must one call and one put earn at expiry just to recover their combined purchase price?

**Saved evidence:** `Straddle P/L USD` = **4,075.900** (row 1 of 6; captured 2026-11-28T00:26:51+00:00). [Lesson](../lessons/183_long_straddle.html) · [Calculation](../examples/183_long_straddle.py)

**Financial cross-check:** Set the expiry price to the strike, not necessarily to spot. The loss must equal 100 times the sum of both asks plus two opening fees. Recovering the premium alone does not recover the fees.

**Limit:** These are hypothetical expiry settlements, not realized SPY returns. The two asks need not have been available together. The lab ignores early exercise, financing, taxes and exit or exercise fees; it does not mark the options before expiry.

#### 184. Stress both loss wings of a short iron condor

If you expect SPY to finish in a range, selling two options brings in premium. How much of that premium survives the purchase of protection, and which side has the larger loss?

**Saved evidence:** `Condor P/L USD` = **-693.600** (row 1 of 9; captured 2026-11-28T00:26:53+00:00). [Lesson](../lessons/184_credit_iron_condor.html) · [Calculation](../examples/184_credit_iron_condor.py)

**Financial cross-check:** Read the loss beyond each long strike. Use the larger of the two actual wing widths, not their sum, and subtract the fee-adjusted credit to reconcile the worst modeled loss.

**Limit:** Run --pin-case to trace the separate stock position that can remain after assignment. The plotted credit and maximum loss apply to one intact package at expiry, not guaranteed fills or margin requirements. Early assignment, pin risk and legging can leave a stock position; dividends, financing, exercise and exit fees are excluded.

#### 185. Price the upside surrendered in a protective collar

You already own 100 shares. If you buy a downside put and write a covered call to help fund it, how does your outcome compare with buying the put alone or keeping the shares unhedged?

**Saved evidence:** `Collar P/L USD` = **-1,657.300** (row 1 of 6; captured 2026-11-28T00:26:54+00:00). [Lesson](../lessons/185_protective_collar.html) · [Calculation](../examples/185_protective_collar.py)

**Financial cross-check:** Above the call strike, another dollar on SPY adds $100 to the unhedged shares and nothing to the intact collar at expiry. Raising only reported IV changes neither payoff.

**Limit:** The starting share mark is not a purchase fill or the investor’s tax basis. P/L excludes dividends, financing, taxes, early assignment and exit or exercise fees. None of the settlements is a forecast; an American-style covered call can be assigned before expiry.

## Rates and institutional decisions

### Treasury yields and curve shocks

#### 186. Translate Treasury yield changes into basis points

The ten-year quote rose. Did the bondholder earn that change?

**Saved evidence:** `10Y change bp` = **4.200** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/186_yield_changes.html) · [Calculation](../examples/186_yield_changes.py)

**Financial cross-check:** If all three quoted yields are unchanged, all three changes are zero even if a bond earned coupon income.

**Limit:** These are changes between observed marks, not bond returns or proof that every exchange session is present.

#### 187. Compare long and short Treasury yield spreads

Does lending for thirty years offer a higher quoted yield than lending for five?

**Saved evidence:** `30Y minus 5Y bp` = **55.900** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/187_curve_slope.html) · [Calculation](../examples/187_curve_slope.py)

**Financial cross-check:** An inverted spread can become less negative without turning positive.

**Limit:** The spread is neither a forecast of short rates nor the expected excess return of a long Treasury.

#### 188. Measure a ten-year yield’s curve-belly residual

How unusual is the ten-year yield relative to its two neighbors?

**Saved evidence:** `Belly residual bp` = **11.020** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/188_curve_belly.html) · [Calculation](../examples/188_curve_belly.py)

**Financial cross-check:** Changing only the ten-year mark changes curvature without changing the endpoint spread.

**Limit:** A straight maturity line is a comparison convention, not fair value or a tradable butterfly.

#### 189. Separate curve steepening into endpoint moves

The term spread widened. Were short yields falling or long yields rising?

**Saved evidence:** `Slope change bp` = **2.000** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/189_curve_twist.html) · [Calculation](../examples/189_curve_twist.py)

**Financial cross-check:** A widening spread need not pay a long-only bondholder a positive return.

**Limit:** The shape label describes a change, not the sign of the spread or the cause of the move.

#### 190. Decompose a parallel Treasury shift and twist

Would a single rate shock describe all three maturities?

**Saved evidence:** `Largest miss bp` = **1.000** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/190_parallel_residual.html) · [Calculation](../examples/190_parallel_residual.py)

**Financial cross-check:** A zero residual sum can coexist with a large error at the maturity you actually hold.

**Limit:** Equal maturity weights are descriptive, not a portfolio hedge or an estimated principal component.

### Bond prices and rate sensitivities

#### 191. Discount a future bond payment to today

What would $100 promised in ten years be worth at today’s ten-year quote?

**Saved evidence:** `PV USD` = **69.249** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/191_discount_dollar.html) · [Calculation](../examples/191_discount_dollar.py)

**Financial cross-check:** At a negative discount rate a certain future payment can have a present value above face.

**Limit:** The Yahoo index is a yield proxy, not a ten-year zero-coupon spot quote or an executable STRIP price.

#### 192. Reconcile coupon bonds with par pricing

What offsets a below-market coupon on an otherwise identical promise?

**Saved evidence:** `Price USD` = **102.111** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/192_coupon_par.html) · [Calculation](../examples/192_coupon_par.py)

**Financial cross-check:** A discount to par can reflect a low coupon without implying default risk.

**Limit:** These are model prices immediately after a coupon date. Real Treasury coupon conventions and accrued interest differ.

#### 193. Convert duration into dollar DV01

What is the approximate dollar loss for a one-basis-point rate rise?

**Saved evidence:** `DV01 USD` = **0.083** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/193_duration_dv01.html) · [Calculation](../examples/193_duration_dv01.py)

**Financial cross-check:** Two positions of equal duration can carry different dollar risks because their market values differ.

**Limit:** DV01 here is a positive loss magnitude for rising yields. It is local and assumes every payment uses the same yield.

#### 194. Check duration approximation against full repricing

How much of a large shock does a first-order price estimate leave out?

**Saved evidence:** `Linear error USD` = **-0.400** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/194_convexity_error.html) · [Calculation](../examples/194_convexity_error.py)

**Financial cross-check:** Halving the shock quarters the quadratic correction; it does not halve it.

**Limit:** Fixed cash flows give positive convexity here. Callable bonds can respond differently, and a Taylor approximation is not a full reprice.

#### 195. Separate bond carry from a falling market price

A premium bond drifts toward par. What does the holder earn if yields stay fixed?

**Saved evidence:** `Holding return %` = **3.743** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/195_bond_carry.html) · [Calculation](../examples/195_bond_carry.py)

**Financial cross-check:** A premium bond can lose price value at unchanged yields while earning a positive total return.

**Limit:** This is one hypothetical year per quote, not one year of subsequently observed bond P/L. There is no reinvestment interval for the single ending coupon.

### Liabilities and key-rate hedges

#### 196. Value two dated liability payments

How much capital would cover $40 in five years and $80 in ten years under the model?

**Saved evidence:** `Liability PV USD` = **89.044** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/196_liability_strip.html) · [Calculation](../examples/196_liability_strip.py)

**Financial cross-check:** A lower PV reduces the modeled funding cost, not the contractual dollars due.

**Limit:** Quoted benchmark yields stand in for effective annual spot rates. The result is not an actuarial valuation or a bootstrapped discount curve.

#### 197. Distinguish funding-ratio gains from investment gains

Can a sponsor appear better funded while the asset account stays at $100?

**Saved evidence:** `Funded %` = **112.304** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/197_funded_status.html) · [Calculation](../examples/197_funded_status.py)

**Financial cross-check:** Identical funded ratios need not imply identical dollar contributions to restore full funding.

**Limit:** These are separate fixed-horizon valuations at a constant asset mark, not the return history of a pension fund.

#### 198. Measure the rate sensitivity of a funded surplus

If assets and liabilities have the same value, is the plan hedged?

**Saved evidence:** `Asset DV01 USD` = **0.043** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/198_surplus_dv01.html) · [Calculation](../examples/198_surplus_dv01.py)

**Financial cross-check:** Reverse the sign of the DV01 gap to estimate surplus change for a one-basis-point rise.

**Limit:** The gap is first order, per parallel basis point, under fixed promised cash flows. It omits twists and spread moves.

#### 199. Match liabilities with a two-bond hedge

What dollar holdings match both the value and local parallel sensitivity of the two claims?

**Saved evidence:** `Short sleeve USD` = **77.940** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/199_barbell_match.html) · [Calculation](../examples/199_barbell_match.py)

**Financial cross-check:** The hedge weights are current values, not face amounts payable at maturity.

**Limit:** This matches first-order parallel risk, not individual payment dates. Short and long name maturities, not trade directions. The calculation does not impose long-only feasibility. If the wing durations agree to within one part in a trillion, their difference cannot reliably size two holdings; those cells stay blank, not zero.

#### 200. Stress a duration hedge with a key-rate twist

What happens to a hedge matched at today’s curve if only the ten-year rate falls immediately afterward?

**Saved evidence:** `After twist surplus USD` = **-2.742** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/200_key_rate_twist.html) · [Calculation](../examples/200_key_rate_twist.py)

**Financial cross-check:** Rebalancing after the twist cannot erase the loss on the positions held through it.

**Limit:** This is a hypothetical isolated key-rate shock. It assumes five- and thirty-year zero rates do not move; it is not a likelihood estimate.

### Mandate-relative manager evaluation

#### 201. Measure an ETF manager relative to policy

How much did an active ETF mix beat its benchmark, and how much extra wealth is that relative to the benchmark?

**Saved evidence:** `Active pp` = **-0.065** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/201_active_return.html) · [Calculation](../examples/201_active_return.py)

**Financial cross-check:** If the two books both lose money, positive active return means losing less, not making a profit.

**Limit:** Adjusted closes approximate reinvested returns. Daily resets are frictionless assumptions, not actual holdings or fills.

#### 202. Compare manager capture in rising and falling markets

Did the manager participate more in the policy’s gains or its losses?

**Saved evidence:** `Capture %` = **163.670** (row 1 of 3; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/202_market_capture.html) · [Calculation](../examples/202_market_capture.py)

**Financial cross-check:** An absent down-market group has no downside capture, not a capture of zero.

**Limit:** This is arithmetic capture per observed interval, not a geometric monthly vendor statistic. Count flat intervals separately: a policy return within 1e-12 of zero in decimal units has no up/down direction. Its capture is undefined, even if the manager made money.

#### 203. Decompose active wins and losses into expectancy

Is the manager’s win rate high enough to pay for the size of its misses?

**Saved evidence:** `Mean active pp` = **0.020** (row 1 of 1; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/203_active_payoff.html) · [Calculation](../examples/203_active_payoff.py)

**Financial cross-check:** The positive and negative contributions must sum to the mean even if there are ties.

**Limit:** This is a descriptive tally; overlapping exposures and time dependence prevent interpreting the win fraction as an independent success probability.

#### 204. Attribute tracking variance to portfolio sleeves

Does the equity sleeve add tracking risk or offset deviations made by bonds?

**Saved evidence:** `Variance contribution` = **1,249.018** (row 1 of 2; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/204_tracking_variance.html) · [Calculation](../examples/204_tracking_variance.py)

**Financial cross-check:** Dividing a sleeve contribution by zero total tracking variance produces no meaningful share.

**Limit:** Contributions are in squared basis points per observed interval, not annualized tracking-error percentages. A short sample is noisy.

#### 205. Reconcile active compounding to ending dollars

Where did the manager’s lead in ending dollars come from?

**Saved evidence:** `Wealth gap USD` = **-0.065** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/205_active_wealth.html) · [Calculation](../examples/205_active_wealth.py)

**Financial cross-check:** Summing active percentage points is not a substitute for comparing compounded dollars.

**Limit:** This gap compares two hypothetical funded accounts; it is not a tradable long–short P/L without financing and execution assumptions.

### Allocation, selection and linked attribution

#### 206. Price an equity overweight as an allocation effect

How much active return came from holding 70% rather than 60% in equity, before picking funds?

**Saved evidence:** `Allocation pp` = **0.033** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/206_allocation_effect.html) · [Calculation](../examples/206_allocation_effect.py)

**Financial cross-check:** A positive equity return can still penalize an overweight if policy bonds earn more.

**Limit:** Equity and Treasury are the chosen attribution buckets. Another policy benchmark or grouping can change the allocation effect.

#### 207. Measure fund selection at policy weights

Would QQQ and TLT beat the benchmark if the manager had kept the policy mix?

**Saved evidence:** `Selection pp` = **-0.164** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/207_selection_effect.html) · [Calculation](../examples/207_selection_effect.py)

**Financial cross-check:** Replacing IEF by TLT can earn a selection effect simply by taking longer interest-rate exposure.

**Limit:** Selection is a return attribution label, not evidence of stock-picking skill: growth and duration exposures differ between these ETFs.

#### 208. Separate interaction from allocation and selection

What extra result comes from putting more capital behind the manager’s relative winner?

**Saved evidence:** `Interaction pp` = **0.066** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/208_interaction_effect.html) · [Calculation](../examples/208_interaction_effect.py)

**Financial cross-check:** An underweight and an underperformer have two negative signs; their interaction is positive.

**Limit:** Interaction depends on the attribution convention. It does not represent an additional cash flow into the portfolio.

#### 209. Bridge daily attribution to active return

Can two attribution reports disagree about selection while agreeing to the last dollar?

**Saved evidence:** `Active pp` = **-0.065** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/209_attribution_bridge.html) · [Calculation](../examples/209_attribution_bridge.py)

**Financial cross-check:** A near-zero residual validates the bookkeeping, not the interpretation of selection as skill.

**Limit:** The identity holds for the specified start weights, common dates and exhaustive sleeves. It is an accounting check, not causal identification.

#### 210. Link allocation effects to terminal wealth

Which earlier decisions still explain the manager’s lead at the reporting close?

**Saved evidence:** `Linked gap pp` = **-0.065** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/210_linked_attribution.html) · [Calculation](../examples/210_linked_attribution.py)

**Financial cross-check:** Only the sum of all dated linked contributions should equal the full-window compounded gap.

**Limit:** The terminal link uses later benchmark returns on purpose. It is end-of-window reporting, not a signal available on the attributed date.

### Spending and sequence risk

#### 211. Time spending checks around market returns

Two accounts owe $1 per interval. How much does payment timing alone change the ending balance?

**Saved evidence:** `Start draw balance USD` = **99.042** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/211_draw_timing.html) · [Calculation](../examples/211_draw_timing.py)

**Financial cross-check:** With positive returns the late draw keeps an extra dollar invested; that is exposure, not free cash.

**Limit:** Fractional liquidation at the mark is assumed instantaneous and free. This is a spending stress, not a sustainable daily withdrawal rate.

#### 212. Hold withdrawals fixed while reversing return order

Can the same collection of returns leave a different amount for a spender?

**Saved evidence:** `Forward USD` = **99.042** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/212_sequence_risk.html) · [Calculation](../examples/212_sequence_risk.py)

**Financial cross-check:** The reversed path is allowed to use the last observed return first because it is a stress test, not a prediction.

**Limit:** The reversed tape is an invented path on the same interval labels, not a second historical market or an independent trial.

#### 213. Evaluate a variable-spending cut policy

Does a rule that preserves portfolio value also preserve the beneficiary’s income?

**Saved evidence:** `Fixed draw USD` = **1** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/213_variable_spending.html) · [Calculation](../examples/213_variable_spending.py)

**Financial cross-check:** Higher ending capital is not necessarily better service to the beneficiary; reconcile total payments too.

**Limit:** An interval is an observed return step, not a year. The exaggerated draw rate isolates the spending mechanism.

#### 214. Count how long a cash reserve avoids equity sales

Can segregating $10 at the start fund ten checks without selling SPY?

**Saved evidence:** `Cash reserve USD` = **9.000** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/214_cash_runway.html) · [Calculation](../examples/214_cash_runway.py)

**Financial cross-check:** A reserve postpones sales rather than guaranteeing that later sales will be at better prices.

**Limit:** There are no replenishments, fees or settlement delays. The cash balance is not the entire portfolio’s liquidity in an actual market.

#### 215. Trigger a spending guardrail from funded status

Will a spending trigger use yesterday’s known balance or today’s yet-unknown loss?

**Saved evidence:** `Authorized draw USD` = **1.000** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/215_spending_guardrail.html) · [Calculation](../examples/215_spending_guardrail.py)

**Financial cross-check:** Verify the authorization does not react to a return observed only after that decision.

**Limit:** The $90 threshold is an assumed policy on nominal remaining capital. Withdrawals themselves can trigger it without a market loss.

### Funding-committee stress decision

#### 216. Reserve the near liability before investing

How much of a $100 grant fund is actually available to pursue the long-term goal?

**Saved evidence:** `Risk sleeve USD` = **66.355** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/216_reserve_first.html) · [Calculation](../examples/216_reserve_first.py)

**Financial cross-check:** A reserve’s current cost and its future redemption are different dollar amounts at positive yields.

**Limit:** The reserve assumes a default-free dollar zero matching the payment exactly. This is not the same as buying a Treasury ETF with rolling duration.

#### 217. Solve the distant payment’s required return

What annual growth rate would turn the residual risk budget into the $80 ten-year payment?

**Saved evidence:** `Required annual %` = **1.888** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/217_funding_hurdle.html) · [Calculation](../examples/217_funding_hurdle.py)

**Financial cross-check:** A negative hurdle means the book can absorb some loss and still meet the stated nominal target.

**Limit:** The required return is a break-even rate, not a forecast or an argument for taking enough risk to reach it. Nonpositive residual capital cannot fund this target by compounding.

#### 218. Bridge changes in funded surplus

Did the investment book move, did the debt reprice, or did both happen?

**Saved evidence:** `Surplus change USD` = **-0.036** (row 1 of 63; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/218_surplus_bridge.html) · [Calculation](../examples/218_surplus_bridge.py)

**Financial cross-check:** Positive ETF P/L is not enough to maintain funding if promised payments become more expensive faster.

**Limit:** Liability maturities are held constant to isolate repricing. This is a constant-horizon scenario series, not a dated actuarial roll-forward with accrual or benefit payments.

#### 219. Price the sponsor’s funding buffer under stress

What contribution would restore 110% coverage on each valuation date?

**Saved evidence:** `Top-up USD` = **0.000** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/219_funding_buffer.html) · [Calculation](../examples/219_funding_buffer.py)

**Financial cross-check:** Do not sum the independent daily cash calls as though the sponsor had actually paid each one.

**Limit:** Each row is a separate what-if on the same unaltered holdings. The contribution is not deposited and carried into future rows.

#### 220. Write a funding-committee stress memo

Would the fund still cover both promises after equities sell off and discount rates fall?

**Saved evidence:** `Cash call USD` = **2.610** (row 1 of 64; captured 2026-12-03T14:15:18+00:00). [Lesson](../lessons/220_committee_stress.html) · [Calculation](../examples/220_committee_stress.py)

**Financial cross-check:** A zero cash call in one stress is not evidence that the plan is safe under other shocks.

**Limit:** This is one simultaneous deterministic scenario, not a VaR percentile, an actuarial deficit, or a recommendation to raise cash. ETF returns are assumed separately from liability rate moves.

## News evidence and headline tone

### News retrieval and sentiment audit

#### 221. Audit ticker-news publication and ticker tags

What does `Ticker.get_news()` actually return for a stock?

**Saved evidence:** `Ticker tag` = **tagged** (row 1 of 12; captured 2026-12-06T21:34:47+00:00). [Lesson](../lessons/221_ticker_news.html) · [Calculation](../examples/221_ticker_news.py)

**Financial cross-check:** An article can name several companies; confirm its MSFT tag and UTC publication separately from its later collection time.

**Limit:** Yahoo's latest-news feed is a snapshot, not a complete historical archive. A ticker tag indicates association, not the direction of any effect on Microsoft shares.

#### 222. Score search-news headlines with explicit abstentions

Can a keyword match in a news headline be interpreted as a stock forecast?

**Saved evidence:** `Tone` = **unscored** (row 1 of 11; captured 2026-12-06T21:34:49+00:00). [Lesson](../lessons/222_search_sentiment.html) · [Calculation](../examples/222_search_sentiment.py)

**Financial cross-check:** Change a positive keyword to a negated phrase. Its missing score is not neutral and a headline is not a return forecast.

**Limit:** This small English dictionary is an inspectable teaching baseline, not VADER, a language model, entity-aware NLP, an estimate of market sentiment or evidence of profitable trades. Search results may be incomplete, unrelated or duplicated.

#### 223. Deduplicate and audit a recent news snapshot

What happens to a headline average if the same story appears twice or lacks a publication time?

**Saved evidence:** `Scored coverage %` = **7.143** (row 1 of 1; captured 2026-12-06T21:34:50+00:00). [Lesson](../lessons/223_news_snapshot.html) · [Calculation](../examples/223_news_snapshot.py)

**Financial cross-check:** Reconcile the count of unique, recent, tagged titles with the number that actually received a score.

**Limit:** This is a one-request descriptive snapshot, not a backtest. The feed is not an exhaustive news database; publication time is not proof of earliest availability, and an average of two keywords has neither statistical precision nor predictive validity.
