# PDCA Cycle 164 Preflight — 2027-01-01 ~05:01 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2390 verdicts (2319 STAND ASIDE / 47 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last close 2027-01-01T02:45Z age 9.0m —
  15m loop alive, zero new candidates since cycle 163.
- K40 0/200; K46 blocked closed 13/200 E=-0.0874R (cycle 162);
  K48 forward 1820, unlocked BULL LONG episodes 1, review_due=False,
  K49 condition (>=5) not met. Supply: bull passed-gate 0 all history.
- Suite 15/15 GREEN_WITH_ALERTS 371.1s; alerts = Dec29-31 residue only
  (coverage 33.33% clears 2027-01-01T19:45Z, lag p95 49.74m clears 20:00Z).
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better? Yes: suite latency. wait_counterfactual 92.5s +
  k46 87.6s + k48 66.7s + funnel 47.6s + k40 41.5s. Cycle-58 cache is
  in-process only, so wait_cf/k40/k46 each re-page the same immutable
  closed 1m history from OKX in separate processes every cycle.

## PLAN (one step, frozen gate)
- journal/equity_tracker.py fetch_1m: add disk cache
  journal/candle_cache_1m.json for CLOSED 1m candles only
  (row open <= floor(now/60s)*60s - 60s; forming candle never cached).
  Disk hit covering request = slice, no network. Partial cover =
  fetch only head/tail gaps, merge dedup by ts (fresh tail wins).
  Corrupt/missing cache = plain fetch. Opt-out PDCA_NO_DISK_CACHE=1.
  Returned rows must be identical to uncached fetch for closed range.
- Gate: (1) equity_tracker --selftest PASS incl. new disk cases
  (hit no-network, tail-only fetch, forming row not persisted,
  corrupt cache falls back); (2) live: second-process fetch of a
  closed historical range returns rows identical to first and is
  materially faster; (3) signals.jsonl md5 invariant across edits;
  (4) no equity value change ($96.68).
- Reject if any gate fails; revert disk cache.
