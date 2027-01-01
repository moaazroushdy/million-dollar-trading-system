# PDCA Cycle 167 Preflight — 2027-01-01 ~10:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2438 verdicts (2366 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last signal age 9.2m — 15m loop alive.
  +16 since cycle 166, all STAND ASIDE, zero new candidates.
- K48 unlocked episodes 1, unlocked BULL LONG 1 (<5, K49 parked).
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? No new GO/WAIT to judge; K49 supply
  condition unmet. Yes: cycle-166 next candidate timing_outcomes, slowest
  suite step (11.64s in suite; 13.71s standalone just now, user 0.21s =
  network-bound). It has its OWN raw OKX fetch_1m, re-paging 1440 1m
  candles x 3 closed trades every run, while k40/k46/wait_counterfactual
  import equity_tracker.fetch_1m (cycle-164 disk cache). Cache already
  spans 2026-12-18..now both insts, covering all 3 timing windows
  (all window_complete=true) — reuse = disk hit, zero network.

## PLAN (one step, frozen gate)
- timing_outcomes.py: delete local raw fetch_1m + urllib import; import
  fetch_1m from equity_tracker (same [start,end] inclusive semantics,
  closed rows immutable, PDCA_NO_DISK_CACHE opt-out inherited).
  measure()/main() logic untouched.
- Gate: (1) live TIMING_OUTCOMES.json payload identical to pre-change run
  except generated_utc; (2) standalone runtime materially < 13.71s;
  (3) equity_tracker --selftest PASS; (4) full check suite 15/15,
  alerts = Dec29-31 residue only; (5) signals.jsonl only grows by loop.
- Reject if any gate fails; revert.
