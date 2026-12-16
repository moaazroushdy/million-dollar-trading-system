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
