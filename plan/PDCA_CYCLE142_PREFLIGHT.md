# PDCA Cycle 142 Preflight — 2026-12-28 16:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K diagnostic, K=48. Paper only, MaFin-original edge NOT proven.

## CHECK (MaFin-original first)
- 2065 verdicts at freeze (2005 STAND ASIDE / 45 WAIT / 3 TACTICAL
  GO / 12 FAILURE), +18 since cycle 141 freeze (2047): 16 STAND
  ASIDE + 2 FAILURE. Equity $96.68 (-$3.32), 3 closed 0 open 0 wins.
- NEW: 2 FAILURE rows 2026-12-28T13:15:28Z (HTTPError 403 +
  RemoteDisconnected) — second OKX failure event today, 4th in 24h
  window by event start; 13:15Z slots backfilled 13:31:52Z.
- K40 0/200, K46 blocked closed 12/200 E=-0.0005R, K48 unlocked 1
  (latest suite readings). Stage B 3/200.
- Turtle v17 background (one line): Stage B closed 2/200, open 0,
  cum -1.5425 pod-R.
- Something better for original MaFin? YES — cycle 141 counts
  FAILURE events/recency/class but not their COST: how long until
  both symbols produce a live verdict again (recovery), and how
  late the missed slot was backfilled. Coverage returns to 100%
  either way, so a 16-minute hole and a 16-hour hole look identical
  in every current surface. GO supply is the binding constraint
  (cycles 138/140); unmeasured supply holes are unmeasured supply.

## PLAN (one step, frozen)
- journal_integrity.py ships `failure_recovery` in
  JOURNAL_INTEGRITY.json + one JOURNAL_INTEGRITY_AR.md line:
  {events, recovered_events, unrecovered_events,
   recovery_min_median, recovery_min_max, recovery_min_last,
   backfilled_slots, unbackfilled_slots, backfill_lag_min_median,
   backfill_lag_min_max, backfill_lag_min_last, basis}.
- Event grouping identical to cycle 141 (FAILURE rows <=120s apart).
  Recovered = first non-FAILURE row per symbol (BTCUSDT, ETHUSDT)
  with ts_utc > event end exists for BOTH; recovery_min = minutes
  from event start to the later of those two first rows.
  Missed slot = floor15(event start); backfilled = earliest
  non-FAILURE row per symbol with candle_close_utc == missed slot
  and ts_utc > event end exists for both; backfill_lag_min =
  minutes from missed slot close to the later of those two rows.
  Pre-existing slot rows (ts <= event end) never count as backfill.
  No events / none recovered / none backfilled => counts 0,
  median/max/last None. Medians via statistics.median, round 2.
- Diagnostic only: NO new alert, NO gate/threshold/strategy/epoch
  change. MaFin untouched, ai_forecast pushes ZERO (owner revert
  pending).

## Verification (frozen)
- Selftest: existing cases + >=4 failure_recovery cases (recovered+
  backfilled pair, unrecovered tail event, pre-existing slot row not
  counted, none).
- Pre-existing audit fields identical vs cycle-141 code on frozen
  prefix-2065 rows (md5 ad4f42ba...) except generated_utc + new
  failure_recovery key; signals prefix-2065 md5 invariant.
- Full CHECK suite 14/14 ALL_GREEN alerts=0.
- Adopt only if all pass; then PDCA_LOOP section + GEMINI v14.1 +
  PDCA_LOG + cycle report. GitHub push via custom.github if
  filled, else declare blocker (standing: unfilled template).
