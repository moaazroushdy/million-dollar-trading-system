# Million-Dollar Trading System — Honest Plan

Goal: build a crypto perps system capable of compounding to $1,000,000 profit. **Not "easily" and not guaranteed** — the math below shows exactly what edge, capital, and time it requires. Anyone promising easy is selling something.

## The math (recomputed, see math/MATH.md)
Monthly growth ≈ trades/month × expectancy(R) × risk/trade.
- $10k capital, 0.2R expectancy, 0.5% risk, 50 trades/mo → ~7.9 years to +$1M
- $50k, 0.2R, 0.5%, 50/mo → ~5.2 years
- $100k, 0.3R, 1%, 50/mo → ~1.4 years (0.3R sustained is elite; Renaissance-tier consistency)
- $1k → decades at sane risk. Small capital + $1M fast = ruin probability near 1.

Payoff shape is the lever: at payoff 4×, only 24% win rate yields 0.2R expectancy. At payoff 1× you need 60%.

## Where we actually are (Verified 2026-12-15)
- MaFin Phase 2 (730d, 12 symbols, frozen, 1.5× friction): optimizer −5.15R, baseline −31.76R, gate FAILED. Only optimizer×BULL_TREND profitable (+6.08R/37).
- 50 real trades of a winning HL wallet: payoff 6.7×, top-5 = 81% of profit, median loss 0.088% account. Calibration rules in trading-masters-skills.
- 50 masters distilled: survival, asymmetry, pressing, pod stops, OOS validation.

## System design (build order)
1. **Regime permission layer** (Gemini 5D — MaFin's strongest part): bull/bear/range + liquidity; sets direction permission + max risk.
2. **Signal families as pods** (Millennium): bull-trend continuation (proven cell first), bear redesign, funding-carry (uncorrelated), Jayce structure entries. Each pod: own budget, −5R halve, −7.5R disable.
3. **Payoff engineering:** target ≥4× stop, cut −0.4% adverse, time stop 12–24h, tiered pressing (0.36× base notional, >1× only 3-confirmation).
4. **Risk engine:** sizing calculator, realized-loss cap 1%, daily/weekly caps fed by real PnL, kill switch, liquidation-distance check.
5. **Validation:** frozen OOS ≥200 trades/family, DSR≥0.65, 1.5× friction + funding + gap, baseline A/B, untouched holdout.
6. **Execution:** paper → micro live (0.1–0.25% risk) → scale by fraction-Kelly from measured edge only.

## Repos used
- trading-masters-skills (50 traders + Jayce + calibration + rubric)
- ai_forecast / MaFin (private, audited; fixes zip pending push)
- ads-legendary, presentation-mastery (growth/presentation when productizing)

## Gates to $1M (no skipping)
G1 bull-pod OOS positive ≥200 trades → G2 paper 3 months positive → G3 micro-live positive → G4 scale capital/risk by Kelly → G5 multi-pod diversification → compounding does the rest.

<!-- bounded-hill-climbing:v1 -->
## Bounded Hill Climbing — every stage + final whole

Core: [skills/bounded-hill-climbing/SKILL.md](skills/bounded-hill-climbing/SKILL.md). This repo uses bounded
candidate tournaments at every meaningful stage and again on the final whole:
diverse candidates → frozen objective + hard gates → cheap screening → diverse
beam/Pareto → one-lever refinement → keep only measured improvement above noise →
ledger → final-whole climb. Micro budget = 3 candidates/beam 2/1+1 rounds.
Standard = 5–8 screened to beam 3, max 2 refinement rounds/stage + max 3 final
rounds. Deep only by explicit owner order. Stop on target, 2 no-keep rounds,
marginal gain/noise, evaluator disagreement, or cap — never very long loops.

- **Domain:** trading
- **Stage map:** hypothesis → features/regime → entry/exit → risk/sizing → OOS validation → forward paper → final decision
- **Every existing skill** carries a skill-specific Bounded Hill-Climb Contract.
- **Ledger:** `docs/hill-climb-ledger.md`.

## First-Time-Right Art (owner order 2026-12-19)
Mandatory before any art/visual production in this repo: read and apply
`docs/FIRST_TIME_RIGHT_ART.md` — style bible + proof frame, 5–8 art-direction
candidates screened to beam 3, blind pairwise finalists, beauty rubric
avg>=8/no axis<7, Docker-terminal golden anchor, no full render/build before
proof frame passes, predicted-vs-owner-verdict ledger. Openings: 5–8 candidates,
muted first-2s topic+stakes+open question. Every transition declares intentional
SFX or deliberate silence with reason in the SFX ledger; QC fails missing declarations.

## Abdo Builds Things skills in this pipeline (owner order 2026-12-19)

Extracted by studying the Abdo Builds Things channel; canonical source: https://github.com/moaazroushdy/abdo-builds-things-skills (money figures there are the creator's claims pre-expenses, never profit promises). Invoke each skill at its pipeline stage, not as parked files:

- `skills/abdo-builds-things/agent-qc-before-delivery/SKILL.md` — pre-delivery gate: contact sheet, reference comparison, invented-items file before owner sees output.
- `skills/abdo-builds-things/agent-ops-claude-md/SKILL.md` — session start / repo operating rules: standing laws, subagents by difficulty.
- `skills/abdo-builds-things/model-benchmark-known-answer/SKILL.md` — model/tool selection before generation spend: known-answer tests + credit measurement.

Hard gates stay: approved start/proof frame before render, agent QC before delivery, break-even math before production spend, no invented numbers.
