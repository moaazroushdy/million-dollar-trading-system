---
name: masters-evaluation
description: Evaluate any trading method/system (e.g. MaFin) against the 50 masters' proven principles — edge evidence, sizing, ruin risk, validation honesty, execution, psychology. Use before scaling capital or claiming a system "works".
---

# Masters Evaluation Rubric (50 traders → 10 gates)

Score each 0–10 with evidence. Any gate <4 = do not scale capital. Claims labeled Verified/Reported/Hypothesis.

1. **Edge evidence (Simons/Thorp):** ≥200 non-overlapping OOS trades, frozen params, costs+funding+gap, DSR ≥ 0.65 (target 0.95), beats naive baseline. In-sample = marketing.
2. **Asymmetry (Soros/Druckenmiller/Burry):** bounded loss, ≥3R potential on best setups, press only when odds stack.
3. **Sizing (Hite/Kelly/Thorp):** fraction-Kelly from *measured* OOS edge, cap 0.5–1% risk/trade pre-proof, vol-targeted.
4. **Ruin control (Livermore/Dennis/LTCM/Citadel-08):** hard stops, daily/weekly caps, pod stops per signal family (−5R halve, −7.5R disable), no averaging into leverage, liquidation distance modeled.
5. **Regime permission (Marks/O'Neil/Dalio):** macro/liquidity + market-direction gate sets max risk; STAND ASIDE default in chop.
6. **Confirmation stack (Marcus/Jayce):** independent confirmations (macro + structure + regime), direction-aware triggers, no single-indicator entries.
7. **Diversification (Dalio/Englander):** correlation-bucketed signal families, not 12 correlated alt longs pretending to be diversified.
8. **Execution & costs (Renaissance/Griffin):** fills, slippage, funding, fees in sim = live; implementation bugs are negative alpha (regression tests, freshness gates).
9. **Adaptation honesty (Asness/factor decay):** edges decay; scheduled revalidation on untouched holdout; no tuning-to-result.
10. **Psychology & process (Seykota/Raschke):** journal every signal incl. no-fills, pre-committed rules, no override without written reason.

Verdict bands: ≥8 scale gradually · 6–8 paper/micro · 4–6 fix gates first · <4 research only.

## Empirical addendum (50-trade calibration, 2026-12-15)
Add to gates 2–4: payoff ≥4× (avg win/avg loss), zero realized losses >1% account, top-5 profit concentration tracked, median hold vs loser-hold leak, regime-side sizing ratio. See calibration/CALIBRATION_50_TRADES.md.
