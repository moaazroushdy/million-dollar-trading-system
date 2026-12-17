# PDCA v9 Stage A — Report (executed 2026-12-17, frozen spec)

Mechanism: v5 Turtle identical (12 symbols, 4h Donchian 120/60, cap
max2/1-per-direction, pod -15R/-25R, 2N ATR20 stop, 45d time stop);
ONE change — regime-gated longs: long breakouts only when BTC 4h
close > BTC SMA200 (200 closes ending at signal bar; i<199 denied;
shorts ungated; denied long skipped, scanning continues). K=27.
Spec `PDCA_V9_PREFLIGHT.md` frozen before run; sim `pdca_v9_sim.py`
(v5 sim, gate/K/output only, diff-verified) run once.
Results `PDCA_V9_STAGE_A_RESULTS.json`.

## Verdict: INCONCLUSIVE-SAMPLE (positive, gate did not help) — gate NOT passed
Regime permission as defined does not fix the long leak: long R got
worse vs v5 despite gating. 4 of 8 gates fail. No Stage B, no live
money, no signal selling. Paper only.

## Funnel (1.5x friction)
52 long signals gated out (ADA/BCH 9 each, NEAR 8; BTC/DOGE 0 — a BTC
120-bar-high breakout close is almost always already >SMA200, so the
gate is near-vacuous for BTC itself) -> 439 candidates -> 375 skipped
correlation cap -> **64 filled** (v5: 457 -> 69), 0 pod skips, pod
never halved/disabled.

## Gate numbers (1.5x friction)
- Trades 64 (gate >=200) ✗ · Win 25.0% · Total **+24.69R** (v5 +27.55R)
- E[R] **+0.386R** (gate >=+0.15) ✓ · PF **1.526** (gate >=1.3) ✓
- Payoff **4.58x** (avg win +4.48R / avg loss -0.98R; gate >=4x) ✓
- MaxDD 8.74R · DSR K=27 **0.069** (gate >=0.65) ✗
- Top-3 removal E **-0.253R** ✗ (v5 -0.196R) · Max single loss
  0.274% equity ✓
- Symbol cells < -5R: ADA -5.58/7, BTC -5.27/8 ✗ (ETH cell healed
  to -4.67; BTC cell newly breached by queue displacement)
- Long 31 trades **-7.19R** (v5: 36 / -4.34R — WORSE) · Short 33
  trades **+31.88R** (identical to v5; shorts untouched, as designed)
- Exits: STOP 43, CHANNEL 16, TIME45D 4, END_DATA 1
- Friction: 1x E=+0.400R · 1.5x +0.386R · 2x +0.372R (robust)
- Per-symbol positives: AVAX +21.21/7, BCH +15.71/9, LINK +9.00/3,
  SOL +4.35/2, LTC +3.04/4. Negatives: ADA, BTC, DOT, ETH, XRP,
  NEAR, DOGE.
- Clustering: 47 weeks, max 3/week, effective sample by week **41.0**
  (v5 41.4) — independence preserved.

## Fragility / diagnosis
- Top-1 BCH short +22.67R = 31.6% of gross wins, 92% of net. Top-3
  (all shorts, TIME45D) = 56.0% of gross wins. Edge = 3 short tails.
- Why the gate failed mechanically: it removed 52 long signals but
  filled longs only fell 36->31 and their quality dropped (7/31 wins).
  Two effects: (1) permission is redundant with the breakout itself —
  a 120-bar-high close in a BTC-up regime is the same event counted
  twice, so surviving longs are late/chasing entries; (2) queue
  displacement — gated longs freed the single long slot for later,
  worse longs (BTC cell -5.27R is new). Direction permission needs
  to act on sizing or on a regime variable independent of the entry
  trigger, not as a redundant binary filter. That is a new frozen
  trial if pursued, not a tweak of SMA length (no grid).
- Short side unchanged +31.88R confirms sim isolation: the only
  moving part was longs, and it moved the wrong way.

## Next cycle options (freeze first, K=28)
A) Accept v5 (not v9) as Stage B paper candidate; slow journal,
   tools/education pivot carries revenue meanwhile.
B) Slot-allocation ranking (strongest breakout wins direction slot)
   on v5 — attacks queue displacement, the diagnosed failure mode
   in both v8 and v9.
C) Long sizing permission (half-risk longs, full-risk shorts) —
   calibration-faithful version of direction permission.
Any option: same gates, Stage B >=200 untouched mandatory before
live money or selling signals.
