# PDCA Cycle 41 Preflight (frozen before testing) — 2026-12-20 04:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline. Non-K tooling, K=39.

## CHECK evidence
- v17 primary ran first: 0 signals/open/closed, cum pod-R 0.0, last closed
  4H bar open 2026-12-19T20:00Z. Stage B 0/200, edge NOT proven.
- Proximity: LTC LONG NEAR 0.521 ATR on closed bar but forming 1.377 ATR
  (42.99 vs hi 44.39, drifting away); next nearest ETH LONG 4.301 ATR.
- 423 verdicts (411 STAND ASIDE / 2 TACTICAL GO / 10 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT counterfactual: NEW episode 2 (2026-12-20T01:17Z ETH SHORT,
  pivot clearance -5.248 ATR, cf OPEN provisional +$0.41/100); 7 closed/7
  wins, per-signal +2.168R, per-episode-first +0.632R, 3 episodes — still
  NOT evidence, pivot gate unchanged. cf_stale_open=2 (first reading,
  cycle-40 watch resolved: the 2 opens crossed 24h, still OPEN).
- Integrity: current_alerts = [LAG_P95_24H 15.91m] only; 24h coverage
  BTC 97.92% / ETH 95.83% (missing slots all 2026-12-19 morning, pre-fix);
  24h lag median 2.06m. Post-alignment-fix rows (close > 2026-12-19T13:00Z)
  lag median ~1.9m / p95 ~3.4m by registration_lag_min field.
- FINDING: the one remaining current alert is legacy pollution — pre-fix
  ~16m-lag rows inside the rolling 24h window — but nothing in the output
  proves that; every cycle until ~13:00Z today must re-derive it by hand
  or risk ignoring a real lag regression hiding behind the same alert.
- Something better? YES — report the post-fix slice of the 24h window and
  when the legacy rows exit it, display only, alerts unchanged.

## PLAN (one step)
journal/journal_integrity.py: audit(rows, fix_ts=FIX_TS) with
FIX_TS=2026-12-19T13:00:00Z (alignment live-verified cycle 34). New
`post_fix` block = intersection of last-24h window with close > fix_ts:
per-symbol expected/present/coverage, lag median/p95/max, rows,
legacy_high_lag_rows_in_24h (in-window, close <= fix_ts, lag > 10m),
lag_alert_clears_after_utc = max such close + 24h (null if none).
Arabic md line added. alerts/current_alerts logic UNCHANGED (no masking).

## Frozen acceptance
1. Synthetic: fix at T0; 8 pre-fix in-window rows lag 16m + full post-fix
   15m slots lag 2m for 1 symbol => post_fix coverage 100.0, lag p95 2.0,
   legacy_high_lag_rows_in_24h == 8, clears == last pre-fix close + 24h,
   and current_alerts still contains LAG_P95_24H (unchanged behaviour).
2. Synthetic clean: no legacy rows => clears is None, legacy == 0.
3. Existing selftest fixtures still pass unchanged.
4. Live: post_fix coverage >= 24h coverage per symbol, post_fix lag p95
   < 24h lag p95, legacy > 0, clears_after within 2026-12-20 (UTC date),
   current_alerts unchanged vs pre-change run at same anchor (modulo new
   15m rows), signals/equity/v17 state md5 invariant except 15m runner rows.
