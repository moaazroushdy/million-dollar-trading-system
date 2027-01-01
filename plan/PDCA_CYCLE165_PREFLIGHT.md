# PDCA Cycle 165 Preflight — 2027-01-01 ~06:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2406 verdicts (2335 STAND ASIDE / 47 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last signal age 8.7-9.2m — 15m loop alive,
  zero new candidates since cycle 164.
- Suite 15/15 GREEN_WITH_ALERTS total 98.27s (cycle 164: 371.1s) — disk
  candle cache VERIFIED: wait_counterfactual 92.5->2.24s, k46 87.6->2.4s,
  k40 41.5->1.28s. Alerts = Dec29-31 residue only (coverage 41.67% clears
  2027-01-01T19:45Z, lag p95 46.03m clears 20:00Z).
- Slowest now: candidate_funnel 39.03s, k48_bias_shadow 24.34s.
  Profile (cProfile, 30.1s): json.loads 16.1s + read_text 12.8s over
  4769 files (2406 signal_*.json via funnel load_signal + ~2363
  jayce_*.json via bias_audit), re-read+re-parsed in full every cycle
  although signal files are immutable once written and funnel uses only
  consensus.{optimizer_telemetry.{candidates_evaluated,vetoes,
  binding_constraints,candidate_audit[source,side]},gemini_mode,
  jayce_bias,gemini_ker}; bias_audit uses only biases.
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? K49 condition unmet (K48 unlocked
  episodes 1 <5, cycle 164); no new candidates to judge. Yes: funnel
  extracted-fields cache — CHECK latency is the binding operational cost
  (~12 cycles/day x ~39s), and stale/slow CHECK risks masking regressions.

## PLAN (one step, frozen gate)
- journal/candidate_funnel.py main(): disk cache
  journal/funnel_extract_cache.json keyed by filename with
  (mtime_ns, size) validation, storing ONLY the extracted fields above
  (signal: consensus subset; jayce: biases). Cache hit = no file read.
  Miss/changed = full read+parse, extract, store. Corrupt/missing cache
  = plain reads (fallback). Atomic replace. Opt-out PDCA_NO_FUNNEL_CACHE=1.
  funnel()/bias_audit() logic untouched; loader returns same shape.
- Gate: (1) candidate_funnel --selftest PASS incl. new cache cases
  (hit no-read, changed-file re-read, corrupt fallback, extract parity);
  (2) live: CANDIDATE_FUNNEL.json payload identical to pre-change run
  except generated_utc (and any rows appended by 15m loop meanwhile,
  accounted); (3) warm run materially faster than 39.03s suite step;
  (4) signals.jsonl only grows by loop appends, never rewritten.
- Reject if any gate fails; revert cache.
