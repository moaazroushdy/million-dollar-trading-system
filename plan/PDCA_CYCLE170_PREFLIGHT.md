# PDCA Cycle 170 Preflight — 2027-01-01 ~16:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2486 verdicts (2414 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last signal age 7.7m — 15m loop alive.
  +16 since cycle 169, all STAND ASIDE, zero new candidates.
- Alerts: integrity rows-behind 16 (standalone check_status), Dec29-31
  residue coverage/lag clearing 19:45Z/20:00Z today.
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes — equity_tracker writes its
  state (equity_100.json) and report with plain write_text, and main()
  loads previous state with unguarded json.loads. A kill/crash mid-write
  (these cycles run unattended) truncates the state file; every later
  run then crashes on load before recomputing, so equity/alerts freeze
  until manual repair — even though state is fully recomputable from
  signals.jsonl. Candle cache (cycle 164) already writes atomically;
  the equity state itself does not.

## PLAN (one step, frozen gate)
- equity_tracker.py only: `_atomic_write(path, text)` (tmp + replace,
  same pattern as _disk_save) used for STATE and REPORT;
  `_load_prev_state(path=STATE)` guarded load (missing/corrupt/non-dict
  -> {} with declared print; rebuild from journal proceeds, closed-trade
  alerts may re-fire once after a corruption — honest, bounded).
- Gate: (1) --selftest PASS incl. new atomic_write + prev-state cases
  (valid/corrupt/missing); (2) live equity run unchanged numbers
  ($96.68, 3 closed, 0 open, no ALERT re-fire); (3) suite 15/15,
  alerts residue only; (4) signals.jsonl only grows by loop.
- Reject if any gate fails; revert code.
