# PDCA Cycle 18 / v15 Stage A — Cap Relaxation (2026-12-18, K=33)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.
Spec frozen in `PDCA_CYCLE18_PREFLIGHT.md` before execution. Sim
`pdca_v15_sim.py` reuses v11 candidates; v11 replay validity exact
(69 / E+0.4307 / +29.716, E/SE 1.066, eff. sample 41.4).
Results `PDCA_V15_STAGE_A_RESULTS.json`.

## Verdict: REJECTED — v11 remains champion, Stage B untouched
Gate verdict unchanged: NOT passed, paper only, no live money, no
signal selling. Stage B v11 forward 0/200, journal untouched
(96 verdicts: 95 STAND ASIDE, 1 known TACTICAL GO).

## What changed (ONE mechanism)
Cap max2/1-per-direction -> max3/2-per-direction, weights x2/3
(long 1/3, short 2/3 pod-R) for approx. constant aggregate pod risk.
Everything else identical to v11 (12 symbols, Donchian 120/60, 2N stop,
pod -15/-25, 1.5x friction + funding where present — BTC only in
Stage A bundles, caveat stands).

## Evidence (1.5x friction, pod-R)
- Funnel: 457 candidates -> 313 cap skips -> **144 filled** (v11: 69).
  Frequency doubled (70.6/yr vs 33.8/yr; 200 gate ~2.8y vs 5.9y) and
  effective sample rose 41.4 -> **54.0**. Both frequency checks pass.
- But total **+12.49** (v11 +29.72) ✗, E **+0.087**, E/SE **0.602**
  (v11 1.066) ✗, PF **1.231** ✗ <1.5, payoff 4.679 ✓,
  maxDD **11.01** ✗ >8 (v11 6.70), top-3 removal E **-0.103** ✗,
  worst cell DOT **-6.58** ✗ <-5, DSR K=33 **0.041**.
- Decision checks: 3/9 pass (fills, eff. sample, payoff). REJECTED.
- Marginal fills are adversely selected: the extra ~75 fills arrive
  while the pod is already full (mid-trend, correlated same-direction
  cluster) and net deeply negative after 2/3 rescaling of the original
  book. Longs 74 fills **-5.69**; shorts 70, +18.18. Thirds E
  -0.095/-0.040/+0.395: same back-loaded shape, first two thirds worse.
- Friction robust in direction: 1x total +13.44, 2x +11.53 — verdict
  does not flip at any tested cost.

## ACT / decision (per frozen rule)
- REJECTED. The cap is not a bottleneck to remove; it is a protective
  filter — cap-skipped candidates have negative marginal expectancy in
  this window, so frequency bought by relaxing it destroys total R and
  signal-to-noise. Combined with Cycle 17: neither more symbols nor a
  looser cap fixes frequency; both dilute. v11 champion + Stage B
  continue untouched.
- Next K=34 candidates, freeze-first: (A) exit-side 120/30 (demoted
  since Cycle 16, still untested), (B) non-K funding-complete Stage A
  re-score (fetch OKX funding for all 12, quantify cost understatement),
  (C) direction-asymmetry mechanism (longs bleed in every variant:
  v11 -2.17/36, v14 -5.11/50, v15 -5.69/74 — e.g. long quarter-risk or
  shorts-only, one frozen setting, no grid). Selection filters and
  cap/universe frequency plays remain falsified — do not revisit.
- Lesson -> GEMINI_STUDIO_INSTRUCTIONS v1.7: a concurrency cap that
  skips 85%+ of candidates may be protective, not wasteful — test
  marginal-fill expectancy before relaxing; frequency without E/SE
  improvement is dilution.
