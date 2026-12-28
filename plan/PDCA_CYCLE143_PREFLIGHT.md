# PDCA Cycle 143 Preflight — frozen before DO (2026-12-28 18:54 EET)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K diagnostic, K=48. Paper only, edge NOT proven, no gate/alert/epoch change.

## CHECK question
Is there something better for MaFin-original? YES: every journal row
carries data_caveats (degraded derivatives / synthetic basis) but no
surface quantifies it — the forward sample may have been judged
entirely on degraded inputs, invisible behind coverage/equity lines.

## Frozen mechanism
journal_integrity.audit() ships caveats_summary in JSON + AR line:
- rows, rows_with_caveats, distinct_caveat_strings, top string count
- token flags (substring, case-insensitive): funding_present,
  derivatives_empty, taker_neutral, basis_synthetic_zero,
  binance_geo_blocked — counts + share of rows_with_caveats
- actionable subset (WAIT/GO/TACTICAL GO): rows + derivatives_empty
  count/share (were actionable verdicts judged on degraded data?)
- last-24h (anchor=max ts_utc): rows + derivatives_empty count/share
- first/last ts_utc with derivatives_empty
Diagnostic only: no alert, no threshold, no engine change. Wiring real
derivatives remains owner decision (epoch reset, cycle 52).

## Gate for adoption
Selftest fixtures (all-degraded / mixed / no-caveats) PASS; pre-existing
audit fields identical on frozen rows except generated_utc + new key;
signals prefix md5 invariant; suite 14/14, alerts unchanged.
