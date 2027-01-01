# PDCA Cycle 166 Preflight — 2027-01-01 ~08:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K stays 48. No strategy/feed/gate/epoch change.

## CHECK (MaFin-original first)
- 2422 verdicts (2350 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 21 FAILURE),
  equity $96.68, 3 closed 0 open, last close 2027-01-01T06:45Z age ~10m —
  15m loop alive. +16 verdicts since cycle 165, incl. ONE new WAIT:
  ETHUSDT SHORT SIDEWAYS_RANGE 06:00Z, TIMING_PIVOT_FAIL clearance
  -2.2897 ATR (need >=0.25) — gate-blocked, not a GO, no trade taken.
- K40 BULL cell 0/200, K46 blocked-closed 13/200 E=-0.0874R (per cycle
  165 / daily review), K48 unlocked episodes 1, unlocked BULL LONG 1
  (<5, K49 supply condition unmet, parked).
- Cycle-165 next candidate confirmed: k48_bias_shadow standalone 31.37s
  just now (forward=1852, kinds neither 1810/both 35/locked_out 1/
  unlocked 2/missing 4). It full-reads+parses jayce_*.json (~480KB) and
  gemini_*.json (~147KB) for every forward row, using only jayce
  `biases` and gemini `state.{perm,perm_mode,ker,state}`.
- Turtle v17 background (one line): closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? No new GO to judge; WAIT is
  pivot-blocked by frozen gate and priced by wait_counterfactual in
  suite. K49 condition unmet. Yes: k48 extracted-fields cache, reusing
  cycle-165 _ExtractCache (same file journal/funnel_extract_cache.json,
  filename-keyed, mtime_ns+size validated) — CHECK latency is binding.

## PLAN (one step, frozen gate)
- candidate_funnel._ExtractCache: add gemini_state(p) extracting only
  state.{perm,perm_mode,ker,state}. k48 main(): loader via cache —
  jayce -> {"biases": cache.biases(p)}, gemini -> {"state":
  cache.gemini_state(p)}; cache.save() after run. run()/classify()/
  eligible_side() logic untouched; missing file still raises ->
  missing_inputs; empty biases/state still ValueError. Opt-out stays
  PDCA_NO_FUNNEL_CACHE=1 (shared cache switch).
- Gate: (1) k48 --selftest PASS (existing 17 + new cache-loader cases:
  extract parity, hit-no-read, missing-file raises); candidate_funnel
  --selftest still PASS; (2) live K48_BIAS_SHADOW.json payload identical
  to pre-change run except generated_utc (rows appended by 15m loop
  meanwhile accounted); (3) warm k48 materially faster than 31.37s;
  (4) full check suite 15/15, alerts = Dec29-31 residue only;
  (5) signals.jsonl only grows by loop appends, never rewritten.
- Reject if any gate fails; revert.
