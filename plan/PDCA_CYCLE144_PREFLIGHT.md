# PDCA Cycle 144 Preflight (frozen before DO) — 2026-12-28 20:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. MaFin-original primary; Turtle v17 background one line.
Non-K diagnostic, K stays 48. No gate/threshold/epoch change.

## CHECK snapshot
- MaFin-original: 2099 verdicts (2037 STAND ASIDE / 45 WAIT /
  3 TACTICAL GO / 14 FAILURE), equity $96.68, 3 closed 0 open.
  Integrity rows-behind 16 (stale surface, rerun in DO).
- Turtle v17 background: closed 2/200, open 0, cum -1.5425 pod-R;
  fetch errors OKX 403/closed on 11 symbols this run (background).
- Something better for MaFin? YES: key_reason blocking tokens are
  journalled per row but never aggregated — WHY 97% STAND ASIDE
  (no eligible candidates vs below-LCB vs critic veto) is
  unmeasured, so supply diagnosis (the binding constraint, cycle
  140 ETA ~702d) cannot name its dominant blocker.

## PLAN (one step)
journal_integrity.py ships reason_summary in JOURNAL_INTEGRITY.json
+ AR line: for fixed blocker tokens [NO_ELIGIBLE_CANDIDATES_OR_BUDGET,
BELOW_MIN_NET_LCB, CRITIC_VETO, GEMINI_HAZARD_VETO,
TIMING_PIVOT_FAIL, DEGRADED_ENGINE_TIMEOUT] substring-counted in
key_reason: rows + share of STAND ASIDE + share of all rows +
rows_24h; STAND ASIDE rows with >=1 token / with none; WAIT token
counts; per-regime STAND ASIDE count + top token. Diagnostic only,
no alert. Selftest: mixed/none fixtures. Verify: pre-existing audit
fields identical vs pre-change code on frozen prefix; signals
prefix md5 invariant; suite 14/14.
Adopt only if selftest+suite pass; else revert.
