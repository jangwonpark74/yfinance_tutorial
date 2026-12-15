"""Walkthrough and chart metadata for the advanced half of the course."""

from examples.lab_ids import new_id

QUANT_READINGS = {
    "131_market_neighbors": (
        "Read the four features as a description of the market at one close: one-day and five-day SPY returns, trailing daily volatility, and a five-day TLT return. `StandardScaler.fit` learns means and scales from the earlier rows only. In that coordinate system a one-standard-deviation difference contributes equally on each axis. `kneighbors` ranks earlier rows by distance without consulting their outcomes. Only after selection do we look up and average their following returns.",
        "For the {Query date} query, the {Neighbor date} analogue lies {Distance} standardized Euclidean units away. Its next SPY return was {Next SPY %}%. The five-neighbor mean forecast was {Forecast %}%; the query’s own next return was {Query realized %}%. A small distance measures resemblance, not certainty.",
        1,
    ),
    "132_ridge_returns": (
        "Ridge fits a weighted sum of the features plus an intercept. It trades squared training error against a penalty on large weights; scaling first keeps percentage ranges from deciding which feature gets penalized most. `fit` sees training rows only. On test dates all three forecasts face the same outcomes. MAE is the typical absolute miss in percentage points; RMSE gives larger misses extra weight.",
        "From the first test close on {First test close} to the last outcome on {Last outcome}, {Forecast} had MAE {MAE pp} pp and RMSE {RMSE pp} pp over {Test N} forecasts. Compare each error with the same column in the zero and training-mean rows. A tiny advantage in one period is not evidence of a lasting edge.",
        3,
    ),
    "133_direction_calibration": (
        "The logistic model turns a weighted sum of standardized inputs into a number between zero and one. `predict_proba` is used instead of a yes/no prediction: 51% and 90% should not count as equally confident. `pd.cut` collects probabilities into fixed, right-closed bins (45% is in the first, 55% in the second). The mean of the observed 0/1 labels gives the actual fraction of up days in each bin. Empty bins retain a count of zero and no estimated rate.",
        "In the {Band} band, {Days} forecasts averaged {Mean forecast %}% probability of an up day; {Observed up %}% of the outcomes were up. Read the count before judging the gap: a few observations can make a reliability estimate swing sharply.",
        2,
    ),
    "134_forest_move_size": (
        "A regression tree repeatedly splits feature space into groups and predicts their average training target. The forest averages trees fitted on bootstrap samples; shallow depth and a minimum leaf size limit how specifically it can fit old days. Training on absolute returns means a large drop and a large rise have the same target. The competitor also updates its trailing average at each forecast close, but never sees the following move.",
        "Over {Test N} test days the {Forecast} predicted a mean move of {Mean predicted %}% versus {Mean observed %}% observed. Its bias was {Bias pp} pp and its MAE was {MAE pp} pp. Positive and negative misses cancel in bias; they do not cancel in MAE.",
        2,
    ),
    "135_frozen_market_states": (
        "K-means alternates between assigning each training point to the nearest center and moving each center to the mean of its assigned points. It never uses tomorrow’s return. The numerical cluster IDs are arbitrary, so `inverse_transform` recovers the centers in financial units and the training centers determine the names: use stock volatility, or bond momentum when volatility ties. `predict` assigns held-out days without moving either center. Next-day return is only used to describe those assignments afterward.",
        "The {State} was centered on {Center daily vol %}% trailing daily SPY volatility and {Center TLT 5d %}% five-session bond return. It received {Train N} training and {Test N} test days. The next absolute SPY move averaged {Next absolute move %}% on those test days; an unoccupied state has no such average.",
        1,
    ),
    "136_walkforward_probabilities": (
        "When a new block begins, discard any training row whose outcome date reaches the block’s first feature date. Refit both the scaler and the classifier, then freeze them while the next block’s features arrive. The reference probability is the up frequency in that same training set. A Brier loss is the average squared difference between probability and the 0/1 outcome. Dividing the model’s loss by the baseline’s loss before subtracting from one makes negative skill an explicit result, not a failed run.",
        "In fold {Fold}, the last training outcome was {Last training outcome}, before the {First test close} test start. Over {Test N} predictions the model scored {Model Brier}, versus {Baseline Brier} for the frozen historical frequency. Skill was {Skill %}%; positive favors the model, negative favors the baseline.",
        1,
    ),
    "51_log_compounding": (
        "`log1p(r)` takes the logarithm of the gross factor without first rounding it. "
        "Addition in log space corresponds to multiplication in wealth space; `expm1` takes "
        "you back to an ordinary holding-period return.",
        "For {Asset}, multiplying daily factors produces {Compounded %}%; converting the log "
        "sum produces {From log sum %}%.",
        1,
    ),
    "52_growth_drag": (
        "The geometric mean reproduces final wealth. The approximation divides the observed "
        "mean squared deviation by twice one plus the arithmetic daily mean. A positive residual "
        "means the approximation understated the exact effect of compounding.",
        "{Asset}: exact gap {Gap bp} bp versus approximate {Second-order gap bp} bp per day.",
        1,
    ),
    "53_payoff_expectancy": (
        "Clipping replaces the opposite sign with zero rather than removing it. "
        "Consequently each component uses the full sample count and their sum recovers the "
        "unconditional mean. Compare the break-even threshold only with the hit rate among "
        "nonflat days, since the two conditional payoff sizes exclude flat days.",
        "For {Asset}, wins contribute {Win contribution bp} bp and losses contribute {Loss "
        "contribution bp} bp per day. The nonflat hit-rate margin is {Hit vs break-even pp} pp.",
        1,
    ),
    "54_downside_deviation": (
        "`clip(upper=0)` retains the full denominator. Computing a standard deviation "
        "only on losing days would both center the losses and change the denominator; it "
        "estimates something else. Convert the 5% effective annual hurdle to a daily rate, "
        "then use that same rate for both excess return and shortfall.",
        "{Asset} has annualized downside deviation {Downside %}% at zero and "
        "{Downside at 5% hurdle %}% at the 5% annual hurdle.",
        1,
    ),
    "55_tail_losses": (
        "Negating returns puts losses on the positive side. The empirical quantile estimates a "
        "boundary; the tail mean uses actual observations that cross it. Ties can change the "
        "number of tail days.",
        "{Asset}: the threshold is {VaR 95 %}% and the mean loss across {Tail days} tail days is "
        "{Tail mean %}%.",
        1,
    ),
    "56_multiday_loss": (
        "A five-interval move requires six price observations. `idxmin` identifies the end, "
        "not the start, of the worst window. The disjoint comparison keeps every fifth end "
        "from the first eligible window. Fix this anchor before examining the path.",
        "For {Asset}, the worst rolling return is {Worst five %}% versus {Worst disjoint five %}% "
        "using the disjoint blocks.",
        1,
    ),
    "57_underwater_duration": (
        "Each non-underwater day increments the group identifier. A cumulative sum of "
        "the boolean underwater flag within that group counts uninterrupted "
        "observations, including an unfinished final episode.",
        "{Asset} spent up to {Longest spell} consecutive observations underwater; the "
        "ending spell is {Current spell}.",
        1,
    ),
    "58_ulcer_index": (
        "Square drawdown depths before averaging. Zero-depth marks stay in the overall "
        "denominator. To distinguish frequency from severity, calculate the share of "
        "marks underwater and the RMS depth only on those marks.",
        "{Asset} has an Ulcer Index of {Ulcer index %}% and a maximum depth of {Max depth %}%. "
        "{Underwater marks} of {Observed marks} marks are underwater, with conditional RMS "
        "depth {Underwater RMS depth %}%.",
        1,
    ),
    "59_serial_dependence": (
        "`shift(lag)` moves an earlier return onto today’s row. Correlation normalizes "
        "both scales; it is not the return you would earn by acting on a lag. Higher lags "
        "consume more leading rows. Both correlations use the same pairs; absolute "
        "returns keep magnitude and discard direction.",
        "At lag {Lag}, {Pairs} pairs produce signed correlation {Correlation} and "
        "absolute-return correlation {Absolute return correlation}.",
        1,
    ),
    "60_variance_ratio": (
        "Logs add exactly across time. Under uncorrelated, constant-variance increments the "
        "population benchmark is one. For each anchor, crop the remainder before computing "
        "either variance. The shifted anchor skips the first daily return.",
        "For {Asset}, the original {Complete blocks} blocks give ratio {Variance ratio}; "
        "the shifted {Shifted complete blocks} blocks give {Shifted variance ratio}.",
        2,
    ),
    "61_ewma_forecast": (
        "`alpha=1-lambda` gives the newest squared return its weight. The final shift matters: "
        "without it, the day being evaluated would already have moved its own forecast. "
        "Both decays use the same dates. Last input date is the prior observed close, "
        "while the absolute move describes the target date’s outcome.",
        "On {Date}, using data through {Last input date}, the 0.94 forecast is {Forecast daily %}% "
        "and the 0.98 forecast is {Slow forecast daily %}%.",
        1,
    ),
    "62_vol_clustering": (
        "Shift squared returns before computing either forecast. Score every later date with "
        "log forecast variance plus realized square divided by the forecast. Only the paired "
        "difference is invariant to the units used for both models. A negative difference favors EWMA.",
        "For {Asset}, {Scored dates} of {Evaluation dates} dates can be scored. EWMA minus "
        "expanding loss is {Paired difference}; the five-session block interval is "
        "[{Block 95% low}, {Block 95% high}].",
        1,
    ),
    "63_robust_scale": (
        "Center each asset at its median before taking the median absolute distance. The factor "
        "1.4826 puts MAD on the standard-deviation scale for normal data; it does not make the "
        "two estimates equal for a fat-tailed sample. Replace, rather than append, the last "
        "return so the sample size stays fixed.",
        "For {Asset}, the stress changes sample volatility by {Sample change pp} pp and MAD-based "
        "volatility by {MAD change pp} pp.",
        1,
    ),
    "64_partial_variance": (
        "A move twice as large contributes four times as much. The two partitions add to "
        "the total uncentered second moment; this is not a count of losing sessions or a "
        "decomposition around the sample mean. The down-day frequency times the squared "
        "down-day RMS gives the downside contribution per observation.",
        "For {Asset}, {Down days %}% down days contribute {Down share %}% of squared movement.",
        1,
    ),
    "65_bipower_proxy": (
        "A single unusually large return enters the quadratic sum squared but enters the "
        "bipower sum only multiplied by its neighbours. The π/2 factor calibrates products of "
        "independent absolute normal increments. Check the signed gap before reading the "
        "floored diagnostic as zero.",
        "{Asset} has quadratic variation {Quadratic}, bipower variation {Bipower}, and "
        "signed gap share {Signed gap share %}%.",
        1,
    ),
    "66_hac_precision": (
        "Each lag covariance receives less weight as its lag increases. Divide the long-run "
        "variance by the observation count before taking the square root. Here IID is the "
        "zero-lag calculation. Compare it with five and ten lags without changing estimate dates.",
        "For {Asset}, the standard errors are {IID SE bp}, {HAC SE bp} and {HAC 10-lag SE bp} bp "
        "at zero, five and ten lags, respectively.",
        1,
    ),
    "67_block_bootstrap": (
        "One randomly drawn start supplies a whole run of adjacent observations; modulo "
        "indexing wraps at the sample boundary. Each bootstrap path is trimmed to the "
        "original length. First require at least four complete block lengths in the source. "
        "Withholding intervals does not withhold the observed mean.",
        "With block length {Block}, {Complete blocks in sample} complete blocks support "
        "the classroom reporting rule when at least four are available. The interval width is {Width bp} bp.",
        2,
    ),
    "68_tail_dependence": (
        "First label extreme days separately for each asset. Restrict rows using the "
        "benchmark flag, then count each asset’s own flag in that subset. Conditioning is "
        "directional: exchanging the events changes the denominator. The independence reference "
        "uses each asset’s observed inclusive tail frequency, not a fixed 10%.",
        "For {Asset}, {Joint days} of {SPY tail days} benchmark tail days are joint "
        "extremes versus {Independent joint days} as the independence reference. The actual joint count "
        "is {Joint vs independent} times that reference.",
        3,
    ),
    "69_downside_beta": (
        "Recompute both covariance and benchmark variance after filtering. Dividing the "
        "downside covariance by the full-sample variance would not be the regression slope for "
        "the downside subsample. Flat benchmark returns enter the all-days fit but not the up or down fit. "
        "The ratio of mean returns divides the two subset means; it is not the fitted slope.",
        "The {Subset} subset uses {Pairs} observations with {SPY daily SD %}% daily benchmark dispersion, "
        "giving beta {Beta} and a mean-return ratio of {Mean return ratio}.",
        2,
    ),
    "70_hedge_validation": (
        "Freeze the estimated coefficient before inspecting the second half. Residual "
        "returns subtract beta units of benchmark return from the asset return. Lower "
        "dispersion is evidence about hedge effectiveness, not a return after funding.",
        "{Period}: hedge coefficient {Beta used} gives residual volatility {Residual vol "
        "%}% versus raw {Raw vol %}%.",
        2,
    ),
    "84_weight_drift": (
        "Equal initial dollars imply different unit counts, not equal shares. After rebasing, "
        "each sleeve’s value changes only with its own total-return proxy. Normalizing by the "
        "row total produces portfolio weights that still sum to one. The tilted run puts twice "
        "the initial dollars in TLT relative to each other holding, then rescales to the same total.",
        "{Asset} drifts {Drift pp} pp from an equal start and {Tilted drift pp} pp from the tilted start.",
        1,
    ),
    "85_rebalance_paths": (
        "The order of averaging and compounding is the experiment: average first for "
        "constant weights, compound first for drift. Both start at 100 and use identical "
        "asset observations. Value each return difference at buy-and-hold opening wealth, then "
        "add what the mix earns on the prior wealth gap. The chart samples already-computed paths.",
        "On {Date}, the wealth gap of {Mix minus hold} units comprises {Cumulative allocation effect} "
        "from allocation and {Cumulative compounding effect} from compounding earlier differences.",
        4,
    ),
    "86_inverse_vol_weights": (
        "Inversion gives larger preliminary allocations to lower standalone risks. "
        "Normalization makes the weights investable as a fully funded illustrative mix. "
        "This equalizes weight times standalone volatility, not covariance-based risk "
        "contributions in general.",
        "{Asset} has annualized volatility {Annual vol %}% and receives {Inverse vol %}% "
        "in the inverse-vol mix, but contributes {Inverse-vol risk share %}% of fitted portfolio risk.",
        1,
    ),
    "87_euler_risk": (
        "The covariance matrix times the weight vector gives covariance with the portfolio. "
        "Dividing by portfolio volatility yields marginal volatility; multiplying by the asset "
        "weight gives its Euler component. Signed components sum to total volatility.",
        "{Asset} has {Capital %}% of capital and {Risk share %}% of estimated portfolio "
        "volatility. Adding one weight point funded by the other sleeves changes volatility by "
        "{Funded shift exact pp} pp; the first-order estimate is {Funded shift estimate pp} pp.",
        1,
    ),
    "88_diversification_ratio": (
        "The numerator treats every risk as if it moved together. The denominator uses "
        "the actual off-diagonal covariance. A single-asset endpoint provides a check: "
        "its ratio should be one for a nonconstant return series. Under +1 correlation, "
        "both assets retain their sample volatility and the denominator equals the numerator.",
        "At {SPY weight %}% SPY, volatility goes from {Vol %}% to {Vol at +1 correlation %}% "
        "when only correlation changes.",
        3,
    ),
    "89_covariance_shrinkage": (
        "The diagonal target preserves each asset variance while attenuating "
        "off-diagonal terms. Tiny eigenvalues make inversion sensitive to small errors. "
        "The mixing fractions are fixed teaching choices, not Ledoit–Wolf estimates. In the "
        "separate synthetic columns, training alone sets both long-only allocations. In path 1 asset B "
        "is more volatile; in path 2 asset A is more volatile. The lower training condition number "
        "belongs to the same fit in both cases, but the later volatility ranking reverses.",
        "At {Shrinkage %}% shrinkage the estimated condition number is {Condition "
        "number}.",
        2,
    ),
    "90_pca_concentration": (
        "Use the same close-to-close returns in both fits. Correlation PCA standardizes each asset; "
        "covariance PCA keeps the original volatility scales. Rank eigenvalues from largest "
        "to smallest and normalize by their respective sums. The PC1 leads use absolute "
        "eigenvector coefficients and are blank when the top eigenvalues tie numerically.",
        "{Component} explains {Explained %}% of standardized variance versus "
        "{Covariance explained %}% of unscaled variance. These percentages have different denominators.",
        1,
    ),
    "91_min_variance": (
        "Substitute bond weight one minus stock weight into portfolio variance. Setting its "
        "derivative to zero gives (bond variance minus covariance) divided by the variance of "
        "the return difference. With one free dimension, clipping gives the exact constrained "
        "optimum. The 70% limit on each asset makes the feasible stock interval 30% to 70%.",
        "{Model}: {SPY %}% in SPY and {TLT %}% in TLT produce fitted volatility {Vol %}%, "
        "{Vol vs long only pp} pp versus the long-only minimum.",
        4,
    ),
    "92_equal_risk_budget": (
        "Holding other coordinates fixed reduces the first-order condition to a quadratic "
        "in one positive weight. Cycle until each unnormalized component \\(x_i(\\Sigma x)_i\\) matches "
        "its budget, then normalize capital. Relative risk shares are invariant to that "
        "common scaling. The first relative budget doubles before renormalization; change no "
        "covariance inputs. Confirm that the realized-in-fit shares match both sets of targets.",
        "{Asset} moves from {Capital %}% to {Tilted capital %}% of capital "
        "({Capital change pp} pp) to reach a {Tilted budget %}% tilted risk budget.",
        1,
    ),
    "93_stress_attribution": (
        "Summing each asset’s individual worst observation would generally combine "
        "incompatible dates. Multiplying contemporaneous returns by opening weights "
        "reconciles the components exactly with the selected portfolio loss.",
        "On {Stress date}, {Asset} contributes {Contribution pp} points to a portfolio "
        "return of {Portfolio return %}%.",
        1,
    ),
    "110_skip_month": (
        "Count intervals, not rows: 253 prices span 252 observations. Both measures use the same "
        "base, but the skipped measure ends at t−21. Ranking is cross-sectional on a single date; "
        "it is not a backtest. Multiply the skip and latest-period growth factors to recover the full score.",
        "At {As of}, {Asset} moves from rank {Full rank} to {Skip rank} when the latest "
        "{Latest 21 intervals %}% move is excluded.",
        1,
    ),
    "111_residual_momentum": (
        "The market response is frozen before scoring. The residual for each score date is "
        "actual QQQ return minus intercept minus beta times that day’s SPY return. Adding "
        "residuals measures cumulative unexpected return in arithmetic points, not "
        "compounded wealth. The invalid same-window fit uses scoring outcomes and cannot "
        "be interpreted as a signal even though its final residual sum is zero.",
        "Through {Date}, the model fitted through {Calibration end} gives residuals totaling "
        "{Residual sum pp} points.",
        5,
    ),
    "112_prior_zscore": (
        "Shifting before rolling prevents an outlier from enlarging the scale used to score "
        "itself. Subtracting the prior mean and dividing by the prior standard deviation "
        "produces a unitless surprise rather than a return percentage.",
        "On {Date}, the return of {Return %}% scores {Z score} against the reference ending "
        "{Prior reference end}; its self-included score is {Self-included z score}.",
        1,
    ),
    "113_trend_delay": (
        "One shift uses the decision close as the assumed fill; two shifts allow a full interval "
        "before the first earned return. Dropping warm-up jointly gives both curves identical "
        "evaluation dates. The first plotted point already includes its first earned return. "
        "The ledger retains every disagreement and identifies the prior closes used by each rule.",
        "Through {Date}, the immediate-close convention reaches {Idealized} and the delayed "
        "convention reaches {Delayed}.",
        1,
    ),
    "114_breakout_state": (
        "The channel excludes today’s close, so a strict break is possible. Forward-fill the "
        "decision event, not a missing price: no new event means the last state persists. The "
        "held exposure lags the decision to avoid same-close fills. The one-shot control uses "
        "the same delay but forgets the held state if the earlier close did not break the entry channel.",
        "On {Date}, end-of-day decision is {Decision} while exposure for the interval just "
        "ended is {Held for interval}.",
        1,
    ),
    "115_path_efficiency": (
        "The triangle inequality bounds the ratio between zero and one. Monotone paths reach "
        "one; a round trip can have near-zero efficiency despite a large travelled distance. "
        "Upward and downward distance add to total travel; twice the smaller distance cancels.",
        "{Asset} travelled {Travelled log %} log-percentage points, of which "
        "{Canceled log distance %} canceled. Path efficiency is {Efficiency}.",
        1,
    ),
    "116_rank_ic": (
        "Pearson correlation of average ranks is Spearman correlation. Rows are dates and the "
        "cross-section contains four ETFs. The future label begins at the next close; it is for "
        "evaluation, never for computing the rank. The invalid label takes one extra interval "
        "before entry. Both scores use the same assets and exit. Export all complete anchors, not just the preview.",
        "At {Signal date}, rank IC is {Rank IC}, scored from {Entry} through {Exit}.",
        1,
    ),
    "117_state_transitions": (
        "The threshold is learned before counting later transitions. Divide each row by "
        "the number of departures from its own prior state, not by all observations. The "
        "resulting probabilities describe classified states, not hidden Markov model "
        "posteriors. The two window lengths freeze their own medians on the same first 40 dates.",
        "From {Prior state}, the observed frequency of next-state High is {Next high %}% "
        "at 20 observations versus {5-observation next high %}% at five.",
        1,
    ),
    "118_event_study": (
        "The trigger compares the observed close with a threshold fixed before that move. "
        "Entering at the next close separates signal from outcome. Advancing the next eligible "
        "event date prevents two rows from claiming the same forward interval. Reconcile completed "
        "triggers to retained plus spacing exclusions, separately from triggers without an exit.",
        "After the {Trigger %}% trigger on {Event}, the forward window ending {Exit} returned "
        "{Forward %}%.",
        1,
    ),
    "119_factor_attribution": (
        "Multiplying each fitted coefficient by its own regressor mean yields a daily "
        "mean-return contribution. The intercept multiplies one. With an intercept, the "
        "in-sample residual mean is zero, so the contributions reconcile to QQQ’s mean up "
        "to rounding. Both bases span the same fitted returns but can attribute the mean differently.",
        "The {Term} term contributes {Mean contribution bp} bp; the corresponding alternate term "
        "{Alternate term} contributes {Alternate contribution bp} bp.",
        1,
    ),
    "120_forecast_holdout": (
        "Both model coefficients and the reference mean stay frozen on the test set. "
        "Relative R² can be negative: that means squared errors exceed the benchmark’s, not "
        "that the calculation is broken. The fitted outcome mean of the evaluation split "
        "can define a descriptive R² but is not a benchmark available in advance.",
        "For {Split}, {N} model errors yield RMSE {RMSE bp} bp versus {Baseline RMSE bp} bp "
        "for the baseline.",
        1,
    ),
    "121_rolling_origin": (
        "Forecasts update within each test fold as outcomes become known. A fold groups "
        "errors for reporting; it does not freeze the model for 63 sessions. Include the "
        "partial final fold and weight each pooled error by its number of predictions.",
        "The fold beginning {Fold start} has {N} predictions and expanding-mean MAE of "
        "{Expanding MAE bp} bp. Through that fold, {Pooled N} predictions contribute to the "
        "{Pooled expanding MAE bp} bp pooled expanding-mean error.",
        1,
    ),
    "122_purged_labels": (
        "Sorting by feature date alone is insufficient when a label spans multiple sessions. "
        "Here the training outcome must be known strictly before the first validation signal. "
        "Separate labels purged at or beyond the boundary from pre-test signals whose "
        "forward horizon cannot be observed at all in the tape.",
        "At horizon {Horizon}, the split at {First test date} has {Candidate signals} earlier "
        "signals: {Safe count} usable, {Purged} observed but purged, and {Unavailable label} "
        "without an observed label.",
        3,
    ),
    "123_block_placebo": (
        "Flipping a whole ten-session block preserves its internal structure. The two-sided "
        "comparison uses absolute mean differences and a plus-one finite-simulation "
        "correction. The null assumes block signs can be exchanged; it is not a generic test "
        "of all forms of predictability.",
        "The {Statistic} value is {Mean bp} bp; the block sign experiment uses {Blocks} "
        "blocks.",
        2,
    ),
    "126_drift_turnover": (
        "`q.account()` starts in cash. Between orders each weight grows with its asset and is "
        "divided by gross portfolio growth. A constant target therefore requires corrective "
        "trades even when successive target vectors are identical. Both methods include the "
        "initial purchase. Read bought plus sold as total risky notional, the lesser leg "
        "as matched buy/sell notional, and bought minus sold as cash drawn before fees. "
        "The optional synthetic execution case separates desired, submitted and filled amounts. "
        "The order cap only limits submitted risky notional; it does not guarantee a filled allocation.",
        "On {Date}, drift-aware trading uses {Drift-aware traded %}% of wealth versus "
        "{Target-change proxy %}% from target changes alone. Buys are {Bought %}%, sales "
        "are {Sold %}%, matched notional is {Matched buy/sell %}%, and the net cash draw "
        "is {Net cash draw %}%.",
        2,
    ),
    "127_cost_sensitivity": (
        "The input fee is one-way: a purchase and a sale are each charged. Deduct "
        "proportional fees before applying the period return, then compound net factors. "
        "Fees paid use the net opening balance each session. The return those fees would "
        "have earned may be positive or negative; add it to cash fees to reconcile terminal drag. "
        "The sum of traded fractions uses changing wealth bases, not initial-dollar turnover.",
        "With {Fee bp} bp one-way fees, gross return is {Gross return %}% and net return is "
        "{Net return %}%. The gap combines {Fees paid per 100} in cash fees and "
        "{Foregone P&L per 100} in foregone investment P&L, per 100 starting units.",
        3,
    ),
    "128_capped_vol_target": (
        "Exposure equals target volatility divided by estimated asset volatility, capped "
        "at 100%. Two shifts place a full close between the risk estimate and earned "
        "return. The mean sizing estimate averages the volatility forecast after scaling "
        "by each session’s exposure; it is not the volatility of realized returns. A positive "
        "estimate below 10% needs leverage to reach target; zero estimates are counted "
        "separately. Both policies drop the same warm-up dates.",
        "{Policy} has {Mean exposure %}% average exposure and {Realized vol %}% realized "
        "annualized volatility, against {Mean sizing estimate %}% mean sizing-time volatility.",
        2,
    ),
    "71_var_exceptions": (
        "Shift losses before computing the rolling quantile so an exception cannot raise its "
        "own threshold. The denominator counts forecasts, not the whole price history; "
        "calibration means an approximate 5% breach frequency, not exactly five per hundred. "
        "Compare next-row breach rates after a breach and after a nonbreach; read each rate "
        "with its own adjacent-pair denominator, not the full forecast count.",
        "{Asset} breaches on {Exceptions} of {Forecasts} evaluated days, or {Observed %}%. "
        "Of {Pairs after breach} eligible pairs that start with a breach, "
        "{Breaches after breach} also end with a breach.",
        1,
    ),
    "124_frozen_selection": (
        "The common warm-up keeps the longest lookback from receiving a different training "
        "period. Select by compounded training wealth through the fixed calendar cutoff, "
        "using the shorter lookback for exact ties. Appending observations must not move the cutoff. "
        "Reporting the best test candidate would spend the holdout a "
        "second time.",
        "{Period} uses the frozen {Lookback}-session lookback from {Start} through {End}; "
        "rule return is {Rule return %}%.",
        2,
    ),
    "129_walkforward_audit": (
        "At return row i the training slice ends at \\(i-2\\): 63 known returns, then one "
        "observation left out before the earned interval. Targets are sparse; between "
        "trades the shared accountant lets weights drift. Both books start in cash, pay "
        "the same fee rate on each trade, and compute drawdown against initial wealth "
        "as well as later peaks.",
        "{Policy}: {Rebalances} scheduled allocations through {Through} produce {Net %}% "
        "net return and a worst drawdown of {Worst drawdown %}%.",
        1,
    ),
}

