# PDCA Cycle 171 Preflight — 2027-01-01 ~18:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2502 verdicts (2430 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last signal age 8.9m — 15m loop alive.
  +16 since cycle 170, all STAND ASIDE, zero new candidates.
- Alerts: integrity rows-behind 16 (standalone check_status), Dec29-31
  residue coverage/lag clearing 19:45Z/20:00Z today.
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes — run_pdca_15m (the core loop)
  writes the 31d bundle cache and each signal_*.json with plain
  write_text. A kill mid-write (deadline kill / VM restart, unattended)
  truncates the bundle: next run's cached load fails -> full 31d OKX
  refetch both symbols (burst + lag, possible FAILURE rows), and a
  truncated signal file breaks its readers. Equity state (cycle 170)
  and candle cache (164) already write atomically; the loop's own
  bundle/signal writes do not.

## PLAN (one step, frozen gate)
- run_pdca_15m.py only: `_atomic_write(path, text)` (pid-unique tmp +
  os.replace, safe under parallel per-symbol processes) used for the
  bundle cache write and the signal file write. Content unchanged.
- Gate: (1) --selftest PASS incl. new atomic cases (content exact,
  no tmp left, replace overwrites); (2) py_compile clean; (3) suite
  15/15, alerts residue only; (4) signals.jsonl only grows by loop,
  bundle files untouched by this cycle's edits.
- Reject if any gate fails; revert code.
