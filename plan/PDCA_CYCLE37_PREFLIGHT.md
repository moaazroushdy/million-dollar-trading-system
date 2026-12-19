# Cycle 37 preflight (frozen before DO) — 2026-12-19 20:56 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K tooling/wiring. K stays 39. Paper only, edge NOT proven.

## CHECK evidence
- v17 primary: 0 signals/open/closed, last 4H bar open 12:00Z, fetch_errors {}.
- check_status: 359 verdicts (348/2/9), equity $97.78 (-$2.22), alerts [],
  Stage B v17 0/200. WAIT ep1 cf now OPEN +0.63..+0.77 unrealized (provisional).
- Integrity current_alerts still red 24h (expected, clears ~12-20 13:00Z).
- Proximity: LTC LONG 1.373 ATR nearest, rest >=3.719. No NEAR.

## Something better? YES — wiring gap (found by grep, not assumption)
PDCA_LOOP (cycle 35) says v17 runs FIRST in every 15m DO run.
Reality: journal/run_pdca_15m.py contains NO turtle_v17 reference at all.
v17 only runs in hourly PDCA cycles -> entry/exit alert latency up to ~1h
after a 4H close, and a stalled PDCA cron silently delays Stage B.
The 15m runner is the reliable heartbeat; v17 belongs in it.

## Frozen change (one lever)
In run_pdca_15m.py, before asyncio.run(main()):
1. Apply the same boundary alignment wait main() uses (so v17 sees the
   just-closed 4H bar when dispatch straddles 00/04/08/12/16/20Z);
   main()'s own align then computes ~0. PDCA_NO_ALIGN=1 skips both.
2. Run turtle_v17_paper.py subprocess (timeout 300), print its stdout
   verbatim (STATUS + any ALERT lines surface to the 15m cron report).
3. Failure prints V17_FAILURE and never blocks the 15m engine.
No strategy/rule/state change. v17 runner itself untouched (idempotent).

## Frozen acceptance
- py_compile OK; live PDCA_NO_ALIGN=1 run prints v17 STATUS line BEFORE
  engine output, exit 0, no duplicate journal rows (slots already done),
  v17 state unchanged (0/0/0), signals.jsonl row count unchanged.
- Reject/revert if any of those fail.
