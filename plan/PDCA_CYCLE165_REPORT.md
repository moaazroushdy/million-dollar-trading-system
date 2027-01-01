# PDCA Cycle 165 Report — 2027-01-01 ~06:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original edge NOT proven. Non-K operational, K=48.
Frozen first: plan/PDCA_CYCLE165_PREFLIGHT.md.

## CHECK (MaFin-original first)
- 2406 verdicts (2335 STAND ASIDE / 47 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last signal age ~9m — 15m loop alive,
  zero new candidates since cycle 164.
- Cycle-164 disk candle cache VERIFIED in suite: total 371.1 -> 98.27s;
  wait_counterfactual 92.5->2.24s, k46 87.6->2.4s, k40 41.5->1.28s.
  Alerts = Dec29-31 residue only (coverage 41.67% clears
  2027-01-01T19:45Z, lag p95 46.03m clears 20:00Z).
- Slowest then: candidate_funnel 39.03s (profile: json.loads 16.1s +
  read_text 12.8s over 4769 immutable signal/jayce files, full re-parse
  every cycle for a handful of fields), k48 24.34s.
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.

## DO
- journal/candidate_funnel.py: extracted-fields disk cache
  journal/funnel_extract_cache.json (1.2MB), keyed by filename,
  validated (mtime_ns, size), stores only consensus subset funnel uses +
  biases for bias_audit; corrupt fallback, atomic replace, opt-out
  PDCA_NO_FUNNEL_CACHE=1. funnel()/bias_audit() logic untouched.
- Evidence: selftest 282/282 PASS (extract parity / changed-file re-read /
  hit-no-read via same-size+restored-mtime / corrupt fallback).
  Live cold 29.6s -> warm 0.39s; CANDIDATE_FUNNEL.json payload identical
  to pre-change (2406 rows both, only generated_utc differs).
  Suite rerun: candidate_funnel 39.03 -> 0.43s, 15/15 GREEN_WITH_ALERTS
  93.12s (k48 spiked 24.34->55.91s this run — variance, next candidate).
  signals.jsonl unchanged at 2406 rows across edits (loop appends only).

## ACT
- Adopted. Next slowest: k48_bias_shadow (24-56s, unstable) — profile
  next cycle before touching. No strategy/feed/gate/cap/epoch change;
  K49 parked (K48 unlocked episodes 1 <5).
- K=48, paper only, edge NOT proven. ai_forecast pushes ZERO.
