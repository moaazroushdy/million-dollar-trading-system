# PDCA Cycle 21 Preflight — Direction-asymmetric exit (K=35) — FROZEN BEFORE EXECUTION
2026-12-18 14:54 EET. Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK
- Journal signals.jsonl: 137 verdicts (135 STAND ASIDE, 2 TACTICAL GO).
  Equity $100 paper: $98.89, 1 closed (-$1.11), BTC short pending entry.
  Stage B v11: 0 open / 0 closed, gate 0/200, no blocker.
- Something better? YES — execute the last pre-listed candidate (C)
  direction asymmetry. Measured basis (Cycle 20): symmetric exit 60->30
  flipped longs positive (+5.28 pod-R/52 at 1.5x, vs v11 long bleed)
  while total fell because shorts lost their runner tail. Mechanism:
  crypto long breakouts mean-revert/give back faster (crowded long
  funding, liquidation cascades on reversals); short breakouts trend
  longer (forced selling / capitulation drift). Therefore exit speed
  should differ by direction, not be symmetric.

## PLAN — frozen spec (one change only)
v17 = v11 identical (12 syms, Donchian 120 entry, 2N stop, cap
max2/1-per-dir, long w0.5/short w1.0, pod halve/disable, adverse-first,
45d cap, hybrid funding_cache from Cycle 19, 1.5x friction primary)
EXCEPT channel exit is direction-asymmetric: LONG exit 30 bars,
SHORT exit 60 bars. K 34 -> 35 logged before testing. No other
parameter touched; no grid over exit lengths (30/60 taken from the two
already-tested symmetric variants, not searched).
Validity: symmetric exit=60 path with hybrid funding must reproduce
corrected champion exactly (69 fills, total +27.918, E +0.4046).

## Frozen adoption checks (ALL must pass to replace champion)
1. total_r >= 27.918 (corrected v11)   2. E >= 0.4046
3. PF >= 1.5   4. payoff >= 4.0   5. maxDD <= 6.709
6. top3_removal_E >= -0.169   7. fills >= 60
Any fail = REJECTED, v11 stays champion, Stage B untouched either way
(forward test in flight never silently replaced; adoption would only
queue a NEW Stage B, owner decision). DSR at K=35 reported.
Timing metrics (bars held median overall + by direction, MAE/MFE
medians, stop-exit %, give-back) reported regardless of verdict —
timing is metric #1 (owner order 2026-12-18). Paper only, gate NOT
passed until Stage B >=200 untouched trades passes frozen gates.
