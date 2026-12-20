# PDCA Cycle 43 — 2026-12-20 08:54 EET (integrity regression on alert surface, non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
- v17 primary ran first: last closed 4H bar 2026-12-20T00:00Z, 0 signals,
  0 open, 0 closed, cum pod-R 0.0. Stage B 0/200, edge NOT proven.
- 455 verdicts (443 STAND ASIDE / 2 TACTICAL GO / 10 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT cf: 7 closed/7 wins, +2.168R per-signal / +0.632R per-episode,
  3 episodes NOT evidence; cf_stale_open=2 (ages 28.4/28.2h, provisional
  -$0.45/-$0.56); episode-2 open +$0.64 provisional.
- Integrity post-fix: coverage 100%/100% (71/71), lag median 1.96m /
  p95 3.74m / max 7.71m; current_alerts=[LAG_P95_24H 15.81m] legacy only,
  clears after 2026-12-20T12:45Z. Proximity: none NEAR, LTC LONG nearest
  1.774 ATR; history rows=12 bars=1 near=0.
- Something better? YES — cycle 41's regression line (post-fix p95 >10m)
  had no consumer: check_status never read JOURNAL_INTEGRITY.json and ran
  before it, so a real regression alerted nowhere.

## PLAN (frozen in PDCA_CYCLE43_PREFLIGHT.md, before testing)
Non-K: CHECK order v17 -> journal_integrity -> check_status -> timing ->
wait -> proximity; check_status reports `integrity_post_fix` and alerts
only on self-clearing post-fix rules (missing/incomplete, stale >180m,
coverage <100%, lag p95 >10m). Legacy integrity alerts not forwarded.

## DO / verification
Synthetic temp-root 6/6 exact alert sets (clean+legacy => none; coverage
98.96 / p95 15.0 / stale 200m / missing / no-post_fix => exactly one each).
Live new order: integrity_post_fix {age 0.0m, coverage 100.0, p95 3.74,
max 7.71, legacy 39, clears 12:45Z}, alerts []; signals/equity/v17-state/
v17-journal md5 identical.

## ACT
Adopted; wired into PDCA_LOOP, lesson -> GEMINI v4.2. K=39, paper only,
Stage B 0/200 decides. Next: legacy LAG_P95_24H exits window after
12:45Z; stale-open counting; NEAR episodes accumulate.
