# PDCA Cycle 30 — Preflight (frozen BEFORE testing)
2026-12-19 08:54 EET (daily-summary cycle, nearest 09:00 Cairo).
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK (measured this cycle, before PLAN)
- v17 shadow ran first: 0 signals / 0 open / 0 closed, parity OK.
- check_status.py: 265 verdicts (258 STAND ASIDE, 2 TACTICAL GO pre-schema,
  5 WAIT), alerts none, equity $97.78 (-$2.22, 2 closed, 0 open),
  Stage B v11 0/200 gate NOT passed, last signal 9.4m old.
- timing_outcomes.py: n=2, median MAE 1.48R / MFE 0.30R,
  stop-first-then-target 1/2, BTC 24h window still provisional.
- Something better to do? YES. The Livermore pivot gate blocked 5/5
  schema-era GO candidates (all WAIT TIMING_PIVOT_FAIL, ETH LONG
  2026-12-19 02:01–03:45Z) and nothing measures what the gate saved or
  cost. A gate with no counterfactual ledger can never be priced; its
  0.25 ATR threshold would be tuned on anecdotes. Timing is metric #1,
  and blocked-candidate outcomes are timing data we throw away.

## PLAN (ONE step, non-K measurement tooling, K stays 37)
Build `journal/wait_counterfactual.py`, read-only vs signals/equity:
- For every WAIT verdict in journal/signals.jsonl, simulate the trade the
  gate blocked using equity_tracker.simulate() imported unchanged (exact
  parity: zone-midpoint fill on first intersecting OKX 1m candle, 24h
  validity, 50% TP1 -> breakeven -> TP2, stop-first inside a candle,
  0.07%/side costs, funding not modeled — same disclosed caveats).
- Balance fixed $100 per signal, independent (no compounding across
  blocked signals; R is the unit that matters).
- Episode clustering frozen now: same symbol+direction WAITs within 4h
  of the previous WAIT = one episode. Report BOTH per-signal and
  per-episode (first signal of episode only) sums, because 5 signals in
  one ETH morning are one correlated bet, not n=5 evidence.
- Outputs journal/WAIT_COUNTERFACTUAL.json + _AR.md. Paper/unproven.
  Changes no signal, no gate, no threshold. Any threshold change later
  is a new K hypothesis with its own preflight — this tool only prices.
- Verification frozen: synthetic LONG known-answer (TP1+TP2 path and
  stop path) through the same code path; input md5s unchanged after run;
  WAIT count cross-checked against check_status verdict counts.
- Adopt if verified; add to PDCA_LOOP CHECK sequence after
  timing_outcomes.py. Reject/park if parity with equity_tracker cannot
  be shown.

## Hard rules unchanged
Paper only, no live money, no signal selling until Stage B forward
>=200 untouched trades passes frozen gates. Zero lookahead (simulation
uses only candles at/after each WAIT timestamp). K=37 unchanged.
Owner v17 decision still queued — surfaced in today's daily summary.
