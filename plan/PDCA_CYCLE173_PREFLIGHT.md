# PDCA Cycle 173 Preflight — 2027-01-01 ~22:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2534 verdicts (2462 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last candle_close 20:45Z — 15m loop alive.
  +16 since cycle 172, all STAND ASIDE, zero new candidates.
  Suite 15/15 ALL_GREEN 22.96s, alerts 0 (Dec29-31 residue cleared).
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes — finish cycle 172's job:
  five CHECK-suite readers still parse signals.jsonl unguarded
  (journal_integrity step 2, k48_bias_shadow, payoff_template_audit,
  supply_pacing, pivot_margin_audit). One truncated tail line crashes
  them (integrity first, masking check_status), while funnel/gap_ledger
  now degrade to counted skips. Same law for all: counted, visible skip.

## PLAN (one step, frozen gate)
- Those five files only: parse_signals(text) -> (rows, bad) same as
  cycle 172; main() uses it; output JSON gains unparsable_lines;
  ALERT print when >0. Parsable row content/order unchanged.
  pivot_margin keeps ts_utc dict built from parsed rows.
- Gate: (1) each module parse_signals unit-checked (truncated tail +
  junk counted, good rows intact) + existing --selftest PASS where present;
  (2) py_compile clean; (3) suite 15/15 ALL_GREEN alerts 0;
  (4) live outputs unparsable_lines=0, verdict counts unchanged.
- Reject if any gate fails; revert code.
