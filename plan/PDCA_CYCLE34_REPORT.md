# PDCA Cycle 34 — Integrity window split: current health vs history (non-K, K=37)
2026-12-19 16:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE34_PREFLIGHT.md`.
Evidence: `PDCA_CYCLE34_RESULTS.json`.

## CHECK
v17 shadow 0/0/0 parity OK; check_status 327 verdicts (320 STAND ASIDE,
2 TACTICAL GO pre-schema, 5 WAIT), alerts none, equity $97.78 (-$2.22,
2 closed, 0 open), Stage B v11 0/200 gate NOT passed. Timing n=2
unchanged (median MAE 1.48R, MFE 0.30R, stop-first-then-target 1/2).
WAIT counterfactual unchanged: 3/5 closed, +0.995R per-signal /
+0.338R episode-first, 1 episode — not evidence, gate unchanged.
Cycle-33 alignment verified LIVE: slots >=13:00Z lag 1.36-3.74m
(median ~1.9m), 8/8 slots both symbols, 0 backfilled — vs systematic
15.04-16.08m pre-fix. Something better? YES — integrity alerts still
fire on all-history numbers (BTC 93.3% / ETH 89.39%, lag p95 16.19m)
although current operation is clean; permanently-red alerts get ignored.

## DO / ACT
`journal/journal_integrity.py`: rolling last-24h window anchored at max
candle_close — per-symbol coverage of 96 slots + lag median/p95/max;
new alerts LOW_COVERAGE_24H (<95%) / LAG_P95_24H (>10m) and
`current_alerts` (24h + duplicates/negative-lag/consistency).
Historical coverage/alerts unchanged and still reported.
Verified: selftest exact (old fixture historical+24h kinds; ancient-gaps/
clean-24h fixture -> historical LOW_COVERAGE, current_alerts []),
py_compile OK, signals.jsonl md5 unchanged
(59f84d037de7c72485b553ceddbe2f95, 327 rows).
Live reading, honest: last-24h still red — BTC 92.71% (89/96), ETH
89.58% (86/96), lag median 3.53m / p95 16.26m — because the cycle-32/33
fixes are only ~2h old and the window still contains pre-fix slots.
That is correct behaviour, not a failure: current_alerts clears only
when a full clean 24h has actually elapsed (~2026-12-20 13:00Z if
coverage/lag stay clean). Adopted. K=37, v11 champion, Stage B 0/200,
paper only, no live money, no signal selling.
Lesson -> GEMINI_STUDIO_INSTRUCTIONS v3.3. Next: watch current_alerts
clear on schedule; owner v17 decision still queued.