QUANT_VIEWS = {
    106: (
        "bars",
        "What followed the five closest historical sessions?",
        "Neighbor date",
        ("Next SPY %", "Forecast %"),
        "Next-session SPY return · %",
        "The first bar is each analogue’s actual next return. The second repeats their common mean: it is one query forecast, not five independent forecasts.",
    ),
    107: (
        "bars",
        "Does regularization reduce error on later dates?",
        "Forecast",
        ("MAE pp", "RMSE pp"),
        "Return forecast error · pp",
        "Compare like colors across methods. Shorter is better. Both measures are in percentage points, not portfolio returns.",
    ),
    108: (
        "bars",
        "Probability forecast versus observed frequency",
        "Band",
        ("Mean forecast %", "Observed up %"),
        "Probability or observed frequency · %",
        "Equal-length bars mean average agreement within a band. Check Days below: a measured 0% differs from a band with no observations.",
    ),
    109: (
        "bars",
        "How far off was the typical move-size forecast?",
        "Forecast",
        ("MAE pp",),
        "Absolute error of move size · pp",
        "Compare errors on identical dates. A lower bar means more accurate magnitude forecasts, not a better directional call.",
    ),
    110: (
        "bars",
        "What happened after assignment to each state?",
        "State",
        ("Next absolute move %",),
        "Mean next-session absolute SPY return · %",
        "Labels refer to the training centers. Bar lengths are later outcomes that played no role in learning or naming those centers.",
    ),
    111: (
        "bars",
        "Compare individual folds with pooled Brier skill",
        "Fold",
        ("Skill %",),
        "Brier skill relative to training frequency · %",
        "Zero is a tie; negative is worse than the base rate. The final block can be shorter. Pooled divides observation-weighted losses; it is not another fold.",
    ),
    51: (
        "bars",
        "Reconcile log returns with compounded wealth",
        "Asset",
        ("Sum of daily %", "Compounded %", "From log sum %"),
        "Window return · %",
        "The two compounded estimates should coincide. The arithmetic sum is a foil, not another wealth "
        "estimate.",
    ),
    52: (
        "bars",
        "Measure the arithmetic–geometric growth gap",
        "Asset",
        ("Gap bp", "Second-order gap bp"),
        "Observed growth gap · bp per day",
        "Compare the exact and approximate gaps for each asset; similar bars in this sample do not guarantee accuracy for large moves.",
    ),
    53: (
        "bars",
        "Decompose mean return into wins and losses",
        "Asset",
        ("Win contribution bp", "Loss contribution bp"),
        "Contribution to mean daily return · bp",
        "Positive and negative components offset. Their signed sum is the sample mean.",
    ),
    54: (
        "bars",
        "Estimate zero-target downside deviation",
        "Asset",
        ("Downside %", "Downside at 5% hurdle %"),
        "Annualized downside deviation · %",
        "Raising the hurdle cannot reduce downside deviation on the same dates. Total volatility in the table does not use a target.",
    ),
    55: (
        "bars",
        "Separate historical VaR from expected shortfall",
        "Asset",
        ("VaR 95 %", "Tail mean %"),
        "One-day loss · %",
        "Compare a loss threshold with the average severity in its observed tail. Neither is a maximum "
        "possible loss.",
    ),
    56: (
        "bars",
        "Measure the worst five-session holding period",
        "Asset",
        ("Worst five %", "Worst disjoint five %"),
        "Worst five-interval return · %",
        "Disjoint blocks are a subset, so their worst loss cannot exceed the rolling worst loss.",
    ),
    57: (
        "bars",
        "Count consecutive sessions below a peak",
        "Asset",
        ("Longest spell", "Current spell"),
        "Underwater sessions · count",
        "Duration and depth answer different questions. Zero current duration means the final price is at a "
        "sample high.",
    ),
    58: (
        "bars",
        "Measure persistent drawdown with the Ulcer Index",
        "Asset",
        ("Ulcer index %", "Max depth %"),
        "Drawdown magnitude · %",
        "One bar summarizes all daily depths; the other selects a single worst depth.",
    ),
    59: (
        "bars",
        "Read a return autocorrelation profile",
        "Lag",
        ("Correlation", "Absolute return correlation"),
        "Sample autocorrelation",
        "Compare both coefficients on matched dates. Absolute-return persistence says nothing by itself about direction.",
    ),
    60: (
        "bars",
        "Test variance scaling across disjoint blocks",
        "Asset",
        ("Variance ratio", "Shifted variance ratio"),
        "Five-day variance / scaled daily variance",
        "Compare both anchors with one. A change between them shows sensitivity to how the same series is grouped.",
    ),
    61: (
        "lines",
        "Forecast next-session risk with EWMA",
        "Date",
        ("Forecast daily %", "Slow forecast daily %", "Absolute move %"),
        "Daily scale · %",
        "Both forecasts use only prior observations. Compare 0.94 and 0.98 on the same dates; neither is annualized.",
    ),
    62: (
        "bars",
        "Did recent moves improve the variance forecast?",
        "Asset",
        ("Paired difference",),
        "Mean QLIKE: EWMA minus expanding",
        "Below zero favors EWMA on the same outcome dates. Check the paired block interval in the result table.",
    ),
    63: (
        "bars",
        "Compare robust and conventional volatility",
        "Asset",
        ("Sample change pp", "MAD change pp"),
        "Change in annualized dispersion · pp",
        "Compare the effect of replacing the same final observation, not which estimate is universally correct.",
    ),
    64: (
        "bars",
        "Split the daily second moment by sign",
        "Asset",
        ("Down share %", "Down days %"),
        "Share of squared moves or observed days · %",
        "The bars use different denominators. Compare frequency with the contribution to squared moves.",
    ),
    65: (
        "bars",
        "Contrast quadratic and bipower variation",
        "Asset",
        ("Quadratic", "Bipower"),
        "Sum of squared log-return units",
        "Both estimates cover the same observation window; neither bar is an annualized percentage.",
    ),
    66: (
        "bars",
        "Estimate uncertainty in mean returns with HAC",
        "Asset",
        ("IID SE bp", "HAC SE bp", "HAC 10-lag SE bp"),
        "Standard error of daily mean · bp",
        "Changing the number of lags changes the standard error, not the estimated mean or the volatility of a single day.",
    ),
    67: (
        "bars",
        "Bootstrap an interval for mean daily return",
        "Block",
        ("Lower bp", "Upper bp"),
        "Percentile endpoints for daily mean · bp",
        "Read each pair as two interval endpoints, not as two forecasts of tomorrow’s return.",
    ),
    68: (
        "bars",
        "Measure co-exceedance in the lower tail",
        "Asset",
        ("Conditional %", "Unconditional %"),
        "Fraction of sessions · %",
        "SPY conditioned on itself is a useful sanity check. For peers compare the conditional proportion with "
        "their ordinary tail frequency.",
    ),
    69: (
        "bars",
        "Compare benchmark sensitivity on up and down days",
        "Subset",
        ("Beta",),
        "QQQ return per unit SPY return",
        "Compare slopes alongside their sample counts. Different benchmark ranges change precision.",
    ),
    70: (
        "bars",
        "Test a fitted hedge ratio out of sample",
        "Period",
        ("Raw vol %", "Residual vol %"),
        "Annualized return dispersion · %",
        "Look for a reduction on the holdout row rather than relying on the fit-period improvement.",
    ),
    71: (
        "bars",
        "Follow buy-and-hold weight drift",
        "Asset",
        ("Drift pp", "Tilted drift pp"),
        "Change in portfolio weight · pp",
        "Compare changes from each portfolio’s own starting weights. Neither change requires a trade.",
    ),
    72: (
        "lines",
        "Compare constant mix with buy and hold",
        "Date",
        ("Constant mix", "Buy and hold"),
        "Wealth index · initial 100",
        "Both portfolios see the same four paths. Only the weight maintenance rule differs.",
    ),
    73: (
        "bars",
        "Allocate by inverse standalone volatility",
        "Asset",
        ("Equal weight %", "Inverse vol %"),
        "Illustrative capital weight · %",
        "Compare capital allocations only. Correlations do not enter the inverse-volatility rule.",
    ),
    74: (
        "bars",
        "Decompose portfolio volatility by asset",
        "Asset",
        ("Capital %", "Risk share %"),
        "Share of capital or volatility · %",
        "Equal capital does not guarantee equal contribution. A negative risk share can arise from hedging "
        "exposure.",
    ),
    75: (
        "bars",
        "Quantify diversification at several stock weights",
        "SPY weight %",
        ("Vol %", "Vol at +1 correlation %"),
        "Annualized portfolio volatility · %",
        "Compare the same allocations with and without the +1 correlation stress. Endpoints cannot diversify.",
    ),
    76: (
        "bars",
        "Stabilize a covariance matrix by shrinkage",
        "Shrinkage %",
        ("Condition number",),
        "Largest / smallest covariance eigenvalue",
        "Large ratios signal sensitivity to inversion. Lower is numerically easier, not necessarily more "
        "predictive.",
    ),
    77: (
        "bars",
        "Measure concentration in principal components",
        "Component",
        ("Explained %", "Covariance explained %"),
        "Share of each model’s total variance · %",
        "Compare both fits for a given component. Use the table’s cumulative columns for the retained subspace.",
    ),
    78: (
        "bars",
        "Solve a two-asset minimum-variance allocation",
        "Model",
        ("SPY %", "TLT %"),
        "Estimated portfolio weight · %",
        "The long-only row always lies within the feasible interval. If it equals the unconstrained row, no "
        "boundary binds.",
    ),
    79: (
        "bars",
        "Solve equal risk budgets with correlated assets",
        "Asset",
        ("Capital %", "Tilted capital %"),
        "Capital allocation · %",
        "Compare capital across the two risk budgets. Use the table to verify fitted risk shares against each target.",
    ),
    80: (
        "bars",
        "Attribute a portfolio’s worst observed session",
        "Asset",
        ("Contribution pp",),
        "Contribution to stress-day return · pp",
        "Positive sleeves offset rather than add to the portfolio loss. All bars refer to one date.",
    ),
    81: (
        "bars",
        "Rank trailing momentum without the latest month",
        "Asset",
        ("Full year %", "Skip month %"),
        "Trailing adjusted return · %",
        "Rows follow skip-month rank. The bars have a common starting price but different endpoints.",
    ),
    82: (
        "lines",
        "Strip out market exposure before scoring momentum",
        "Date",
        ("Raw sum pp", "Residual sum pp", "Invalid same-window sum pp"),
        "Cumulative arithmetic return points",
        "The invalid fit sees scoring outcomes, so its endpoint of zero is a mathematical artifact.",
    ),
    83: (
        "lines",
        "Standardize a move against a prior-only baseline",
        "Date",
        ("Z score", "Self-included z score"),
        "Sample standard deviations from reference mean",
        "Only the prior-only reference excludes the move being scored. Both scores require observing the current return.",
    ),
    84: (
        "lines",
        "Measure the effect of a close-to-close execution delay",
        "Date",
        ("Idealized", "Delayed"),
        "Wealth from 100 before first evaluation interval",
        "Both paths use the same sample. Between wealth snapshots, all intervals with differing exposure are retained.",
    ),
    85: (
        "lines",
        "Build a stateful breakout with separate exits",
        "Date",
        ("Held for interval", "One-shot held"),
        "Exposure · 0 cash, 1 invested",
        "Both exposures use the same delay. When the one-shot flag falls back to zero, the stateful rule can still hold.",
    ),
    86: (
        "bars",
        "Separate net movement from distance travelled",
        "Asset",
        ("Efficiency",),
        "Absolute net movement / path length",
        "Near one indicates a direct path, not necessarily an upward one. Read the signed move separately.",
    ),
    87: (
        "lines",
        "Evaluate a signal with cross-sectional rank IC",
        "Signal date",
        ("Rank IC", "Invalid early-start IC"),
        "Cross-sectional rank correlation",
        "Compare the actionable evaluation window with the invalid one. Positive rank IC need not mean positive returns.",
    ),
    88: (
        "bars",
        "Estimate empirical volatility-state transitions",
        "Prior state",
        ("Next high %", "5-observation next high %"),
        "Conditional frequency of next-state High · %",
        "The bars use identical dates but each model defines its own states. Use the table to check denominators.",
    ),
    89: (
        "events",
        "Study non-overlapping selloff events",
        "Event",
        ("Forward %",),
        "Subsequent five-session return · %",
        "Each bar is one eligible event outcome. The event-day loss itself is not included.",
    ),
    90: (
        "bars",
        "Attribute ETF returns with a multi-factor regression",
        "Term",
        ("Mean contribution bp", "Alternate contribution bp"),
        "Contribution to mean daily QQQ return · bp",
        "In the second series the SPY row represents SPY minus TLT. Both sets sum to the same daily mean.",
    ),
    91: (
        "bars",
        "Distinguish training fit from holdout skill",
        "Split",
        ("RMSE bp", "Baseline RMSE bp"),
        "One-day forecast error · bp",
        "Lower error is better; compare the Test pair rather than selecting from the training fit.",
    ),
    92: (
        "bars",
        "Audit expanding-window forecast errors by fold",
        "Fold start",
        ("Expanding MAE bp", "Zero MAE bp"),
        "Mean absolute forecast error · bp",
        "Compare two methods on exactly the same sessions within each fold.",
    ),
    93: (
        "bars",
        "Purge labels that cross a validation boundary",
        "Horizon",
        ("Purged",),
        "Removed training labels · count",
        "Longer forward windows straddle the same boundary more often. Inspect both counts before fitting a "
        "model.",
    ),
    94: (
        "bars",
        "Compare active timing returns with a block sign placebo",
        "Statistic",
        ("Mean bp",),
        "Mean daily active return · bp",
        "Compare the observed value with the simulated endpoints. These are placebo statistics, not projected "
        "returns.",
    ),
    95: (
        "lines",
        "Measure trading against drifted holdings",
        "Date",
        ("Drift-aware traded %", "Target-change proxy %"),
        "Risky notional traded / wealth · %",
        "The first purchase uses 100% notional. Compare later rows to see what target differences miss.",
    ),
    96: (
        "bars",
        "Stress a rebalancing rule with one-way costs",
        "Fee bp",
        ("Drag pp",),
        "Full-window gross minus net · pp",
        "Zero fees should give zero drag. Cost scenarios are assumptions, not observed broker quotes.",
    ),
    97: (
        "bars",
        "Audit a lagged, unlevered volatility target",
        "Policy",
        ("Realized vol %", "Target %"),
        "Annualized volatility · %",
        "Only the managed policy targets 10%. The passive row has no target; both realized risks use the same eligible sessions.",
    ),
    98: (
        "bars",
        "Backtest rolling historical VaR exceptions",
        "Asset",
        ("Observed %", "Nominal %"),
        "One-day exception frequency · %",
        "Compare observed breach frequency with the nominal tail probability, using the forecast count as "
        "context.",
    ),
    99: (
        "bars",
        "Select a lookback before opening the holdout",
        "Period",
        ("Rule return %", "Passive return %"),
        "Within-block cumulative return · %",
        "Compare strategy with passive inside each block. The blocks have different lengths, so do not compare "
        "raw totals across blocks.",
    ),
    100: (
        "bars",
        "Capstone: audit a walk-forward ETF allocation",
        "Policy",
        ("Gross %", "Net %"),
        "Evaluated-window cumulative return · %",
        "Compare gross to net within a policy, then net to net across policies. Both start on the same return "
        "date.",
    ),
}

QUANT_VIEWS = {new_id(original): spec for original, spec in QUANT_VIEWS.items()}
