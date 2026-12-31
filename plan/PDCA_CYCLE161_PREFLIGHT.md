# PDCA Cycle 161 Preflight — frozen before DO (2026-12-31 ~22:55 EET)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only, K=48, non-K operational. MaFin-original FIRST, Turtle v17 background one line.

## CHECK at freeze
- MaFin-original: 2333 verdicts, equity $96.68, 3 closed 0 open.
  Last verdict close 2026-12-31T19:00Z; now ~20:55Z => tail gap
  19:15-20:45Z = 7 slots/symbol unjournaled (15m loop not running
  between PDCA cycles; cycle 160 revived it manually at 19:02Z).
  K40 0/200, K46 blocked closed 13/200 E=-0.0874R, K48 unlocked 1
  (cycle 160 readings, to re-verify via check suite after DO).
- Turtle v17 background: closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for MaFin? Yes: recover latest slots NOW before
  the cap-4 catch-up window slides further, then quantify permanent
  slot loss so supply starvation is priced honestly, not guessed.

## PLAN (one step, frozen gate)
1. Run journal/run_pdca_15m.py once, PDCA_NO_ALIGN=1 (recovery run,
   not live dispatch), ai-forecast-audit venv python.
   Gate: bundles build on OKX; up to last 4 slots/symbol journalled
   (backfilled labelled, end_time pinned = zero candle lookahead);
   equity only moves on a real GO. FAILURE rows = feed still blocked,
   report as-is, no feed switch (owner decision, K49 parked).
2. Ship journal/gap_ledger.py (read-only, non-K): per-symbol missing
   15m slots between first/last journalled close, grouped into gap
   episodes (start/end/slots), tail-due missing count, and an
   UPPER-BOUND lost-candidate estimate = missing slots x observed
   (WAIT+GO)/verdict rate, labelled bound not evidence.
   Selftest on synthetic rows must PASS; live run writes
   journal/GAP_LEDGER.json + GAP_LEDGER_AR.md; signals md5 invariant.
3. Run journal/check_runner.py suite; report alerts verbatim.

## Hard rules
No strategy/feed/gate change, no cap change (funding/basis in bundle
are current-time fields; widening backfill widens that contamination
— declared, not taken). No live money. Edge NOT proven.
