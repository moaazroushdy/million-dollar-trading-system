# PDCA Cycle 172 Preflight — 2027-01-01 ~20:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2518 verdicts (2446 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last candle_close 18:45Z — 15m loop alive.
  +16 since cycle 171, all STAND ASIDE (CHOP_HAZARD 12, SIDEWAYS_RANGE 4),
  zero new candidates. K40 BULL passed-gate still 0/200.
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes — journal readers:
  candidate_funnel.py main() and gap_ledger.py main() parse signals.jsonl
  with unguarded json.loads per line. One truncated tail line (kill
  mid-append in run_pdca_15m journal(), unattended) crashes the funnel
  suite step and gap_ledger outright, while check_status and
  run_pdca_15m.already() already tolerate + surface it. A corrupt line
  must degrade to a counted, visible skip — never kill CHECK, never
  silently vanish.

## PLAN (one step, frozen gate)
- candidate_funnel.py + gap_ledger.py only: parse_signals(text) ->
  (rows, unparsable_count); main() uses it, payload/JSON gains
  unparsable_lines, AR/print surfaces it when >0. Row content/order
  for parsable lines unchanged.
- Gate: (1) both --selftest PASS incl. new corrupt-line cases
  (truncated tail + mid-file junk counted, good rows intact);
  (2) py_compile clean; (3) suite 15/15, alerts residue only;
  (4) live funnel verdicts_total unchanged, unparsable_lines=0;
  signals.jsonl only grows by loop.
- Reject if any gate fails; revert code.
