# PDCA Cycle 17 / v14 Stage A — Universe Expansion (2026-12-18, K=32)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.
Spec frozen in `PDCA_CYCLE17_PREFLIGHT.md` before execution (one
documented pre-results addendum: funding criterion corrected to v11's
actual "where present" treatment after DQ metadata showed 11/12
original bundles also have zero funding rows; no extra-symbol
performance had been computed). Sim `pdca_v14_sim.py` reuses v11
functions unchanged; v11 replay validity exact (69 / E+0.4307 /
+29.72). Results `PDCA_V14_STAGE_A_RESULTS.json`.

## Verdict: REJECTED — v11 remains champion, Stage B untouched
Gate verdict unchanged: NOT passed, paper only, no live money, no
signal selling. Stage B v11 forward 0/200, journal untouched.

## What changed (ONE mechanism)
Universe 12 -> 24 symbols: all 12 extra cached bundles
(APT ARB ATOM ETC FIL INJ OP SEI SUI TIA TRX UNI) passed the frozen
DQ gate (each 4,477 4h bars, 100% coverage vs BTC, max gap 0.17d,
100% OHLC sane). Everything else byte-identical to v11: Donchian
120/60, 2N stop, cap max2/1-per-direction, long half-risk, pod
-15/-25, 1.5x friction + funding where present (BTC only, 293 rows —
Stage A funding mostly absent, caveat below).

## Evidence (1.5x friction, pod-R)
- Funnel: 898 candidates -> 806 cap skips (90%) -> **92 filled**
  (v11: 457 -> 388 -> 69). Frequency gain real: +33% fills,
  45.0/yr vs 33.8/yr; 200-trade gate would take ~4.4y vs 5.9y.
  But effective sample only 41.4 -> 48.1 (+16%): clustering eats
  half the gain, exactly the cap/correlation warning in preflight.
- E **+0.233** (v11 +0.431) ✗ frozen >=0.35 · Total **+21.47**
  (v11 +29.72) · PF **1.436** (1.828) ✗ >=1.5 · Payoff 4.856 ✓
- MaxDD **11.36** (6.70) ✗ <=10 · Top-3 removal E **-0.210**
  (-0.158) ✗ >-0.05 · DSR K=32 **0.046** · Worst cell UNI -4.65 ✓
- Decision checks: 3/7 pass (fills, payoff, cell). REJECTED.
- Extra symbols: 45 fills netting **-12.01 pod-R**; original-12
  subset 47 fills +33.47 (cap displacement changed which original
  trades filled — universe expansion under a tight cap is partly a
  selection change, not pure addition).
- Long bleed worsened: 50 longs **-5.11** (v11 -2.17/36);
  shorts 42, +26.57. Direction asymmetry untouched again.
- Uncertainty (Cycle 16 lesson applied): sd 2.94, SE 0.307,
  E/SE 0.76 (v11 1.06) — more trades, weaker signal per trade,
  CI not materially tighter in relative terms. Chronological
  thirds E -0.284 / +0.261 / +0.706: same back-loaded shape.
- Friction robust: 1x E+0.244, 2x E+0.223.

## ACT / decision (per frozen rule)
- REJECTED. Universe expansion alone buys frequency at the cost of
  dilution: the added symbols are net-negative in this window and
  the cap turns expansion into displacement. v11 champion + Stage B
  continue untouched.
- Frequency problem remains unsolved: cap max2/1-per-direction is
  now measured as the binding bottleneck (90% of candidates skipped).
  Next K=33 candidates, freeze-first: (A) cap relaxation POC on v11
  base (max3 total, sizing scaled to keep pod risk constant — attacks
  the measured bottleneck directly), (B) exit-side 120/30 (demoted
  since Cycle 16), (C) funding-complete Stage A re-score (fetch OKX
  funding for all 12, quantify Stage A cost understatement; non-K
  audit). Selection filters remain falsified — do not revisit.
- Lesson -> GEMINI_STUDIO_INSTRUCTIONS v1.6: under a tight
  concurrency cap, universe expansion is displacement, not addition;
  measure effective sample, not fills, and check the added subset's
  net R before claiming a frequency win.
