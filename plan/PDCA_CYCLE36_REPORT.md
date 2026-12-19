# PDCA Cycle 36 — v17 proximity gauge (non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Preflight frozen first: PDCA_CYCLE36_PREFLIGHT.md.

## CHECK
v17 primary first: 0 alerts/signals/open/closed, last bar 12:00Z x12.
343 verdicts (333 STAND ASIDE, 2 TACTICAL GO, 8 WAIT), equity $97.78
(-$2.22, 2 closed 0 open), Stage B v17 0/200 gate NOT passed, alerts [].
WAIT cf 8/2 episodes: ep0 +0.995R per-signal (+0.338 ep-first), ep1 =
3 new ETH SHORT WAITs pivot -2.10/-1.90/-2.57 ATR, all PENDING_ENTRY
provisional — not evidence. Integrity current_alerts red 24h honestly
(BTC 94.79%, ETH 91.67%, lag p95 16.15m), expected clear ~12-20 13:00Z.
Something better? YES — v17 silence between signals is indistinguishable
from a dead runner; owner had no distance-to-breakout visibility.

## DO/ACT (adopted)
journal/v17_proximity.py: imports fetch_bars/atr_wilder/SYMS from runner
(no copy), next-bar 120-bar channel distance in ATR+% ranked, NEAR<=1
ATR display only, forming price labelled. Selftest exact 3/3, py_compile
OK, live 12/12 errors {}, signals/state/journal md5 unchanged.
First reading 2026-12-19 16:56Z: nearest LTC LONG 1.373 ATR (3.24%,
close 43.23 vs hi 44.63), then NEAR SHORT 3.719, ETH LONG 4.231,
BTC SHORT 6.224; nothing NEAR. Silence = market distance, proven.
Wired into PDCA_LOOP CHECK. Lesson -> GEMINI v3.5. K=39, paper only,
edge NOT proven, Stage B v17 0/200 decides.
