# PDCA v8 Stage A — Report (executed 2026-12-17, frozen spec)

Mechanism: v5 Turtle identical (4h Donchian 120/60, cap max2/
1-per-direction, pod -15R/-25R, 2N ATR20 stop, 45d time stop);
ONE change — universe 12 -> 24 symbols. Added TRX APT ARB OP INJ
SUI SEI TIA FIL ATOM UNI ETC, all 71,616/71,616 candles (100%,
0 gaps) same 746d window, Binance Vision spot proxy, funding
absent on added (disclosed). K=26. Spec `PDCA_V8_PREFLIGHT.md`
frozen before run; sim `pdca_v8_sim.py` (v5 sim, universe/K/output
only, diff-verified) run once. Results `PDCA_V8_STAGE_A_RESULTS.json`,
quality `PDCA_V8_DATA_QUALITY.json`.

## Verdict: INCONCLUSIVE-SAMPLE (positive, diluted) — gate NOT passed
Universe expansion bought fills but diluted edge: E fell below
v5, PF dropped under gate, fragility worsened. 5 of 8 gates fail.
No Stage B, no live money, no signal selling. Paper only.

## Funnel (1.5x friction, gate variant)
898 candidates (24 symbols, 746d) -> 805 skipped correlation cap
-> **93 filled** (v5: 457 -> 69), 0 pod skips, pod never halved/
disabled. Cap is now the binding constraint: doubling universe
raised fills only +35%, because max-1-per-direction serializes
correlated breakouts regardless of symbol count. Effective sample
by week 48.3 (v5 41.4, v7 48.1); 60 weeks, max 4/week.

## Gate numbers (1.5x friction)
- Trades 93 (gate >=200) ✗ · Win 22.6% · Total **+14.76R**
- E[R] **+0.159R** (gate >=+0.15) ✓ marginal (v5 +0.399R)
- PF **1.207** (gate >=1.3) ✗ · Payoff **4.14x** (gate >=4x) ✓
  (avg win +4.10R / avg loss -0.99R — tail shape preserved)
- MaxDD 14.54R (v5 8.22R) · DSR K=26 **0.043** (gate >=0.65) ✗
- Top-3 removal E **-0.298R** ✗ (worse than v5 -0.196R)
- Max single loss 0.305% equity ✓
- Symbol cells < -5R: UNI -6.19/6, APT -5.17/6 ✗
- Long 51 trades **-11.83R** · Short 42 trades **+26.59R** —
  same asymmetry every cycle: all profit short, down window.
- Exits: STOP 66, CHANNEL 22, TIME45D 4, END_DATA 1.
- Friction: 1x E=+0.174R · 1.5x +0.159R · 2x +0.144R (robust).
- Per-symbol positives: BCH +20.96/9, AVAX +15.40/4, BTC +5.02/2,
  TRX +4.48/9 (best new), SOL +4.38/5, LTC +2.01/5, ARB +0.62/2.
  LINK 0 fills (displaced by cap queue order). New-12 net ≈ -13R
  ex-TRX; expansion mostly added correlated chop stops that
  occupied the single direction slot ahead of v5 tails.

## Fragility / diagnosis
BCH+AVAX = +36.36R vs net +14.76R — two symbols carry 246% of
net. Top-3 removal -0.298R. Universe expansion does not create
independent tails under a 1-per-direction cap; it creates queue
competition for the same slot, and first-arriving (often chop)
breakouts win the slot. Frequency mechanism must relax cap
intelligently (e.g. volatility/rank-based slot allocation) or
accept cap as independence price — both are new frozen trials,
not tweaks. Long bleed (-11.83R) persists across v5/v7/v8:
direction-permission remains the largest single leak.

## Next cycle options (freeze first, K=27)
A) Direction-permission on v5 12-sym (regime-gated longs) —
   attacks -11.8R leak directly; frozen regime def, no peeking.
B) Slot-allocation ranking on v8 24-sym (strongest breakout wins
   direction slot) — mechanism change, lookahead-safe ranking only.
C) Accept v5 as Stage B paper candidate, slow journal, tools/
   education pivot carries revenue meanwhile.
Any option: same gates, Stage B >=200 untouched mandatory before
live money or selling signals.
