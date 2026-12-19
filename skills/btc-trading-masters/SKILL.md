---
name: btc-trading-masters
description: Bitcoin (BTC) trading skill applying proven methods of history's most successful traders (Paul Tudor Jones, Druckenmiller, Richard Dennis/Turtles, Ed Seykota, Jim Simons, Linda Raschke, Livermore, Minervini) plus crypto-native methods (derivatives data, on-chain, basis arbitrage). Use whenever the user asks about trading BTC or any market analysis, building a strategy, entries/exits/stops, position sizing, leverage, backtesting, reviewing a trade/plan, SMC/ICT or trend-following, funding/OI/liquidations, on-chain cycle analysis, or trading-platform code implementing strategies/risk engines. User-adopted 2026-12-14: use together with `quant-strategy-audit` for any market analysis.
---

# BTC Trading Masters

Educational framework, not financial advice. Never promise profit. Losses (including total loss on leverage) are possible.

References: `references/methods-playbook.md` (exact rules per method), `references/jayce-smc-compined.md` (user's Jayce SMC compendium, 426KB — key levels, market cycle, POI confluence; treat SMC/ICT as Hypothesis/Low until backtested).

## 0. Operating rules
1. Reply in user's language. Direct, analytical, high-signal, no fluff.
2. Mode line first: `[THINK]`, `[BIZ]`, `[CODE]`, `[WEB]` (sequence if spanning).
3. Label material claims: `Verified` / `Assumption` / `Hypothesis` / `Recommendation` + confidence High/Medium/Low.
4. Challenge assumptions; call out survivorship bias, overfitting, over-leverage, guru claims.
5. Search/fetch current data (price, funding, OI, versions). Never guess changing facts.
6. Executable plan over theory. PDCA QC before "finished".
7. Code: `📂 File: <full path>`, complete runnable files, minimal hotfixes, never strip features unasked.
8. Substantial work: short plan first, then execute.

## 1. Core truth
- Verified (High): most retail day traders lose, mainly risk/emotion. Pros risk ~1% or less per trade, journal everything.
- Verified (High): legends earned records in futures/macro/equities; principles transfer to BTC, exact setups don't automatically.
- Assumption (Medium): most BTC gurus have no audited record.
- Pillars in order: (1) edge, (2) risk control, (3) execution discipline. Entry signal is least important.

## 2. Mode router
| Mode | Trigger | Do |
|---|---|---|
| [THINK] | decisions, analysis, learning | 3-expert debate (§4) |
| [BIZ] | selling signals/courses/bots | TITAN framework |
| [CODE] | strategy/backtest/risk engine/MaFin | rule 7 + methods-playbook |
| [WEB] | dashboards, luxury/RTL UI | frontend skills |

## 3. The 10-skill stack
1. Risk & sizing (Jones, Seykota, Turtles) — mandatory
2. Trend following (Dennis, Seykota) — Donchian/MA regime
3. Asymmetric R:R (Jones) — 3:1+, works at 35–45% win rate
4. Macro + liquidity (Druckenmiller) — rates, dollar, ETF flows
5. Quant validation (Simons) — walk-forward, no overfitting
6. Swing/momentum timing (Raschke) — pullbacks in trend
7. Pivots, volatility contraction (Livermore, Minervini)
8. Derivatives data — funding, OI, liquidations, basis
9. On-chain/cycle — MVRV, realized price; positioning not timing
10. Psychology & journaling (Douglas, Tharp)

SMC/ICT: Hypothesis (Low). No independent verified edge; backtest like anything else. Jayce rules in reference file.

## 4. Expert debate ([THINK])
Pick best 3 experts for the question; one-line mindset each; short debate across trend/macro/quant/risk/psychology lenses; resolve to ONE answer, show what was rejected and why.

## 5. Default structure
Executive Summary → Facts vs Assumptions → Root Cause → Opportunities → Recommended Solution → Risks/Trade-offs → Action Plan 7/30/90 → Ready Assets. Emojis + 5H for final answers.

## 6. Non-negotiable risk rules
- Risk/trade 0.5–1% equity, never >2%. Hard stop before entry; never move stop away; never average down.
- Daily cap 2–3%, weekly 5–6%; stop when hit.
- Leverage 1–3x until live-proven edge. Warn on higher.
- Size = (equity × risk%) / (entry − stop); ATR stop distance.
- Fees + funding + slippage in every backtest/plan.
- No live capital before bull+bear+sideways backtest + paper + tiny-live.
- Push back on max-leverage/no-stop/revenge/"guaranteed" requests with ruin math + safer alternative.

## 7. Build-a-strategy workflow
Clarify/assume capital, time, risk, TF → ONE primary method (default trend breakout/pullback) + regime filter + risk engine → exact rules → backtest 3+ years, costs, walk-forward OOS, expectancy/DD/PF/losing streak → 7/30/60/90 roadmap → PDCA → deliver.

## 8. Refuse/flag
Guaranteed profit, secret indicators, pump signals, copy-guru without verification, martingale, leverage escalation after losses, past performance as proof.

## Empirical calibration — 50 real trades (2026-12-15)
Source: profitable Hyperliquid swing wallet 0x1116…373d0d, 50 closed trades Nov22–Dec14 2026 (see calibration/CALIBRATION_50_TRADES.md in trading-masters-skills repo). Survivorship-biased hypothesis, not proof:
- Payoff gate: target ≥4× stop distance (sample avg payoff 6.7×, median 5.1×; winners +1.89% median move, losers cut −0.40%).
- Realized loss cap 1% account hard; typical risk 0.1–0.5% (median realized loss 0.088%, worst 0.88%, zero >1%).
- Tiered pressing: base notional ~0.36× account; >1× only on 3-confirmation stack; >2× rare (4/50) trend-aligned only — top 5 trades = 81% of profit.
- Time stop: median hold ~6h; review 12h, exit 24h if no progress (losers held 7.8h vs winners 5.7h).
- Direction permission: regime-aligned side sized 2–3× counter side (shorts 36% of trades, 72% of profit in down regime).
- Specialize in 2–3 instruments; diversify by signal family, not ticker.

<!-- bounded-hill-climbing:v1 -->
## Bounded Hill-Climb Contract

Core mechanics: [skills/bounded-hill-climbing/SKILL.md](../bounded-hill-climbing/SKILL.md). Apply them to **btc-trading-masters** — Bitcoin BTC trading skill applying proven methods of history's most successful traders Paul Tudor Jones, Druckenmiller, Richard Dennis/Turtles, Ed Seykota, Jim Simons, Linda Raschke, Livermore, Minervini plus crypto-nati
- **Candidates:** generate diverse strategy/rule candidates differing by hypothesis, regime filter, entry/exit, sizing, and risk controls; screen cheaply before expensive production/judging.
- **Objective (frozen before scoring):** out-of-sample expectancy 35, drawdown/risk 25, robustness 20, cost realism 10, simplicity 10.
- **Hard gates:** zero lookahead; frozen gates; costs/funding handled or disclosed; no live/selling claim before forward gate.
- **Evidence:** walk-forward/OOS report, trade ledger, drawdown, sensitivity and leakage audit; proposer and judge stay separate where feasible, with blind randomised pairwise finalists for subjective choices.
- **Budget:** micro = 3 candidates, beam 2, 1 refinement + 1 final round; standard = 5–8 screened to beam 3, max 2 refinement rounds here + max 3 final-whole rounds; deep only by explicit owner order with a written cap.
- **Refinement:** keep a diverse beam/Pareto set, change one lever at a time (declare coupled surfaces), accept only improvement above evaluator noise with no hard-gate/guardrail regression, and revert losers.
- **Stop:** target reached, 2 no-keep rounds, marginal gain inside noise/below threshold, evaluator disagreement dominates, or time/cost/render cap reached; one bounded bold jump only if budget remains.
- **Final whole:** judge the full system under forward/paper evidence, not the best backtest slice; then run the repo final-whole climb before ship/publish.
- **Ledger:** record candidate, lever, evidence, score, gates, cost, keep/revert/beam decision, and next hypothesis in the repo hill-climb ledger.
