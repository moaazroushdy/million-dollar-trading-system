# PDCA Cycle 31 — Preflight (frozen before testing)
2026-12-19 10:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Non-K (tooling/audit), K stays 37.

## CHECK (this cycle, before PLAN)
v17 shadow ran first: 0 signals/open/closed, bar 04:00Z, parity OK.
check_status: 277 verdicts (270 STAND ASIDE, 2 TACTICAL GO pre-schema,
5 WAIT), last signal 22.8m old, alerts none, equity $97.78 (-$2.22,
2 closed, 0 open), Stage B v11 0/200 gate NOT passed.
timing_outcomes n=2 unchanged (median MAE 1.48R / MFE 0.30R,
stop-first-then-target 1/2, BTC 24h window still provisional).
wait_counterfactual UPDATE: 2/5 cf trades now CLOSED_BE_AFTER_TP1
(R +0.338 episode-first, +0.334), 3 still OPEN provisional; per-signal
closed sum +0.672R, per-episode-first +0.338R, wins 2/2 closed.
Reading: in this ONE correlated ETH LONG episode the pivot gate has so
far cost, not saved — but n=1 episode, 3 exits unresolved, 3/5 were
pre-fix-bug era. NOT evidence to move 0.25 ATR. Threshold unchanged.
Something better to do? YES — every CHECK tool trusts signals.jsonl;
nothing has ever audited the journal itself. A silent 15m gap or a
duplicate verdict = a missed/double-counted GO candidate, and the
BTC/ETH count asymmetry (142 vs 135) is unexplained.

## PLAN (one step, frozen)
Build read-only `journal/journal_integrity.py` -> JOURNAL_INTEGRITY.json
+ JOURNAL_INTEGRITY_AR.md. Metrics frozen now:
- Per symbol: first/last candle_close, expected 15m slots in [first,last],
  present, missing slots (list, capped), coverage %.
- Duplicates: same (symbol, candle_close_utc) >1 row.
- Lag: ts_utc - candle_close_utc minutes: median / p95 / max; negative lag.
- Order: rows out of ts order; candle_close not on 15m boundary.
- Consistency: GO/WAIT rows missing entry/stop/TP1/TP2; STAND ASIDE with
  non-null entry; price <=0 or null; verdict/direction unknown values.
- Schema eras: rows with/without timing fields (pivot_clearance_atr key).
Frozen alert lines: duplicates>0, coverage<95% either symbol,
lag p95>10m, negative lag>0, consistency violations>0.
Known-answer synthetic fixture must fire exactly its planted alerts.
Input md5s unchanged (read-only). No rule/threshold/K change.
Adopt into PDCA_LOOP CHECK sequence only if fixture passes.
