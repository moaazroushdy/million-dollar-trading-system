# PDCA Cycle 24 Preflight — v19 pod drawdown sizing (K=37)
Frozen 2026-12-18 20:54 EET, BEFORE any test run.
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
Journal 176 verdicts (174 STAND ASIDE, 2 TACTICAL GO, last 2026-12-18
18:30 UTC candle). Paper $100 equity $97.78 (2 closed stops, -$2.22,
0 open). Stage B v11 0 open / 0 closed, gate 0/200 NOT passed, paper
only. Something better? YES: cycle 23 closed selection family (5th
falsification) and queued sizing/exit/universe-economics or non-K audit.
Audit found a sizing inconsistency worth one K: standing risk rule
(GEMINI_STUDIO_INSTRUCTIONS rule 5, from masters pod discipline) says
pod stops -5R halve / -7.5R disable, but v11 code halves only at 15R
drawdown and disables at 25R — thresholds that never bound in Stage A
(maxDD 6.709R), i.e. the champion effectively runs with NO drawdown
sizing control. That is untested risk architecture, not a tuned knob.

## PLAN — ONE hypothesis (K 36 -> 37, logged before testing)
Mechanism: trend-following pod-R is tail-concentrated (last third 83%
of total, cycle 22); the first/mid-third bleed is where equity dies
before the tail arrives. Halving size after a 5R peak-to-trough
drawdown (and disabling at 7.5R, per standing rule — literature/pod
values, NOT fitted to this data; no threshold grid will be run)
should cut maxDD and first/mid bleed at the cost of slower recovery
if the tail arrives while halved. This changes SIZING only: same
candidates, same entries/exits, same selection (closed family not
reopened), same concurrency caps, half-risk longs, hybrid funding,
1.5x friction.
Variant v19 = v11 EXACTLY except pod state thresholds in
run_portfolio: halved when hw-cum >= 5.0 (was 15.0), disabled when
hw-cum >= 7.5 (was 25.0). Halved = weight x0.5 for new entries while
condition holds at entry-settlement time (same semantics as v11 code;
state evaluated on closed trades before each entry, zero lookahead).
Note stated in advance: once disabled, no re-enable (v11 semantics);
if disable triggers before the last-third tail, total will collapse —
that is the falsification path, accepted before testing.

## Frozen gate (co-primary E + total per cycle 22; all must pass)
Validity first: thresholds 15/25 must reproduce v11 hybrid exactly
(69 trades / +27.918 / E +0.4046) or the run is void.
1. E[R] >= +0.4046 (v11)
2. total pod-R >= +27.918 (total/year >= 14.06, same span)
3. PF >= 1.5
4. payoff >= 4.0
5. max DD <= 6.709R (v11) — the metric this mechanism exists to cut;
   expect strictly lower, report actual
6. top-3-removal E >= -0.169 (v11)
7. fills >= 40 (disable must not starve the system)
8. first+mid thirds total > +4.721 (v11) — bleed control claim
DSR at true K=37 reported, not pass/fail (Stage A screen; Stage B
frozen gates unchanged: >=200, E>=+0.15, DSR>=0.65, PF>=1.3,
payoff>=4). Timing metrics reported per timing-first rule.
Adoption even if 8/8: NO silent replacement — owner decision + new
Stage B journal; v11 Stage B keeps running untouched.
Any fail = REJECTED, no threshold retune (that would be a new K).
