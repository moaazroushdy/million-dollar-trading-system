# Professional Pipeline — Million-Dollar System

## Phase 0 — Foundations (done)
50 masters, Jayce SMC, quant audit, 50-trade calibration, MaFin audit + Phase 2 verdict, math scenarios.

## Phase 1 — Bull Pod v1 (weeks 1–3)
- Freeze rules: Gemini BULL_TREND permission + Jayce HTF POI + direction-aware PAC + payoff ≥4× + cut −0.4% + time stop 24h + tiered pressing.
- Backtest on existing 746d×12 data, step 4h for more trades, frozen, 1.5× friction+funding+gap, A/B vs Phase 2 optimizer cell.
- Gate G1: ≥200 trades, E>0 OOS, DSR≥0.65, PF≥1.3. Fail → iterate design, never tune-to-pass.

## Phase 2 — Bear Redesign + Funding Pod (weeks 3–6)
- Bear failed (−9.18R): diagnose (late entries? counter-liquidity?) before any new bear rule.
- Funding-carry pod: delta-neutral, test independently, correlation vs bull pod <0.3 target.

## Phase 3 — Risk Engine + Paper (weeks 6–10)
Sizing calculator, PnL-fed daily/weekly caps, kill switch, pod stops, journal automation, Telegram ticket = live-identical. Paper ≥3 months / ≥100 trades.

## Phase 4 — Micro Live → Scale (month 4+)
0.1% risk → 0.25% → fraction-Kelly capped 0.5–1%. Capital ladder per MATH.md. Monthly revalidation on untouched holdout; edge decay = size down automatically.

## Phase 5 — Productize (optional, after proof)
Signals/dashboard/content via ads-legendary + presentation-mastery. Never sell unproven edge.

## Model council protocol
Each phase: strongest free model in Google AI Studio (highest thinking) reviews math/design; output saved in ai-studio/, numbers recomputed locally, disagreements logged. Models advise, OOS decides.

## Suggestions ranked by leverage
1. Payoff engineering before new signals (4× gate changes everything).
2. Trade frequency: 12h step starved sample (84 trades/2y); 4h step + 6–24h holds matches winning wallet.
3. Specialize BTC/ETH/HYPE first (calibration concentration), alts later.
4. Fix MaFin leaks (stacking OOF, circular EV, invented priors) or bypass optimizer with rule-based pods.
5. Execution realism early: funding/gap/fills in sim from day one.
