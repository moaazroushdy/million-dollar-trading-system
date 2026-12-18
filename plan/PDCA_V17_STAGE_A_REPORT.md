# PDCA Cycle 21 — v17 Direction-Asymmetric Exit (K=35) — REJECTED 6/7
2026-12-18 14:54 EET. Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.
Frozen spec: `PDCA_CYCLE21_PREFLIGHT.md` (written before testing).
Evidence: `pdca_v17_sim.py` + `PDCA_V17_STAGE_A_RESULTS.json`.
Validity: symmetric exit60 + hybrid funding reproduced corrected champion
exactly (69 fills, +27.918 pod-R, E +0.4046).

## Timing first (owner order)
| metric | v11 champion (60/60) | v17 (long30/short60) |
|---|---|---|
| median bars held | 26 | 17 (long 17, short 28) |
| mean bars held | 58.4 | 44.0 (long 28.7, short 67.9) |
| MAE median (R) | -1.065 | -1.055 |
| MFE median (R) | 1.324 | 1.111 |
| stop-exit % | 63.8 | 63.2 |
| give-back median (R) | 1.806 | 1.722 |

## Results (1.5x friction primary, hybrid funding)
- 87 fills (long 53 / short 34), total **+33.841 pod-R** (v11 +27.918),
  E **+0.389** (v11 +0.4046), PF 1.79, payoff 5.29, maxDD 6.036
  (v11 6.709), top3-removal E -0.075, DSR K=35 0.094,
  effective sample (week) 48.8. Longs +4.53, shorts +29.31.
- Cost sensitivity: 1.0x total +34.657/E+0.398; 2.0x +33.025/E+0.380.

## Verdict — REJECTED as champion replacement (frozen rule, no goalpost move)
6/7 checks pass; only E >= 0.4046 fails (+0.389). The asymmetric exit
raises total R per unit time and lowers drawdown, but the extra 18
fills dilute per-trade expectancy, and the pre-declared adoption rule
requires both. v11 stays champion; Stage B untouched (0/200, gate NOT
passed, paper only, no live money, no signal selling).

## Honest read / next
Direction asymmetry is real and measured (longs +4.53 vs v11 long bleed;
shorts keep their tail at exit60: +29.31/34). The open question is
metric design, not another parameter: is per-trade E the right adoption
bar when total/time and maxDD both improve? That must be decided and
frozen BEFORE any re-test, and any adoption would queue a NEW Stage B
(owner decision) — it cannot retroactively replace the running journal.
Next cycle candidate (non-K audit): E/SE + chronological thirds +
total-per-year for v17 vs v11 to price the E-vs-total trade-off with
uncertainty, before spending K=36 on anything.
