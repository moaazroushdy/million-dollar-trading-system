# PDCA Cycle 42 — 2026-12-20 06:54 EET (proximity history ledger, non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
- v17 primary ran first: new closed 4H bar 2026-12-20T00:00Z, 0 signals,
  0 open, 0 closed, cum pod-R 0.0. Stage B 0/200, edge NOT proven.
- LTC LONG NEAR episode EXPIRED without entry: close 42.55 < channel hi
  44.39, now 1.774 ATR away (was 0.521); no symbol NEAR now, next NEAR
  SHORT 3.761 ATR. Display only.
- 439 verdicts (427 STAND ASIDE / 2 TACTICAL GO / 10 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT cf: 7 closed/7 wins, +2.168R per-signal / +0.632R per-episode,
  3 episodes NOT evidence; cf_stale_open=2 (ages 26.4/26.2h, provisional
  -$0.56/-$0.66, worsening); episode-2 open +$0.74 provisional.
- Integrity post-fix: coverage 100%/100% (63/63), lag median 1.93m /
  p95 3.27m; current_alerts = [LAG_P95_24H 15.91m] legacy only, clears
  after 2026-12-20T12:45Z.
- Something better? YES — the LTC near-miss left no durable record;
  snapshot-only proximity erases the NEAR denominator Stage B pacing
  needs.

## PLAN (frozen in PDCA_CYCLE42_PREFLIGHT.md, before testing)
Non-K bookkeeping: append-only journal/v17_proximity_history.jsonl, one
row/symbol/new closed 4H bar, dedup (symbol,last_bar), forming fields
never recorded; `history` summary (rows/bars/near_rows/near_episodes/
min_nearest_atr) in V17_PROXIMITY.json. No backfill, no alert change.

## DO / verification
Selftest 6/6 (dedup idempotent; episodes break on gap/side-flip/non-near;
empty history exact). Live: appended exactly 12 rows (bar 00:00Z, all
symbols), immediate re-run appended 0, history rows=12 bars=1 near=0
min_nearest_atr=1.774 (LTC). signals/equity/v17-state md5 identical.

## ACT
Adopted; wired into PDCA_LOOP, lesson -> GEMINI v4.1. K=39, paper only,
Stage B 0/200 decides. Next: NEAR episodes accumulate from today;
integrity alerts expected clean after 12:45Z; stale-open counting.
