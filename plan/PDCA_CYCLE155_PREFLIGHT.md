# PDCA Cycle 155 Preflight — 2026-12-29 18:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original edge NOT proven. Non-K diagnostic, K stays 48.

## CHECK question
Is there something better to do for original MaFin? Owner decisions still
pending (derivatives wiring / universe expansion = new K + epoch resets;
MaFin revert commit). Within measurement-as-is: cycles 151-154 priced the
plan legs (stop %, entry distance, target distance, entry zone) but nobody
has audited whether the journalled plan geometry is internally consistent:
stop on the correct side of entry, TP1 between entry and TP2, entry inside
its zone, and journalled rr_tp2 equal to the recomputed |TP2-entry| /
|entry-stop|. A silent inconsistency here corrupts every R number downstream
(K40/K46 scoring, equity tracker). That is this cycle.

## Frozen definitions (declared before implementation)
- Actionable row: verdict in {WAIT, TACTICAL GO, GO}, direction in
  {LONG, SHORT}, numeric entry/stop/target_tp1/target_tp2 all > 0.
  Others excluded, counted, never imputed.
- sign = +1 LONG, -1 SHORT. Signed distances in trade direction:
  stop_d = sign*(entry-stop) (>0 = stop behind entry),
  tp1_d = sign*(target_tp1-entry), tp2_d = sign*(target_tp2-entry).
- Checks per row (booleans, counted, never repaired):
  stop_side_ok = stop_d > 0; tp1_side_ok = tp1_d > 0;
  tp2_side_ok = tp2_d > 0; tp_order_ok = 0 < tp1_d < tp2_d;
  all_ok = all four.
- rr_recomputed = tp2_d / stop_d when stop_d > 0 else None;
  rr_diff = rr_tp2 - rr_recomputed when rr_tp2 numeric and
  rr_recomputed is not None; rr_match = |rr_diff| <= 0.01
  (journalled rr is rounded to 2dp in the template audit).
- entry_in_zone when entry_zone parseable lo<hi: lo <= entry <= hi.
- Groups: overall, by verdict, by regime, by symbol, by direction;
  counts + shares for each check, rr_diff median/min/max.
- Descriptive only: no alert, no gate/threshold/plan change, no K.
  Any geometry fix mechanism = new frozen K spec + forward test,
  owner decision. An inconsistency found is reported, not silently fixed
  in the frozen ledgers.

## Verification plan
- Selftest cases in journal_integrity.py (mixed consistent/inconsistent
  + none).
- Pre-existing audit fields identical on frozen 2275 rows
  (signals md5 b37f1e6d... at freeze), new key only added.
- Full CHECK suite 14/14 via journal/check_runner.py, alerts read.
- Log PDCA_LOG + PDCA_LOOP + GEMINI changelog; push cycle files to
  moaazroushdy/million-dollar-trading-system via custom.github API.
  ai_forecast pushes ZERO (owner revert pending).
