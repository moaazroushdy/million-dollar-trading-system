---
name: jayce-smc
description: Jayce SMC market-structure method (key levels, supply/demand zones, BOS/CHoCH, liquidity sweeps, PAC confirmation, HTF POI confluence) merged with masters' risk/validation discipline. Use for SMC/structure analysis of BTC/crypto and MaFin Jayce engine work. SMC/ICT edge = Hypothesis (Low) until OOS-backtested per quant-strategy-audit.
---

# Jayce SMC — Structure Map + Masters Discipline

References in `references/`: rulebook, zones, execution SOP, quant models, evidence & validation, source video notes, full compendium.

## Core method (from user's Jayce compendium)
- **Key level** = peak/trough that created the extreme move (downtrend: peak that made lowest low). Range-internal peaks are NOT key levels. Level flips on clear break (>30% body closed outside); wick poke = sweep, not breakout.
- **Market cycle:** LTF trend ends at HTF key level/POI. High-probability setup = LTF cycle completion + reversal confirmation aligned with HTF direction. Never trade ambiguous mid-range.
- **Zones:** supply/demand shelves at pre-break extremes, quality tiers, breaker flips, EQH/EQL liquidity pools, FVG with 5-gate filter, OTE 0.5–0.786.
- **Confirmation (PAC):** direction-aware marubozu/pinbar at location (bearish candle never confirms a long — fixed 2026-12-14), 2-candle hold, volume surge, sweep+reclaim. DOJI = no trade.
- **Plan:** entry at zone, stop beyond distal + ATR buffer, targets at opposing liquidity/magnets, RR ≥ 1.5–2.5 or skip.

## Masters overlay (non-negotiable)
- Livermore/Darvas/Wyckoff ≈ Jayce location logic — and all three show location without sizing = ruin (Livermore bankrupt twice). Risk 0.5–1%/trade, hard stop, daily/weekly caps (see btc-trading-masters).
- Simons/Renaissance: structure labels are retrospective until proven causal + OOS. Every Jayce rule is a hypothesis with a test: ≥200 non-overlapping OOS trades, costs+funding, DSR ≥ 0.65 before scaling.
- Millennium pod stops per signal family: −5R halve size, −7.5R disable family until revalidated.
- Buffett/Marks: cash/STAND ASIDE is the default position; trade only forced-seller / high-asymmetry locations.
- Dennis/Turtles: if the rule can't be written exactly and followed mechanically, it isn't a system yet.

<!-- bounded-hill-climbing:v1 -->
## Bounded Hill-Climb Contract

Core mechanics: [skills/bounded-hill-climbing/SKILL.md](../bounded-hill-climbing/SKILL.md). Apply them to **jayce-smc** — Jayce SMC market-structure method key levels, supply/demand zones, BOS/CHoCH, liquidity sweeps, PAC confirmation, HTF POI confluence merged with masters' risk/validation discipline. Use for SMC/structure analysis of BTC/
- **Candidates:** generate diverse strategy/rule candidates differing by hypothesis, regime filter, entry/exit, sizing, and risk controls; screen cheaply before expensive production/judging.
- **Objective (frozen before scoring):** out-of-sample expectancy 35, drawdown/risk 25, robustness 20, cost realism 10, simplicity 10.
- **Hard gates:** zero lookahead; frozen gates; costs/funding handled or disclosed; no live/selling claim before forward gate.
- **Evidence:** walk-forward/OOS report, trade ledger, drawdown, sensitivity and leakage audit; proposer and judge stay separate where feasible, with blind randomised pairwise finalists for subjective choices.
- **Budget:** micro = 3 candidates, beam 2, 1 refinement + 1 final round; standard = 5–8 screened to beam 3, max 2 refinement rounds here + max 3 final-whole rounds; deep only by explicit owner order with a written cap.
- **Refinement:** keep a diverse beam/Pareto set, change one lever at a time (declare coupled surfaces), accept only improvement above evaluator noise with no hard-gate/guardrail regression, and revert losers.
- **Stop:** target reached, 2 no-keep rounds, marginal gain inside noise/below threshold, evaluator disagreement dominates, or time/cost/render cap reached; one bounded bold jump only if budget remains.
- **Final whole:** judge the full system under forward/paper evidence, not the best backtest slice; then run the repo final-whole climb before ship/publish.
- **Ledger:** record candidate, lever, evidence, score, gates, cost, keep/revert/beam decision, and next hypothesis in the repo hill-climb ledger.
