# PDCA Cycle 18 Preflight — v15 Cap Relaxation (K=33) — FROZEN BEFORE EXECUTION
2026-12-18 08:54 EET. Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK
- Journal signals.jsonl: 96 verdicts (95 STAND ASIDE, 1 known TACTICAL GO).
- Stage B v11: 0 open / 0 closed / 0.0 pod-R, gate 0/200, no blocker.
  Last runner state 2026-12-18T06:44Z, shadow_positions [].
- Something better to do? YES — Cycle 17 measured cap max2/1-per-direction
  as binding bottleneck (90% candidates skipped; universe expansion =
  displacement, REJECTED). Pre-listed K=33 candidate (A): cap relaxation
  with pod-risk-constant sizing. Attacks measured bottleneck directly;
  selection filters falsified, exit-tuning demoted (Cycle 16).

## PLAN — ONE mechanism change vs v11
Concurrency cap: max2 total / max1 per direction -> **max3 total /
max2 per direction**. Sizing scaled x2/3 to keep aggregate pod risk
approximately constant (long w 0.5->1/3, short w 1.0->2/3; worst-case
concurrent stop risk 2 shorts+1 long = 1.667 pod-R vs v11 worst 1.5 —
stated, not hidden). Everything else byte-identical to v11: 12 symbols,
Donchian 120/60, 2N stop, adverse-first, 45d time stop, pod halve
DD>=15 / disable DD>=25 pod-R (thresholds unchanged in scaled units =
effectively stricter), 1.5x friction + funding where present (BTC only
in Stage A bundles — caveat), zero lookahead.
K: 32 -> 33, logged before testing. No parameter grid: one cap setting.

## Validity gate (must pass before reading v15 numbers)
Same code path with cap max2/1-per-dir + scale 1.0 must reproduce v11
exactly: 69 fills, E +0.4307, total +29.72 pod-R.

## Frozen decision checks (1.5x friction, pod-R; ALL must pass to adopt)
Note E/trade mechanically scales down with 2/3 sizing, so checks use
total R, E/SE and effective sample — not raw E alone.
1. fills >= 90 (frequency actually bought, +30% vs 69)
2. total_r >= 29.72 (no dilution of total pod-R vs v11)
3. E/SE >= 1.06 (v11 level; signal-to-noise not worse) [SE=sd/sqrt(n)]
4. effective_sample_week >= 50 (v11 41.4; independence, not just fills)
5. PF >= 1.5 and payoff >= 4
6. maxDD <= 8.0 pod-R
7. top3_removal_e > -0.10 and worst symbol cell >= -5 pod-R
Any fail = REJECTED, v11 remains champion, Stage B untouched.
Adoption would still NOT pass the Stage B gate (paper only, no live
money, no signal selling until >=200 forward trades pass frozen gates);
it would only queue a new forward journal decision for owner.

## Risks stated pre-results
2 same-direction positions = correlated cluster (crypto beta): gap/
funding shocks hit both; effective sample may not rise with fills.
Cap-skipped candidates are adversely selected by timing (they arrive
during trends when pod is full) — their marginal E is unknown, that is
the test. Stage A window is mined (K=33); DSR reported at K=33.
