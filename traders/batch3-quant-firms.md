# Batch 3 — Quant Firms & Systematic Masters

> Educational research, not financial advice. No profit is promised; leveraged trading can lose everything.
> Labels: **Verified** = documented in cited source · **Reported** = press/secondary figures, fund does not publish audited data · **Hypothesis** = inference/transfer idea to test · **Recommendation** = rule for MaFin.
> Core lesson of this batch: the edge is never one signal. It is **data + validation + diversification across many small bets + hard risk stops + surviving financing stress**. Every firm below either built those, or nearly died lacking one.

---

## 1. Jim Simons — Renaissance Technologies / Medallion

- **Verified record:** Medallion (employee-only fund) averaged ~66% gross / ~39% net per year 1988–2018, ~$104.5B trading profits, per Gregory Zuckerman's *The Man Who Solved the Market* appendix; compound gross ~63.3%/yr; no negative gross year (1989 slightly negative net). Caveat: closed fund, figures are book/press reconstructions, not audited public disclosures; capacity-capped ~$10B and profits paid out — the return was never scalable to outside money. Sources: https://moneyscience.org/articles/medallion-fund.php · https://www.cornell-capital.com/uploads/papers/medallion-fund.pdf
- **Famous real trades/strategies:** Thousands of short-horizon, model-driven long/short positions across futures then equities; statistical arbitrage / pattern recognition, no fundamental story per trade. Reported market beta near −1 to 0 — it did not bet on rising markets.
- **Principles:** Hire scientists, not traders; clean decades of data before modelling; a tiny edge repeated millions of times beats a big conviction bet; capacity discipline (close the fund, return profits); secrecy.
- **Failures:** Aug 2007 "quant quake": Medallion down ~$1B (~20%) in a week, Simons overrode the model and cut positions; fund recovered and ended 2007 strongly positive. The outside-money fund RIEF (2005) fell ~16% in 2008, −6.2% in 2009, max drawdown ~−35.7% (May 2007–Apr 2009), and compounded below the S&P 500 — proof the Medallion edge did not scale/transfer to a long-biased institutional product. Sources: https://www.tapereader.us/blog/jim-simons · https://www.institutionalinvestor.com/article/2bswms7wco7as686o8ikg/portfolio/renaissances-medallion-fund-surged-76-in-2020-but-funds-open-to-outsiders-tanked
- **Transfer to MaFin/BTC (Hypothesis):** MaFin's problem is the opposite of Medallion: few trades (24 in best backtest) vs thousands. Edge claims need trade count. Treat every MaFin signal family as one small bet among many; measure hit-rate × payoff over ≥200 non-overlapping trades before sizing up. Capacity is not MaFin's constraint; statistical power is.
- **Testable rule (Recommendation):** No signal family gets >0.25% risk until it has ≥200 non-overlapping OOS/paper trades with positive expectancy after 1.5× friction; report expectancy CI, not just total R.

## 2. Robert Mercer — Renaissance (co-CEO 2010–2017)

