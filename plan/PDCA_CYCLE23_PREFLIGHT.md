# PDCA Cycle 23 Preflight — v18 regime-conditional participation (K=36)
Frozen 2026-12-18 18:54 EET, BEFORE any test run.
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
Journal 164 verdicts (162 STAND ASIDE, 2 TACTICAL GO, last 2026-12-18
16:48 UTC). Paper $100 equity $97.78 (2 closed stops, -$2.22, 0 open).
Stage B v11 0/200, gate NOT passed, paper only. Something better? YES:
cycle 22 queued exactly this — spend K=36 only on a mechanism attacking
first/mid-third flatness (v11 thirds: -0.068 / +4.789 / +23.198; last
third = 83% of total). No owner decision needed: Stage A POC on the
side, frozen Stage B v11 untouched.

## PLAN — ONE hypothesis (K 35 -> 36, logged before testing)
Mechanism: v11 is a 120-bar (20d, 4h) channel-breakout trend follower.
Breakouts fired from range regimes (no established directional trend)
are the classic false-breakout population (Wilder/Dennis: trend systems
need a trend). Flat first/mid thirds are consistent with range-regime
participation bleeding small losses while waiting.
Variant v18 = v11 EXACTLY (12 symbols, 4h, 120 breakout, 2xATR20 stop,
60 channel exit, half-risk longs, pod caps, hybrid funding, 1.5x
friction) + ONE entry filter: Wilder ADX(14) on the signal symbol's 4h
bars, computed at signal bar i using bars <= i only (zero lookahead),
must be >= 25 (Wilder's classic trending threshold — literature value,
NOT tuned on this data; no threshold grid will be run).
Skipped signal = flat, next signal search continues from i+1 (the
symbol is not locked into a phantom trade; this is participation
filtering, stated explicitly because it changes candidate generation).

## Frozen gate (co-primary E + total/year per cycle 22; all must pass)
Validity first: filter OFF must reproduce v11 hybrid exactly
(69 trades / +27.918 / E +0.4046) or the run is void.
1. E[R] >= +0.4046 (v11)
2. total pod-R >= +27.918 (= total/year >= 14.06, same 1.986y span)
3. PF >= 1.5
4. payoff >= 4.0
5. max DD <= 6.709R (v11)
6. top-3-removal E >= -0.169 (v11)
7. fills >= 40 (filter must not starve the system)
8. first+mid thirds total > +4.721 (v11 -0.068+4.789) — the flatness
   this mechanism exists to attack; thirds by entry time, same
   boundaries as cycle 22 (2025-08-18, 2026-04-17 UTC approx from
   sample span thirds — computed identically in code).
DSR at true K=36 reported, not a pass/fail here (Stage A screen;
Stage B frozen gates unchanged: >=200, E>=+0.15, DSR>=0.65, PF>=1.3,
payoff>=4). Timing metrics (MAE/MFE, bars held, stop-exit %) reported
per timing-first rule.
Adoption even if 8/8: NO silent replacement — v18 would still need
owner decision + new Stage B journal; v11 Stage B keeps running.
Any fail = REJECTED, no threshold retune (that would be a new K).
