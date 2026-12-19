# PDCA Cycle 36 Preflight — frozen before DO (2026-12-19 18:54 EET)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK facts
- v17 primary ran first: 0 alerts/signals/open/closed, last bar 12:00Z all 12.
- check_status: 343 verdicts (333 STAND ASIDE, 2 TACTICAL GO, 8 WAIT),
  equity $97.78 (-$2.22, 2 closed 0 open), Stage B v17 0/200, alerts [].
- WAIT cf: 8 signals / 2 episodes; ep0 closed +0.995R per-signal
  (+0.338 episode-first); ep1 = 3 new ETH SHORT WAITs (pivot -2.10/-1.90/
  -2.57 ATR), all PENDING_ENTRY provisional. Not evidence.
- Integrity current_alerts still red 24h (BTC 94.79%, ETH 91.67%, lag p95
  16.15m) — fixes <24h old, expected clear ~2026-12-20 13:00Z if clean.
- Something better? YES: Stage B v17 is silent for weeks between signals
  (~42.6/yr over 12 symbols) and owner has zero visibility of how close
  any symbol is to a 120-bar breakout. Silence reads as dead system.

## PLAN (one step, non-K)
`journal/v17_proximity.py`: read-only. Reuses turtle_v17_paper
fetch_bars/atr_wilder/SYMS (import, no copy). For each symbol: last closed
close vs next-bar entry channel = max high / min low of last 120 closed
bars (exact runner definition shifted one bar), distance in ATR(20) and %,
nearest side, forming-bar price distance too (labelled forming, never a
signal). Outputs V17_PROXIMITY.json + V17_PROXIMITY_AR.md ranked nearest
first; NEAR flag <=1.0 ATR (display only, no alert/threshold/gate change).
Frozen gate: fixture selftest exact (synthetic bars, known channel/ATR),
live run 12/12 symbols or errors journalled, signals/state md5 unchanged,
py_compile OK. K stays 39. No verdict/gate/threshold change. Paper only.
