# PDCA Cycle 175 Preflight — 2027-01-02 ~02:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original edge NOT proven. Non-K operational, K=48.

## CHECK (MaFin-original first)
- 2568 verdicts (2494 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 23 FAILURE),
  equity $96.68, 3 closed 0 open, last candle_close 00:45Z.
  +18 since cycle 174, all STAND ASIDE, zero new candidates.
  Suite before DO: 15/15 ALL_GREEN 22.41s, alerts 0.
- Turtle v17 background (one line): closed 2/200, open 1 (AVAX SHORT
  entered 2027-01-02T00:00Z @5.413, stop 5.6382), cum -1.5425 pod-R.
- Something better for original MaFin? Yes — the money ledger itself is
  the last silent-skip signals reader: equity_tracker.main() does
  try/except: continue on unparsable signals.jsonl lines (no count, no
  alert, nothing in state JSON). Cycles 172-174 closed this in every
  CHECK-suite reader, but equity_tracker is not a suite step (it runs in
  the 15m DO run) and was missed. A truncated GO line would silently
  drop a trade and shrink the $100 paper balance with no trace; a
  non-dict JSON line would crash main() on d.get().

## PLAN (one step, frozen gate)
- journal/equity_tracker.py only: parse_signals(text) -> (rows, bad)
  counting unparsable AND non-dict lines as bad (blank ignored);
  main() uses it; state JSON gains unparsable_lines; ALERT print when
  >0. Parsable dict row content/order and all trade math unchanged.
- Gate: (1) parse_signals selftest case (truncated tail + junk +
  non-dict counted, blank ignored, good rows intact) + existing
  --selftest PASS; (2) py_compile clean; (3) live equity run:
  unparsable_lines=0, balance $96.68 / closed 3 / open 0 unchanged,
  no ALERT re-fire; (4) suite 15/15 ALL_GREEN alerts 0.
- Reject if any gate fails; revert code.
