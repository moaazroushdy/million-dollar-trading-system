# MaFin Evaluation — Through the Eyes of 50 Masters (2026-12-15)

Evidence base: full code audit 2026-12-14 (71 files), backtest logs, live OKX run, Phase 2 in progress (2y, 11–12 perps, frozen adaptation, 1.5× friction, optimizer vs baseline). Preliminary Phase 2 speed-test slice: BTC 180d, 7 trades, −4.78R — small sample, not a verdict.

| Gate | Score | Evidence |
|---|---|---|
| 1 Edge evidence (Simons) | 2/10 | Best log 24 trades +7.36R, own gates fail (24<200, DSR 0.601<0.65), baseline A/B never run before Phase 2, "blind OOS" leaked (QP adapts inside OOS). Phase 2 is the first honest test. |
| 2 Asymmetry (Soros) | 5/10 | Abstention-first (97% STAND ASIDE), magnets/RR logic; but avg win +0.63R < avg loss −0.91R in best run — payoff shape wrong. |
| 3 Sizing (Hite/Kelly) | 3/10 | Verdict risk tiers exist (GO 1%, TACTICAL 0.35%) but no position-size calculator; Kelly from unmeasured edge. |
| 4 Ruin control (Livermore/LTCM) | 4/10 | Hazard shield + guardrails strong; daily DD budget never depletes (realized PnL not fed), no kill switch, no pod stops per family. Range family lost (−0.21R/13) yet stayed enabled — now disabled by flag. |
| 5 Regime permission (Marks) | 7/10 | Gemini 5D regime + KER chop detection is genuinely good; STAND ASIDE in range is the system's best feature. |
| 6 Confirmation stack (Marcus/Jayce) | 5/10 | Jayce+Gemini+Claud stack exists, but PAC was direction-blind (fixed), confluence score ignored by choose_plan, Claud EV circular. |
| 7 Diversification (Dalio) | 3/10 | BTC/ETH-centric; alt perps are beta-correlated; no uncorrelated family (funding carry candidate). |
| 8 Execution/costs (Renaissance) | 3/10 | Zero order execution (manual Telegram ticket), funding/gap/queue unmodeled, crash bug at FIRE moment (fixed), alert was blocked behind LLM (fixed). |
| 9 Adaptation honesty (Asness) | 4/10 | Drift→0 skill gating is excellent; stacking leakage + invented EV priors are not. |
| 10 Process (Seykota) | 6/10 | Watcher lifecycle + journal + readiness gates that refuse to lie. |

**Overall ≈ 4.2/10 — research/paper only until Phase 2 gate passes.** That is not an insult: most retail systems score <2. MaFin's regime/abstention core is real; its edge is unproven and its payoff shape + execution are the weak links.

## Highest-leverage fixes (masters-ranked)
1. **Finish Phase 2 honestly** (Simons): ≥200 OOS trades or admit sample too small; publish A/B vs baseline either way.
2. **Fix payoff shape** (Soros/Dennis): let trend winners run (trailing beyond TP1), cut range entirely until proven; target avg win > avg loss.
3. **Pod stops per family** (Englander): trend/range/fade families each −5R halve, −7.5R disable.
4. **Sizing calculator + PnL-fed daily cap + kill switch** (Hite) before any live size.
5. **Funding-carry uncorrelated family** (Dalio/Thorp) — test as separate pod.
6. **Execution realism** (Griffin): funding+gap in sim, then paper-trade the Telegram ticket exactly as live.
