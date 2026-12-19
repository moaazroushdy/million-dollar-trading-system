# PDCA Cycle 32 — Missing-slot root cause + catch-up fix (non-K, K=37)
2026-12-19 12:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE32_PREFLIGHT.md`.
Evidence: `PDCA_CYCLE32_RESULTS.json`.

## CHECK
v17 shadow 0/0/0 parity OK; check_status 293 verdicts (286 STAND ASIDE,
2 TACTICAL GO pre-schema, 5 WAIT), alerts none, equity $97.78 (-$2.22,
2 closed, 0 open), Stage B v11 0/200 gate NOT passed. Timing n=2
unchanged. WAIT counterfactual unchanged (2/5 closed +0.672R per-signal
/ +0.338R episode-first, 3 open, 1 episode). Journal integrity alerts
persist: BTC 92.59% (150/162), ETH 88.27% (143/162), lag median 4.08m /
p95 16.19m. Something better? YES — cycle 31's next step: root-cause
the missing slots before any strategy work.

## Root cause (evidence, not guess)
Lag is bimodal (~1-4m or ~15.5m) and asymmetric by symbol (12-19
median BTC 15.30m vs ETH 2.35m) — impossible if both legs shared one
fresh bundle, BTC runs first. Slot bands (BTC/ETH): early/early 68,
late/late 59, late/early 10, early/late 1, late/missing 12,
missing/early 5, missing/missing 7. Stamp minute %15=14 produced 96
late rows and 0 early; %15=0 mixed 65 early / 42 late. Zero FAILURE
rows exist, so legs never exceptioned — they duplicate-skipped or the
bundle jumped over their slot.
Mechanism: `build_bundle_okx.py` builds BTC then ETH sequentially
(line 31), dropping the forming candle at fetch time (lines 27-28);
the runner processed only each bundle's LAST candle. A build
straddling a 15m boundary (dispatch ~1m before close, build ~1-2m)
gives BTC the previous slot (lag ~15.5m) and ETH the new slot
(lag ~1.4m); ETH's previous slot and BTC's new slot are jumped over
and, with no catch-up, permanently missing. Example 2026-12-18 stamp
1045: BTC slot 10:30Z lag 15.9m, ETH slot 10:45Z lag 1.4m, ETH 10:30Z +
BTC 10:45Z never journaled. The 12-18 "lag regime" was dispatch
phase vs boundary, not slow legs (ETH-BTC leg gap median 29s).

## DO / ACT
Fix in `journal/run_pdca_15m.py` (non-K): `pending_slots(cap=4)`
processes every unjournaled slot among the bundle's last 4 closed
candles, oldest first, `end_time` pinned per slot — the engine slices
candles/funding/spot to <= end_time (`orchestrator.py:287`), so a
catch-up verdict uses no data after its slot (zero lookahead).
Timing fields computed on the sliced bundle; rows carry `backfilled`
+ `registration_lag_min`; a backfilled GO gets no screenshot (the
on-disk bundle contains later candles); FAILURE rows now carry the
candle identity and retry within the cap; slots older than 1h stay
missing and visible — history is not rewritten. Equity tracker fills
only after `ts_utc`, so a backfilled GO cannot fill in the past.
Verified: synthetic fixture exact (journaled skipped, FAILURE
retried, beyond-cap excluded, symbol isolation), py_compile OK,
signals.jsonl md5 unchanged by this cycle. Not run live here to avoid
overlapping the 15m cron on shared bundle files; the next 15m run
exercises it and `already()` prevents duplicates.
Adopted. K=37, v11 champion, Stage B 0/200, paper only, no live
money, no signal selling. Lesson -> GEMINI_STUDIO_INSTRUCTIONS v3.1.
Judge the fix by coverage of NEW slots from 2026-12-19 13:00 EET;
historical coverage stays <95% honestly. Next: verify catch-up rows /
new-slot coverage; split integrity alert historical vs last-24h;
owner v17 decision still queued.
