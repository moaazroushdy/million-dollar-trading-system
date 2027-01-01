# PDCA Cycle 174 Preflight — 2027-01-02 ~00:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2550 verdicts (2476 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 23 FAILURE),
  equity $96.68, 3 closed 0 open, last ok candle_close 22:30Z; +16 since
  cycle 173 (14 STAND ASIDE + 2 FAILURE, OKX HTTP 403 at 22:45Z), zero new
  candidates. Suite before DO: 15/15 ALL_GREEN 21.49s, alerts 0.
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes — finish the counted-skip law:
  k40_bull_cell, k46_pivot_shadow and wait_counterfactual still skip
  unparsable signals.jsonl lines SILENTLY (try/except: continue, no count,
  no alert). A truncated tail line would silently shrink K40/K46/WAIT
  ledgers — the exact silent-drop cycles 172-173 removed elsewhere.
  These are the last silent-skip signals readers in the CHECK suite.

## PLAN (one step, frozen gate)
- Those three files only: parse_signals(text) -> (rows, bad), same law as
  cycles 172-173; main() uses it; output JSON gains unparsable_lines;
  ALERT print when >0. Parsable row content/order unchanged; WAIT filter
  applied to parsed rows exactly as before.
- Gate: (1) parse_signals selftest case in each module (truncated tail +
  junk counted, blank ignored, good rows intact) + existing --selftest
  PASS; (2) py_compile clean; (3) suite 15/15 ALL_GREEN alerts 0;
  (4) live outputs unparsable_lines=0, verdict/ledger counts unchanged.
- Reject if any gate fails; revert code.
