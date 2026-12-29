# PDCA Cycle 151 Preflight — 2026-12-29 10:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original edge NOT proven. Non-K diagnostic, K stays 48.

## CHECK question
Is there something better to do for original MaFin? Owner decisions still
pending (derivatives wiring / universe expansion = new K + epoch resets;
MaFin revert commit). Within measurement-as-is: stop distance is journalled
in ATR (stop_atr) and ATR% now ships (cycle 150), but the planned risk in
price-% — the unit that sets notional at 1% risk, whether the 3x cap ever
binds, and how much of 1R the 0.07%/side cost (1.5x at gate) eats — is
nowhere on the CHECK surface. That is this cycle's one step.

## Frozen definitions (declared before implementation)
- Actionable row: verdict in {WAIT, TACTICAL GO, GO} with numeric entry>0
  and numeric stop != entry. Others counted as excluded, never imputed.
- stop_pct = |entry-stop|/entry*100.
- tp1_r / tp2_r = |tp-entry|/|entry-stop| when tp numeric, else absent.
- implied_notional_x at 1% risk = 1/stop_pct (risk fraction / stop
  fraction). Cap binds iff implied_notional_x > 3 (stop_pct < 1/3).
- cost_drag_r base = 0.14/stop_pct (2 sides x 0.07% of notional, in R);
  at 1.5x friction = 0.21/stop_pct. Funding/gap NOT included (declared).
- Groups: overall, by verdict, by regime, by symbol; stop_pct bands
  <0.5 / 0.5-1 / 1-1.5 / >=1.5. Medians/min/max per group.
- Descriptive only: no alert, no gate/threshold/sizing change, no K.
  Any sizing/cost mechanism = new frozen K spec + forward test + owner.

## Verification plan
- Selftest cases in journal_integrity.py (mixed + none).
- Pre-existing audit fields byte-identical on frozen 2211 rows
  (prefix md5 9d79cca0...), new key only added.
- Full CHECK suite 14/14 via journal/check_runner.py, alerts read.
- Log PDCA_LOG + PDCA_LOOP + GEMINI changelog; push cycle files to
  moaazroushdy/million-dollar-trading-system via custom.github API.
  ai_forecast pushes ZERO (owner revert pending).