- **Verified record:** IBM speech-recognition researcher; hired with Peter Brown in 1993; together built the equity statistical-arbitrage system that transformed Medallion; co-CEO 2010, stepped down end of 2017 amid political-donation controversy. Sources: https://en.wikipedia.org/wiki/Peter_Fitzhugh_Brown · https://brokersdb.com/learn/renaissance-technologies-medallion-fund
- **Famous real trades/strategies:** Hidden-Markov / statistical pattern models from speech recognition applied to equity prices — signal extraction from noise at scale, thousands of instruments.
- **Principles:** Import methods from adjacent hard sciences; let data speak, don't impose economic stories; monolithic integrated system (all signals + portfolio constraints in one optimizer, 1995).
- **Failures:** The first equity system lost money live for ~2 years due to software bugs (found by David Magerman, one in Mercer's own code) — model right, implementation wrong. Aug 2007 he argued to hold/add while Simons cut; override debate unresolved — risk survival won. Sources: https://completetradersedge.com/renaissance-technologies-medallion-fund-history/ · https://www.tapereader.us/blog/jim-simons
- **Transfer to MaFin (Hypothesis):** MaFin already mirrors this (HMM regime + optimizer), and already suffered the same failure class: direction-blind PAC trigger, np.clip crash at FIRE moment, circular MC EV. Implementation bugs are alpha killers equal to bad models.
- **Testable rule (Recommendation):** Every engine change ships with a regression test that would have caught the last bug (e.g. bearish marubozu must not confirm LONG; limit-zone fill must not crash) — CI gate before any backtest is trusted.

## 3. Peter Brown — Renaissance (CEO)

- **Verified record:** IBM speech group (alignment models, Baum–Welch/HMM lineage via Lenny Baum); joined Renaissance 1993 at double salary; co-CEO 2010, sole CEO after Mercer's 2017 resignation. Source: https://en.wikipedia.org/wiki/Peter_Fitzhugh_Brown
- **Famous real trades/strategies:** Same equity stat-arb build as Mercer; real-time data processing infrastructure; hiring scientists (Magerman 1995).
- **Principles:** Infrastructure is strategy (data cleaning vs independent sources, exchange logs, newspaper archives); one integrated portfolio system, not siloed signals; long research horizons before live money.
- **Failures:** Same 1993–95 losing equity system and 2007 quant quake as above; RIEF's mediocre outside-money record under his tenure shows even Renaissance could not bottle Medallion for institutions.
- **Transfer to MaFin (Hypothesis):** MaFin's data layer is its weakest link (Binance geo-block, derivatives history capped ~29d, stale/cross-symbol report risk). Brown's lesson: spend on data integrity checks before new signals.
- **Testable rule (Recommendation):** Reject any signal if candle/report age >1 timeframe or symbol/interval metadata mismatches; log data-coverage % per run and void backtests below 95% expected bars.

## 4. Ed Thorp — Princeton/Newport Partners, Ridgeline

- **Reported record:** Princeton/Newport (1969–1988) ~19.1% gross / ~15.1% net annualized, 227 winning months vs 3 losing (each <1%), no losing year; flat on 19 Oct 1987 crash day. Caveat: Thorp's own figures / Schwager, no audited public statement. Later stat-arb (1992–2002) ~20% net to investors per his own paper. Sources: https://www.tapereader.us/blog/ed-thorp · https://www.collateral.com/blog/edward-thorp-hedge-fund-edge-decay
- **Famous real trades/strategies:** Convertible-bond/warrant arbitrage: buy underpriced convertible, short delta-hedged stock, rebalance — delta hedging before Black–Scholes was published; blackjack card counting with Kelly sizing before that.
- **Principles:** Measure the edge, hedge away everything that isn't the edge, bet a *fraction* of Kelly (estimation error kills full Kelly); hundreds of positions; edge has a half-life — when everyone can price it, it's gone.
- **Failures:** Princeton/Newport closed 1988–89 under RICO-investigation pressure from the Drexel circle (not edge failure, but firm death anyway); convertible edge decayed as pricing models commoditized. Source: https://www.collateral.com/blog/edward-thorp-hedge-fund-edge-decay
- **Transfer to MaFin (Hypothesis):** MaFin currently sizes by fixed tiers (1.0%/0.35%) with invented EV priors — anti-Thorp. Size should follow measured edge: fraction-Kelly from OOS win-rate/payoff, capped by the 0.5–1% risk rule; zero measured edge ⇒ zero size.
- **Testable rule (Recommendation):** risk% = min(0.5%, 0.25 × Kelly) where Kelly uses OOS-only win rate and avg win/loss; recompute monthly; if OOS expectancy CI includes 0, size = paper only.

## 5. David Shaw — D.E. Shaw & Co.

- **Reported record:** Founded 1988 with ~$28M; Composite Fund ~12.9% net annualized since 2001, Oculus (macro) ~14.4% since 2004 (reported, through 2025); Composite's only losing year 2008 (~−9.8%). Among top lifetime net-gain managers per LCH. Caveat: press-reported, firm publishes little. Sources: https://www.equationseries.com/books/trading/companies/d-e-shaw/ · https://www.edgepedia.org/d-e-shaw-and-co
- **Famous real trades/strategies:** Computational equity statistical arbitrage (short-horizon mean reversion), convertible arb, fixed-income relative value; later multi-strategy mix of systematic + discretionary + hybrid.
- **Principles:** Computing power + research culture as moat; when an edge decays (copied), broaden into new strategy families instead of levering the old one; return profits to keep funds tradeable size.
- **Failures:** 1998: Asian crisis + Russia default; capital collapsed $1.7B → $460M, headcount 540 → ~180, BankAmerica alliance losses (~$372M charge at the bank). 2008 credit losses + redemption gate. Sources: https://navnoorbawa.substack.com/p/de-shaws-1998-crisis-how-a-372-million · https://quartr.com/insights/company-research/de-shaw-and-co-inside-the-quiet-giant-of-quant-finance
- **Transfer to MaFin (Hypothesis):** Single-regime dependence (bear shorts = 80% of best backtest profit; range loses) is Shaw-1998 in miniature. MaFin needs strategy families that pay in different regimes, or explicit stand-aside in the losing regime (already partly there).
- **Testable rule (Recommendation):** Report P&L by regime bucket every run; any bucket with negative OOS expectancy over ≥50 trades is auto-disabled (as range fades now are) until it re-passes OOS.

## 6. Cliff Asness — AQR

- **Verified/Reported record:** AQR founded 1998; factor research (value, momentum, carry, defensive) peer-reviewed: Asness–Moskowitz–Pedersen "Value and Momentum Everywhere" (J. Finance 2013) — value/momentum premia across 8 markets, correlation ≈ −0.6, 50/50 mix steadier than either. Simulated 4-style composite Sharpe 1.74 gross (1990–2013, backtest, not fund returns). Caveat: post-publication decay — "everywhere" combo Sharpe ~0.20 since 2013 in independent replication; value long-short negative since 2010. Sources: https://copiocapital.com/blog/cliff-asness-aqr-diversification-strategy · https://alphaarchitect.com/value-momentum-everywhere/
- **Famous real trades/strategies:** Diversified factor harvesting, risk parity, time-series momentum (managed futures, Moskowitz–Ooi–Pedersen 2012, 58 futures).
- **Principles:** Combine negatively-correlated return streams; publish research and accept decay; diversify across markets, not just assets; costs and crowding are part of the factor.
- **Failures:** "Quant winter" 2018–2020: value drawdown, Absolute Return fund >30% peak-to-trough (reported), AUM roughly halved with outflows; Asness raised value weight into the drawdown (spread-widening thesis) — eventually vindicated partially, painful meanwhile. Source: https://www.navnoorbawaresearch.com/p/inside-aqr-capital-management-how
- **Transfer to MaFin (Hypothesis):** MaFin's three engines mostly read the same trend/efficiency inputs (double-counting, correlation ≈ 1 in stress). Add a genuinely diversifying stream (e.g. funding-rate carry, basis, cross-sectional momentum across perps) or admit it's one bet.
- **Testable rule (Recommendation):** Measure correlation of daily P&L between MaFin signal families OOS; families with correlation >0.7 count as one risk bucket for sizing.

## 7. Ken Griffin — Citadel

- **Reported record:** Wellington ~19.5% annualized net 1990–2024 (bond prospectus/press, not publicly audited); most profitable hedge-fund manager on record by lifetime net gains (~$90B to end-2025, LCH reported); 2022 ~+38.1%. Sources: https://www.tapereader.us/blog/ken-griffin · https://www.equationseries.com/books/trading/companies/citadel-llc/
- **Famous real trades/strategies:** Multi-strategy pods (equities, fixed income/macro, commodities, credit, quant) under central risk; buying distressed books others must sell (Amaranth energy 2006, Sowood credit 2007); convertible arbitrage origins.
- **Principles:** The firm is the edge: central risk system, factor limits, automatic cutbacks after losses; financing/liquidity is the existential risk, not signal quality; many small hedged bets.
- **Failures:** 2008: flagship funds −55%, ~7:1 leverage, redemptions gated ~10 months, near-death; recovery to high-water mark took until 17 Jan 2012 (+62% in 2009). Lesson he states: a non-bank must not fund itself like a bank. Sources: https://www.tapereader.us/blog/ken-griffin · https://wiki-gateway.eudic.net/wikipedia_en/Citadel_LLC.html
- **Transfer to MaFin (Hypothesis):** BTC perps financing = funding rate + liquidation price + exchange outage. MaFin has no liquidation-distance check, no funding cost in sim, no kill switch. Griffin's lesson maps directly.
- **Testable rule (Recommendation):** Block any trade whose liquidation price is <2× stop distance away, and charge 8h funding carry in every backtest trade held across a funding timestamp.

## 8. Steve Cohen — SAC Capital / Point72

- **Reported record:** SAC ~30% net annualized 1992–2013 at 3-and-50 fees (press/Wikipedia; no audited public composite; private series reconstruction ~26.5% CAGR). Point72 successor multi-manager, ~17.5% reported 2025. Sources: https://en.wikipedia.org/wiki/SAC_Capital_Advisors · https://www.equationseries.com/books/trading/companies/point72-sac/
- **Famous real trades/strategies:** Information-speed equity trading: many PMs, rapid idea turnover, trading around catalysts/earnings with hard risk limits per book; later Cubist systematic.
- **Principles:** Edge = speed + breadth of information processing; pay for performance; cut losers fast. (The legitimate half of the lesson.)
- **Failures:** SAC entities pleaded guilty Nov 2013 to securities/wire fraud (insider trading by employees, e.g. Martoma Elan/Wyeth ~$275M profit/avoided loss), $1.8B total penalties, banned from outside money; Cohen not criminally charged, SEC supervisory bar 2016. The firm died from compliance failure, not P&L. Sources: https://en.wikipedia.org/wiki/SAC_Capital_Advisors · https://investingcannon.abhishek-garg.com/investors/068-steven-cohen
- **Transfer to MaFin (Hypothesis):** Two lessons: (1) process discipline per "pod" (signal family) with hard limits works; (2) an edge you cannot legally/ethically document is not an edge — for MaFin: no leaked/future data, no repainting, audit trail per signal (it already journals; keep it).
- **Testable rule (Recommendation):** Every live/paper signal logs timestamp, inputs hash, and data-as-of time; any signal whose inputs contain data after decision time voids the whole evaluation batch.

## 9. Israel Englander — Millennium Management

- **Reported record:** ~14% annualized since 1989, one losing year (2008, −3.5%), Sharpe ~2.5–2.6 reported; 330+ pods, ~$79–97B AUM (reported, varies by date). Caveat: press-reported, not publicly audited. Sources: https://www.equationseries.com/books/trading/companies/millennium-management/ · https://community.portfolio123.com/t/the-giant-hedge-fund-that-hates-risk-and-still-wins/76992
- **Famous real trades/strategies:** Pod-shop archetype: hundreds of independent teams (fundamental L/S, equity arb/index rebalance, rates RV, commodities, systematic, merger arb, macro), firm owns aggregate book and risk.
- **Principles:** Drawdown stop as system: −5% of allocated capital ⇒ allocation halved; −7.5% ⇒ pod terminated (reported). Diversification through independence + ruthless capital reallocation to winners.
- **Failures:** 2005 mutual-fund market-timing settlement >$180M (incl. $30M personal penalty); 2008 gates; Mar 2025 index-rebalancing losses ~$900M reported, first >1% monthly loss since 2018. Sources: https://www.equationseries.com/books/trading/companies/millennium-management/ · https://www.navnoorbawaresearch.com/p/millennium-managements-multi-strategy
- **Transfer to MaFin (Hypothesis):** This is the single most transferable model: treat each MaFin signal family (Jayce trend, Claud magnet, squeeze, pullback…) as a pod with its own virtual capital and hard drawdown stop, instead of one blended verdict.
- **Testable rule (Recommendation):** Per-family virtual equity: −5% (in R terms, e.g. −5R from peak) halves its risk allocation; −7.5R disables it pending re-validation OOS. Backtest the rule itself on Phase-2 ledger.

## 10. Ray Dalio — Bridgewater

- **Reported record:** Pure Alpha (1991) ~+9.5% in 2008 vs S&P −37%, ~+45% in 2010 (reported); long mediocre 2010s; Pure Alpha II ~−20% Q1 2020, −12.6% in 2020; strong H1 2022. All Weather (1996) risk-parity: balances risk across growth/inflation quadrants; ~−22% in 2022 (10%-vol version, reported) when stocks+bonds fell together. Caveat: self-reported via press. Sources: https://finabase.io/learn/articles/ray-dalio-and-bridgewater · https://www.equationseries.com/books/trading/companies/bridgewater-associates/
- **Famous real trades/strategies:** Separating alpha from beta; many uncorrelated macro bets sized to target volatility; All Weather risk parity (lever low-vol assets to equal risk contribution); debt-cycle framework.
- **Principles:** Diversify across environments, not just assets; "15 uncorrelated return streams" improve Sharpe mechanically; write principles down and systematize decisions; know what you don't know (1982 near-collapse after depression call).
- **Failures:** 1982 depression bet nearly sank the firm; 2020 pandemic miss (positioned for growth, shock had no precedent in data); 2022 All Weather worst year — correlation regime broke the hedge. Sources: https://www.equationseries.com/books/trading/companies/bridgewater-associates/ · https://whynext.co/master/dalio-en.html
- **Transfer to MaFin (Hypothesis):** MaFin regime engine (TREND/RANGE/HAZARD/NO_EDGE) is a mini quadrant system — good. But sizing ignores regime-conditional volatility/correlation; BTC-only book has one environment. Multi-perp + regime-conditional risk parity across families is the Dalio upgrade.
- **Testable rule (Recommendation):** Size positions by inverse ATR% so each trade risks equal volatility; verify OOS that portfolio max drawdown falls vs fixed-notional sizing at equal total R.

---

## Cross-cutting: LTCM (1998) — the anti-pattern for all of the above

- **Verified:** Convergence/relative-value trades (on/off-the-run Treasuries etc.), ~25× assets/equity entering 1998 (~$125B assets, ~$4.8B capital, >$1T derivative notional); Russia default Aug 1998 widened spreads; −44% in August, ~$4.6B lost; 14 banks injected $3.625B for 90% on 23 Sep 1998, no public money. Sources: https://riskhub.org/blogs/the-long-term-capital-management-crisis · https://www.quantt.co.uk/resources/long-term-capital-management-collapse
- **Lessons:** Tiny edge × huge leverage = ruin path; correlations go to 1 in stress (all "different" convergence trades were one liquidity bet); models fitted on calm years understate tails; returning capital in 1997 without shrinking positions raised leverage into the storm.
- **MaFin mapping (Hypothesis):** Invented EV priors + optimizer ratifying them + unmodeled funding/gap = LTCM logic at retail scale. The fix is Thorp sizing + Millennium stops + Griffin financing checks, not more signals.

## Batch-3 synthesis for MaFin (Recommendation)

1. **Trade count before conviction** (Simons): ≥200 OOS trades/family or paper only.
2. **Pod risk stops** (Englander/Citadel): −5R halve, −7.5R disable, per signal family.
3. **Fraction-Kelly from measured OOS edge** (Thorp), capped 0.5%/trade, zero edge ⇒ zero size.
4. **Diversify return streams, measure correlation** (Asness/Dalio/Shaw): funding carry + cross-sectional momentum as candidate second stream; correlation >0.7 = same bucket.
5. **Financing survival** (Griffin/LTCM): liquidation distance ≥2× stop, funding charged in sim, kill switch, daily/weekly caps actually fed with realized P&L.
6. **Implementation = alpha** (Mercer/Brown/Cohen): regression tests, data-freshness gates, full audit log; a bug at the trigger moment costs more than a mediocre model.
