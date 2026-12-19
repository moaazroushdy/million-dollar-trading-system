# PDCA Cycle 29 — timing-outcome measurement tool (non-K, K=37)
2026-12-19 06:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE29_PREFLIGHT.md`.
Evidence: `PDCA_CYCLE29_RESULTS.json` (= journal/TIMING_OUTCOMES.json).

## CHECK
251 verdicts (244 STAND ASIDE, 2 TACTICAL GO pre-schema, 5 WAIT), alerts none
(check_status.py), equity $97.78 (-$2.22, 2 closed, 0 open), Stage B v11 0/200
gate NOT passed, v17 shadow 0/0/0 bar parity OK. Cycle-28 pivot fix verified
live: new WAITs 03:31/03:45Z carry real pivot 1573.74, clearance -1.27/-0.92
ATR, correctly WAIT. Something better? YES — timing is metric #1 yet
mae_r/mfe_r/bars_to_exit/exit_reason/stop_first_then_target were null at
signal time and never filled by any code.

## DO
`journal/timing_outcomes.py` (read-only, input md5s unchanged, synthetic
LONG/SHORT known-answer pass): per CLOSED paper GO trade, OKX 1m over
[fill, fill+24h] -> MAE/MFE R (raw wick), entry delay, time to exit,
stop-first-then-target. First measurement (n=2, hypothesis-grade only):
ETH SHORT: MAE 1.12R, MFE 0.0R, delay 0.15m, stopped 15m, TP1 touched 150m
after fill = stop-first-then-target TRUE. BTC SHORT: MAE 1.85R (exit-minute
wick through the stop; tracker books exit at 1R stop, so gap slippage is
understated — cost caveat), MFE 0.60R, entry delay 145m (9.7 bars15),
exit 93m, TP1 not touched yet, 24h window incomplete = provisional.

## ACT
Adopted; PDCA_LOOP CHECK now runs it every cycle. K=37, v11 champion,
Stage B 0/200 gate NOT passed, paper only, no live money, no signal
selling. Lesson -> GEMINI_STUDIO_INSTRUCTIONS v2.8. Next: owner v17
decision queued; watch first schema-era GO clearance; K only outside
falsified families.
