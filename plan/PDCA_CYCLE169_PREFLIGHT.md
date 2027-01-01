# PDCA Cycle 169 Preflight — 2027-01-01 ~14:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2470 verdicts (2398 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last candle 12:45Z — 15m loop alive.
  +16 since cycle 168, all STAND ASIDE, zero new candidates.
- Suite 15/15 GREEN_WITH_ALERTS 26.79s; alerts = Dec29-31 residue only
  (coverage 75.0% clears 19:45Z, lag p95 34.14m clears 20:00Z).
- K48 unlocked episodes 1, unlocked BULL LONG 1 (<5, K49 parked).
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes — same hole class as cycle 168,
  one layer up: the 15m bundle cache (run_pdca_15m.build_bundle) merges
  only the latest 300 candles (~3.1d) incrementally into a 31d cache and
  never checks for interior gaps. A hole older than 300 candles (e.g.
  from a partial fetch during the Dec29-31 outage window) would persist
  silently for up to 31 days, feeding the engine a discontinuous series
  (regime/ATR/pivot computed across a jump). Live check today: both
  bundles 2975/2975 candles, 0 gaps, 0 dups — no current damage, but
  nothing would detect or heal it if it occurred.

## PLAN (one step, frozen gate)
- run_pdca_15m.py only: `_gap_ranges(candles)` pure helper + heal loop in
  build_bundle: after merge, for each interior gap fetch targeted OKX
  page(s) (after=<first candle after gap>, OKX after-exclusive) and
  re-merge, max 4 fetches per series per run (bounded); print
  BUNDLE_GAP_HEAL line when it acts. Engine/rules/journal untouched.
- Gate: (1) --selftest PASS incl. new gap_ranges cases (none/single/
  multi); (2) live bundles unchanged (0 gaps -> heal is no-op, counts
  stay 2975); (3) suite 15/15, alerts residue only; (4) signals.jsonl
  only grows by loop; equity/metrics unchanged.
- Reject if any gate fails; revert code.
