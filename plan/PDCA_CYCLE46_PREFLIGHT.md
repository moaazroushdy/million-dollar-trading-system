# PDCA Cycle 46 Preflight — 2026-12-20 14:57 EET (frozen BEFORE scoring)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original first; Turtle v17 background one line.

## CHECK facts (12:55Z run)
- MaFin-original: 503 verdicts (491 STAND ASIDE / 2 TACTICAL GO / 10 WAIT),
  equity $97.78 (-$2.22, 2 closed, 0 open), alerts [].
- K40 bull cell: forward candidates 0, closed episodes 0/200, blocked 0.
- Directional candidates ever: 12/503 (2.4%). Pivot gate blocked 10/10
  schema-era candidates (clearance max 0.0, need >=+0.25 ATR); the only
  2 GO ever taken were pre-gate shorts, both stopped (-1.11R, -1.12R).
- Blocked-WAIT counterfactual (pre-spec, mined motivation only):
  3 episodes, episode-first +0.925R, 8/8 closed per-signal wins.
- rr_tp2 is near-constant (1.65/1.77/1.87/1.88) and stop_atr median 2.92
  (8/12 > 2.5 flag): a short-side payoff gate on rr (queued K46 idea)
  would be degenerate on forward fields. Rejected as this cycle's lever
  on measurement grounds, not tuned around.
- Turtle v17 (background): 0 open / 0 closed, Stage B 0/200, alerts 0.
- Something better for original MaFin? YES — candidate supply is the
  binding constraint (K40 cannot reach 200 if the pivot gate blocks
  100% of optimizer candidates), and whether the gate helps or strangles
  MaFin-original is untested forward. Entry-timing backtest (pivot
  E +0.144R, n=258/409 pass) was a different signal population than
  rare optimizer GO pullbacks (0/10 pass forward).

## PLAN — ONE lever, K46
Freeze K46 pivot-gate shadow test (plan/MAFIN_K46_FROZEN_SPEC.md):
epoch candle_close >= 2026-12-20T13:00:00Z; unit = episode-first
timing-blocked candidate (WAIT + verdict_original GO/TACTICAL GO +
TIMING_PIVOT_FAIL), scored counterfactually with equity_tracker.simulate
unchanged; post-gate GO candidates in same epoch reported beside it as
the gate-passed arm. No live behaviour change: gate, alerts, equity,
K40 spec/epoch all untouched. Adoption (gate change) only via frozen
gate in spec + owner decision; any gate change = new K40 epoch too
(K40 candidate is post-gate by definition) — stated now, not later.
Ledger: journal/k46_pivot_shadow.py, read-only, selftest first,
CHECK-order only (not wired into 15m runner this cycle).
