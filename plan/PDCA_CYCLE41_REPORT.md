# PDCA Cycle 41 — 2026-12-20 04:54 EET (post-fix integrity slice, non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
- v17 primary ran first: 0 signals, 0 open, 0 closed, cum pod-R 0.0,
  last closed 4H bar open 2026-12-19T20:00Z. Stage B 0/200, edge NOT proven.
- Proximity: LTC LONG NEAR 0.521 ATR closed, forming 1.377 ATR (42.99 vs
  hi 44.39, drifting away — entry at 04:00Z close unlikely); next ETH
  LONG 4.301 ATR. Display only.
- 423 verdicts (411 STAND ASIDE / 2 TACTICAL GO / 10 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT counterfactual: NEW episode 2 (2026-12-20T01:17Z ETH SHORT, pivot
  clearance -5.248 ATR, cf OPEN provisional +$0.41/100); 7 closed/7 wins,
  per-signal +2.168R, per-episode-first +0.632R, 3 episodes — NOT
  evidence, pivot gate unchanged. cf_stale_open=2 (first reading; the 2
  episode-0 opens crossed 24h still OPEN, provisional -$0.42/-$0.52).
- Integrity current_alerts = [LAG_P95_24H 15.91m] only; 24h coverage
  BTC 97.92% / ETH 95.83%, missing slots all pre-fix Dec-19 morning.
- Something better? YES — prove the remaining red alert is legacy
  pollution instead of re-deriving it by hand every cycle.

## PLAN (frozen in PDCA_CYCLE41_PREFLIGHT.md, before testing)
Non-K display only: journal_integrity `post_fix` block (24h window ∩
close > 2026-12-19T13:00Z): coverage, lag median/p95/max,
legacy_high_lag_rows_in_24h, lag_alert_clears_after_utc. Alerts unchanged.

## DO / verification
Synthetic: legacy fixture exact (coverage 100.0, p95 2.0, legacy 8,
clears = last legacy close +24h, LAG_P95_24H still fires); clean fixture
legacy 0 / clears null; prior fixtures unchanged — SELFTEST OK.
Live (anchor 2026-12-20T02:45Z): post-fix coverage BTC 100% ETH 100%
(55/55 slots each), lag median 1.92m / p95 3.44m / max 7.17m (110 rows)
vs 24h p95 15.91m; legacy_high_lag_rows_in_24h=51;
lag_alert_clears_after_utc=2026-12-20T12:45Z; current_alerts unchanged
[LAG_P95_24H 15.91m]. signals/equity/v17-state md5 identical.

## ACT
Adopted; wired into PDCA_LOOP, lesson -> GEMINI v4.0. K=39, paper only,
Stage B 0/200 decides. Next: integrity current_alerts expected clean
after 12:45Z if no new high-lag rows; LTC NEAR watch; cf_stale_open=2
counted evidence for eventual time-exit K decision (not yet).
