# PDCA v10 Stage A — Report (executed 2026-12-17, frozen spec)

Mechanism: v5 Turtle identical (12 symbols, 746d, 4h Donchian
120/60, cap max2/1-per-direction, pod -15R/-25R, 2N ATR20 stop,
45d time stop); ONE change — slot-allocation ranking: same-bar
same-direction competition for the direction slot won by highest
normalized breakout strength ((close-channel extreme)/ATR at
signal bar, ties alphabetical), weaker skipped permanently. K=28.
Spec `PDCA_V10_PREFLIGHT.md` frozen before run; sim
`pdca_v10_sim.py` (v5 sim, strength/ranking/K/output only,
diff-verified) run once. Results `PDCA_V10_STAGE_A_RESULTS.json`.

## Verdict: INCONCLUSIVE-SAMPLE (positive, ranking hurt) — gate NOT passed
Ranking made v5 worse on every quality metric. 4 of 8 gates fail.
No Stage B, no live money, no signal selling. Paper only.

## Funnel (1.5x friction)
457 candidates -> 346 skipped correlation cap -> 36 skipped
ranking (same-bar weaker rival) -> **75 filled** (v5: 69; different
slot winners exit at different times, freeing slots sooner),
0 pod skips, pod HALVED (maxDD crossed 15R; v5 never halved).

## Gate numbers (1.5x friction)
- Trades 75 (gate >=200) ✗ · Win 21.3% (v5 24.6%) · Total
  **+18.15R** (v5 +27.55R)
- E[R] **+0.242R** (gate >=+0.15) ✓ but down from v5 +0.399R
- PF **1.322** (gate >=1.3) ✓ barely (v5 1.560)
- Payoff **4.87x** (avg win +4.66R / avg loss -0.96R) ✓
- MaxDD **15.38R** (v5 8.22R) · DSR K=28 **0.047** ✗ (v5 0.094)
- Top-3 removal E **-0.310R** ✗ (v5 -0.196R) · Max single loss
  0.274% equity ✓
- Symbol cells < -5R: ETH -8.86/10, DOGE -6.27/6, NEAR -6.26/8 ✗
  (v5: ADA, ETH; ADA healed to -2.06, two new breaches)
- Long 42 trades **-13.87R** (v5: 36 / -4.34R — much WORSE) ·
  Short 33 trades **+32.02R** (v5 +31.88R, ~identical)
- Exits: STOP 51, CHANNEL 18, TIME45D 5, END_DATA 1
- Friction: 1x E=+0.255R · 1.5x +0.242R · 2x +0.229R (robust)
- Per-symbol positives: AVAX +23.02/4, BCH +17.42/13, LINK
  +5.90/3, SOL +5.41/4, LTC +0.97/6.
- Clustering: 51 weeks, max 3/week, effective sample by week
  **42.9** (v5 41.4) — independence preserved.

## Fragility / diagnosis
- Top-1 BCH short +22.67R (same trade as v5) = 30.4% of gross
  wins, 125% of net. Top-3 = 54.3% of gross wins. Still 3 tails.
- Why ranking hurt: strongest-breakout = most extended close past
  channel = chasing entry, exactly the v9 failure mode in new
  clothes. Filled longs' median strength 0.64 ATR vs shorts 0.38;
  ranking systematically promoted extended longs into the slot,
  long fills rose 36->42 and long R tripled its bleed. Short side
  barely moved (+32.02 vs +31.88) because short tails (strength
  0.11-1.05) were already winning their slots alphabetically or
  uncontested. Queue displacement is real, but breakout extension
  is the wrong ranking variable — it is negatively selected on
  the long side in this window.
- Allocation lesson across v8/v9/v10: every attempt to improve
  WHO gets the slot (gate, rank) degraded v5's arbitrary
  allocation. That is evidence the slot competition itself is
  noise-dominated at this sample size, not that a cleverer
  ranking exists one tweak away. No strength-threshold grid.

## Next cycle options (freeze first, K=29)
A) Accept v5 as Stage B paper candidate (still best: E+0.399R,
   maxDD 8.22R); slow journal + tools/education revenue meanwhile.
B) Long sizing permission on v5 (half-risk longs) — attacks the
   long bleed (-4.34R v5) via sizing, not selection; the one
   permission form not yet falsified.
C) Frequency mechanism on v5 (shorter channel / 1h) — binding
   constraint remains 69 trades/746d vs 200 gate.
Any option: same gates, Stage B >=200 untouched mandatory before
live money or selling signals.
