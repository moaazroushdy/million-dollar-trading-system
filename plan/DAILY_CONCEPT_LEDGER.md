# MaFin Daily Deep Concept Ledger
Curriculum rotation — never repeat until the list cycles. One concept/day, taught with the day's real numbers, definition last.

Curriculum: expectancy vs win rate → payoff asymmetry → DSR/multiple testing → lookahead leakage → regime → Donchian breakout → ATR stops → funding → slippage/gap fills → position sizing/R → drawdown → bootstrap confidence → survivorship → SMC zones evidence status → Monte Carlo → consensus/veto design → timing/pivot → correlation caps → tail dependence → Kelly fraction → market microstructure → derivatives positioning → backtest vs forward proof.

| Date | Concept | One-line takeaway |
|---|---|---|
| 2026-12-20 | Expectancy vs win rate | v17 wins 25.3% yet E=+0.389R (payoff 5.29) — judge by E×sample, not win count; top-3 removal E=-0.075 is the fragility. |
| 2026-12-21 | Payoff asymmetry | Blocked episodes win 83.3% yet avgWin +0.482R vs avgLoss -1.130R (payoff 0.427, breakeven win 70.1%) — one loss erases 2.3 wins; ask how much, not how often. |
| 2026-12-22 | DSR / multiple testing | K=48 trials: WAIT 8 episodes E+0.059R → remove best E-0.101R, 1.5x costs E~0 — best-of-many looks like genius by chance; count every trial. |
| 2026-12-23 | Lookahead leakage | QP calibrated on 62 samples inside the 79.2% test window (OOS PF 5.04 not blind); BEAR cell 7 trades = 80.2% of +7.36R — ask if info existed at decision time. |
| 2026-12-24 | Regime | Same MaFin rules: BULL +4.73R/65 PF1.33, BEAR -12.43R/59 PF0.40, SIDEWAYS -1.11R/32 — judge a rule inside its market state, never in a blended average. |
| 2026-12-25 | Donchian breakout | ETH LONG episode blocked below pivot (clearance -1.41..-0.18, need +0.25) cf +1.073R — breakout entry pays late-entry/missed starts to avoid buying every failed attempt; ask if the break actually happened. |
| 2026-12-26 | ATR stops | Phase2 BULL stop 1.5-2 ATR +5.063R/42 PF1.64 vs >=2 ATR -0.332R/22 — wider stop was not safer in R (target moves too); size=risk/stop keeps $ risk fixed. Mined, no threshold adopted. |
| 2026-12-27 | Funding | Median hold 4h: adverse 0.01%/8h drags BULL cell only 0.163R of +4.731R, breakeven 0.29%/8h — crowding rent scales with hold time. |
| 2026-12-28 | Slippage / gap fills | BULL cell +4.731R breakeven 9.2bps/side; 5bps slip + 25bps gap leaves +0.423R — R drag = slippage / stop distance, narrow stops amplify it. |
| 2026-12-29 | Position sizing / R | BULL cell 1% risk $104.68/DD4.4% vs fixed $100 size $101.30/DD9.9%; stops 0.65-4.17% = fixed size risks 6.4x trade-to-trade — size=risk/stop, sizing amplifies edge, never creates it. |
| 2026-12-31 | Drawdown | BULL maxDD 4.42%@1% (recovery +4.62%) vs ALL 14.21% (recovery +16.57%, underwater 134 records); paper -3.32% needs +3.43%, -50% needs +100% — recovery is asymmetric, DD is pain+time. (12-30 review missing, journal stale 41h) |
| 2027-01-01 | Bootstrap confidence | BULL executed n=40 E+0.118R but CI95 [-0.161,+0.390] crosses zero, P(E<=0)~20%, need n~355 to resolve — resampling measures fragility, never creates edge. |
| 2027-01-02 | Survivorship | 92/252 GO signals INVALID_GEOMETRY excluded (E -0.061R/160 vs -0.404R if -1R each); LINK +0.197R alone vs -0.061R all 12 — ask who is missing from the picture. |
