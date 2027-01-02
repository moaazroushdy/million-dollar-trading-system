# PDCA Cycle 176 Preflight — 2027-01-02 ~04:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original edge NOT proven. Non-K operational, K=48.

## CHECK (MaFin-original first)
- 2586 verdicts (2510 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 25 FAILURE),
  equity $96.68, 3 closed 0 open, last candle_close 02:45Z.
  +18 since cycle 175: 16 STAND ASIDE + 2 FAILURE (OKX 403/disconnect
  01:00Z, slots recovered by catch-up backfill 01:00Z both symbols).
  Zero new candidates. Suite before DO: 15/15 ALL_GREEN 26.19s, alerts 0.
- Turtle v17 background (one line): closed 2/200, open 1 (AVAX SHORT
  entered 2027-01-02T00:00Z @5.413), cum -1.5425 pod-R.
- Something better for original MaFin? Yes — the dedup guard itself is
  the last silent-skip signals reader: run_pdca_15m.already() does
  try/except: continue on unparsable signals.jsonl lines (no count, no
  alert), and a non-dict JSON line crashes it on r.get() — killing the
  whole 15m DO run. Cycles 172-175 closed this in every CHECK reader +
  equity ledger; already() runs in the DO path, not the suite, and was
  missed. Worse: if the truncated line WAS that slot's verdict, already()
  silently returns False and the slot is re-journalled as a duplicate.

## PLAN (one step, frozen gate)
- journal/run_pdca_15m.py only: _journal_rows() -> (rows, bad) counting
  unparsable AND non-dict lines as bad (blank ignored), ALERT print once
  per process when bad>0; already() uses it. Dedup semantics for parsable
  dict rows unchanged (symbol + candle_open_ms + verdict != FAILURE).
- Gate: (1) selftest case (temp journal: truncated + junk + non-dict =
  bad 3, blank ignored, good row dedups, FAILURE row does not, missing
  file = no rows) + existing --selftest PASS; (2) py_compile clean;
  (3) live already() probe on real journal: bad=0, known slot True,
  unknown slot False, no ALERT; signals.jsonl md5 unchanged;
  (4) suite 15/15 ALL_GREEN alerts 0.
- Reject if any gate fails; revert code.
