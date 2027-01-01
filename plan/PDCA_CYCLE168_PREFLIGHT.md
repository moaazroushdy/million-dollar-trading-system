# PDCA Cycle 168 Preflight — 2027-01-01 ~12:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2454 verdicts (2382 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last signal age 7.9m — 15m loop alive.
  +16 since cycle 167, all STAND ASIDE, zero new candidates.
- K40 BULL closed 0/200, forward blocked 36. K48 unlocked episodes 1,
  unlocked BULL LONG 1 (<5, K49 parked).
- Suite 15/15 GREEN_WITH_ALERTS 43.38s; alerts = Dec29-31 residue only
  (coverage 66.67% clears 19:45Z, lag p95 34.2m clears 20:00Z).
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes — cycle-167 declared lesson,
  now with live damage: BTC disk candle cache has a permanent interior
  hole 2027-01-01 02:02+02:03Z (20168 rows vs 20170 expected, 1 gap).
  Live OKX probe proves both candles exist. Root cause: _fetch_1m_raw
  pages with after=end_ms (OKX after is exclusive) so an exactly-aligned
  end candle is dropped; disk cache then records hi past the hole and
  gap logic only fetches outside [lo,hi], so the hole never heals.
  Any MaFin GO/WAIT simulation spanning 02:02-02:03Z would silently
  miss 2 minutes of stop/target touches. ETH cache currently gap-free.

## PLAN (one step, frozen gate)
- equity_tracker.py only: (1) _fetch_1m_raw starts after=end_ms+1
  (inclusive end; empty range returns []); (2) fetch_1m disk branch
  detects interior missing-minute runs + aligned-hi endpoint hole in
  cached rows and fetches exactly those ranges, merging before save.
  simulate()/rules untouched. Genuinely-missing OKX minutes would be
  re-probed once per process — bounded, declared.
- Gate: (1) equity selftest PASS incl. new raw-endpoint (fake OKX
  after-exclusive), interior-hole heal, endpoint-hole heal cases;
  (2) live BTC cache hole healed (rows == expected, 0 gaps) after a
  fetch spanning it; (3) equity_100 + TIMING/WAIT_CF/K40/K46 payloads
  identical to pre-change snapshot except generated_utc (hole is after
  all closed trades, so no metric may move); (4) suite 15/15, alerts
  residue only; (5) signals.jsonl only grows by loop.
- Reject if any gate fails; revert code (healed cache rows are true
  OKX candles, kept either way).
