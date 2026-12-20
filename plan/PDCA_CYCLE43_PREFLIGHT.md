# PDCA Cycle 43 Preflight — frozen BEFORE testing (2026-12-20 08:54 EET)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K bookkeeping/tooling. K stays 39. Paper only, Stage B v17 0/200.

## CHECK evidence (this cycle, v17 ran first)
- v17 primary: last closed 4H bar 2026-12-20T00:00Z, 0 signals, 0 open,
  0 closed, cum pod-R 0.0. Stage B 0/200, edge NOT proven.
- 455 verdicts (443 STAND ASIDE / 2 TACTICAL GO / 10 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT cf: 7 closed/7 wins, +2.168R per-signal / +0.632R per-episode,
  3 episodes NOT evidence; cf_stale_open=2 (ages 28.4/28.2h, provisional
  -$0.45/-$0.56); episode-2 open +$0.64 provisional.
- Integrity post-fix: coverage 100%/100% (71/71), lag median 1.96m /
  p95 3.74m / max 7.71m; current_alerts=[LAG_P95_24H 15.81m] legacy only,
  clears after 2026-12-20T12:45Z. Proximity: none NEAR, LTC LONG nearest
  1.774 ATR; history rows=12 bars=1 near=0.
- Something better? YES — cycle 41 declared "post-fix p95 >10m = real
  regression", but nothing ALERTS on it: check_status (the alerts surface)
  never reads JOURNAL_INTEGRITY.json, and it runs BEFORE journal_integrity
  in the CHECK order, so even a reader would see last cycle's file. A
  coverage/lag regression today is visible only if a human opens a second
  file every cycle — exactly the silent-failure class cycles 31-34 fixed.

## PLAN (one step, frozen)
1. CHECK order becomes: v17 -> journal_integrity -> check_status ->
   timing_outcomes -> wait_counterfactual -> v17_proximity (integrity only
   reads signals.jsonl, no dependency broken).
2. check_status.py reads JOURNAL_INTEGRITY.json and reports
   `integrity_post_fix` {generated_age_min, min_coverage_pct, lag_p95_min,
   lag_max_min, legacy_high_lag_rows_in_24h, lag_alert_clears_after_utc}.
3. Frozen alert rules (all self-clearing, no permanent false alarm):
   - integrity file missing/unparsable/post_fix absent -> alert
     (CHECK incomplete is a real defect, not history).
   - generated age >180m -> alert (cycles ~2h; stale = integrity not run).
   - post_fix min coverage <100% -> alert (a missing slot in the last
     24h post-fix window = invisible GO candidate; clears in <=24h).
   - post_fix lag p95 >10m -> alert (cycle-41 regression line; clears as
     window slides).
   Legacy `current_alerts`/`alerts` from integrity are NOT forwarded
   (cycle-39/41 lesson: legacy pollution must not re-enter the alert
   surface; it stays visible in JOURNAL_INTEGRITY.json itself).
4. Arabic CHECK_STATUS_AR.md gains one integrity line.

## Acceptance (frozen)
Synthetic temp-root cases, exact alert sets:
(a) clean post-fix + legacy current_alerts present -> no integrity alert;
(b) coverage 98.96 -> exactly the coverage alert;
(c) lag p95 15.0 -> exactly the p95 alert;
(d) generated 200m ago -> exactly the stale alert;
(e) file missing -> exactly the missing alert;
(f) post_fix absent -> exactly the missing/incomplete alert.
Live: integrity fresh -> check_status alerts [] and integrity_post_fix
matches JOURNAL_INTEGRITY.json numbers; signals/equity/v17-state md5
identical before/after check_status re-run. No strategy/threshold/K change.
