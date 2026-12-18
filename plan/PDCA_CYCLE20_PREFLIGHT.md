# PDCA Cycle 20 Preflight — Exit-side 120/30 (K=34) — FROZEN BEFORE EXECUTION
2026-12-18 12:54 EET. Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK
- Journal signals.jsonl: 123 verdicts (121 STAND ASIDE, 2 TACTICAL GO:
  ETH short closed stop, BTC short pending entry). Equity $100 paper:
  $98.89, 1 closed (-$1.11), 1 pending. Stage B v11: 0 open/0 closed,
  gate 0/200, no blocker.
- Something better? YES — execute pre-listed candidate (A) from Cycles
  18/19: exit-side tightening. Frequency plays falsified (v14/v15);
  funding hole closed (Cycle 19, corrected champion E+0.4046/+27.92).
  Remaining lever with mechanism: exit speed. Turtle 120/60 holds
  through deep give-backs; 120/30 (classic System-1 exit ratio applied
  to System-2 entry) should cut MAE/give-back and funding drag, at the
  cost of truncating some runners (payoff risk). Timing-first order:
  report bars-held, MAE/MFE (R), stop-first rate before E/PF.

## PLAN — frozen spec (one change only)
v16 = v11 identical (12 syms, Donchian 120 entry, 2N stop, cap
max2/1-per-dir, long w0.5/short w1.0, pod halve/disable, adverse-first,
45d cap, hybrid funding_cache from Cycle 19, 1.5x friction primary)
EXCEPT channel exit 60 -> 30 bars. K 33 -> 34 logged before testing.
Validity: exit=60 path with hybrid funding must reproduce corrected
champion exactly (69 fills, total +27.918, E +0.4046).

## Frozen adoption checks (ALL must pass to replace champion)
1. total_r >= 27.918 (corrected v11)   2. E >= 0.4046
3. PF >= 1.5   4. payoff >= 4.0   5. maxDD <= 6.709
6. top3_removal_E >= -0.169   7. fills >= 60
Any fail = REJECTED, v11 stays champion, Stage B untouched either way
(forward test in flight never silently replaced; adoption would only
queue a NEW Stage B, owner decision). DSR at K=34 reported.
Timing metrics (bars held median, MAE/MFE medians, exit mix) reported
for both variants regardless of verdict. Paper only, gate NOT passed
until Stage B >=200 untouched trades passes frozen gates.
