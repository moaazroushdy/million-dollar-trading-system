# Quant Strategy Audit — Repo / Signals / Real-Time Trading

Use for: auditing a trading repo, strategy, AI forecast model, or signal system before real-money use.

## Pipeline
1. **Inventory first:** clone/read the whole repo tree, README, entry points, configs, data files, tests, results artifacts. Separate claims (README) from code reality.
2. **Signal definition:** exact inputs, timeframe, entry/exit, SL/TP, position sizing, filters, regime logic. Quote file:line evidence.
3. **Zero-lookahead audit (MaFin rule):** every feature/scaler/threshold/weight at T uses data ≤ T only. Hunt: centered windows, shift(-n), full-sample normalization, target leakage, same-bar fill assumptions, repainting indicators, train/test contamination, survivorship.
4. **Backtest realism:** fees, spread, slippage, funding, latency, fill model, bar-close vs intrabar, compounding, drawdown, sample size, OOS / walk-forward, multiple-testing / overfitting risk. Recompute metrics from artifacts when possible; never trust screenshots.
5. **Edge test:** compare vs dumb baselines (buy-hold, random entry same RR, simple trend). A strategy is only "best" relative to tested alternatives on same data/costs.
6. **Real-time readiness:** live data source, signal latency, repaint on live feed, order execution, alerts, kill switch, paper-trading gate, risk limits (per-trade %, daily loss, max DD halt).
7. **Verdict format:** Verified / Assumption / Unknown, confidence, strengths, fatal flaws, exact real-time playbook (when to take/skip, sizing, invalidation), smallest safe test (paper → micro-live) with numeric kill criteria. Never recommend real money on in-sample evidence alone.

## Companion skill (user-adopted 2026-12-14)
Always pair with `~/workspace/custom-skills/btc-trading-masters/SKILL.md` (+ references/methods-playbook.md, references/jayce-smc-compined.md) for any market analysis: masters' principles, risk rules, derivatives/on-chain context, expert debate. SMC/ICT = Hypothesis until backtested.

<!-- bounded-hill-climbing:v1 -->
## Bounded Hill-Climb Contract

Core mechanics: [skills/bounded-hill-climbing/SKILL.md](../bounded-hill-climbing/SKILL.md). Apply them to **Quant Strategy Audit — Repo / Signals / Real-Time Trading** — Quant Strategy Audit — Repo / Signals / Real-Time Trading
- **Candidates:** generate diverse strategy/rule candidates differing by hypothesis, regime filter, entry/exit, sizing, and risk controls; screen cheaply before expensive production/judging.
- **Objective (frozen before scoring):** out-of-sample expectancy 35, drawdown/risk 25, robustness 20, cost realism 10, simplicity 10.
- **Hard gates:** zero lookahead; frozen gates; costs/funding handled or disclosed; no live/selling claim before forward gate.
- **Evidence:** walk-forward/OOS report, trade ledger, drawdown, sensitivity and leakage audit; proposer and judge stay separate where feasible, with blind randomised pairwise finalists for subjective choices.
- **Budget:** micro = 3 candidates, beam 2, 1 refinement + 1 final round; standard = 5–8 screened to beam 3, max 2 refinement rounds here + max 3 final-whole rounds; deep only by explicit owner order with a written cap.
- **Refinement:** keep a diverse beam/Pareto set, change one lever at a time (declare coupled surfaces), accept only improvement above evaluator noise with no hard-gate/guardrail regression, and revert losers.
- **Stop:** target reached, 2 no-keep rounds, marginal gain inside noise/below threshold, evaluator disagreement dominates, or time/cost/render cap reached; one bounded bold jump only if budget remains.
- **Final whole:** judge the full system under forward/paper evidence, not the best backtest slice; then run the repo final-whole climb before ship/publish.
- **Ledger:** record candidate, lever, evidence, score, gates, cost, keep/revert/beam decision, and next hypothesis in the repo hill-climb ledger.
