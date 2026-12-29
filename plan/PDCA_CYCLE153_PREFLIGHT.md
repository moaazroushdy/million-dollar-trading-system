# PDCA Cycle 153 Preflight — 2026-12-29 14:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original edge NOT proven. Non-K diagnostic, K stays 48.

## CHECK question
Is there something better to do for original MaFin? Owner decisions still
pending (derivatives wiring / universe expansion = new K + epoch resets;
MaFin revert commit). Within measurement-as-is: planned risk (151) prices
the stop in %/R and entry distance (152) prices fill feasibility, but the
reward side is only ever shown in R — how far price must actually travel
from entry to TP1/TP2 in ATR and % (and from signal price to TP2, total
travel) is nowhere on the CHECK surface. A 1.75R target 0.5 ATR away is a
different plan than 1.75R at 4 ATR. That is this cycle.

## Frozen definitions (declared before implementation)
- Actionable row: verdict in {WAIT, TACTICAL GO, GO} with numeric
  entry>0, numeric atr14_15m>0, and numeric target_tp1 or target_tp2.
  Others excluded, counted, never imputed.
- tp1_dist_atr = |target_tp1-entry|/atr14_15m (when tp1 numeric);
  tp2_dist_atr likewise. tp1_dist_pct / tp2_dist_pct =
  |target-entry|/entry*100.
- tp1_share_of_tp2 = tp1_dist_atr/tp2_dist_atr when both numeric and
  tp2_dist_atr>0 (how much of the reward leg the 50% partial captures).
- travel_to_tp2_atr = |target_tp2-price|/atr14_15m when price>0 numeric
  (signal price to final target, entry distance included).
- Groups: overall, by verdict, by regime, by symbol, by direction;
  tp2_dist_atr bands <1 / 1-2 / 2-4 / >=4. Medians/min/max per group.
- Descriptive only: no alert, no gate/threshold/target change, no K.
  Any target-geometry mechanism = new frozen K spec + forward test.

## Verification plan
- Selftest cases in journal_integrity.py (mixed + none).
- Pre-existing audit fields identical on frozen 2243 rows
  (signals md5 59ba5f69... at freeze), new key only added.
- Full CHECK suite 14/14 via journal/check_runner.py, alerts read.
- Log PDCA_LOG + PDCA_LOOP + GEMINI changelog; push cycle files to
  moaazroushdy/million-dollar-trading-system via custom.github API.
  ai_forecast pushes ZERO (owner revert pending).
