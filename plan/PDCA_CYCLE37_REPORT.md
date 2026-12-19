# Cycle 37 report — 2026-12-19 20:54 EET (v17 wired into 15m runner, non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
- v17 primary: 0 signals / 0 open / 0 closed, last 4H bar open 12:00Z,
  fetch_errors {}. Stage B v17 0/200, gate distance 200.
- 359 verdicts (348 STAND ASIDE / 2 TACTICAL GO / 9 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT counterfactual: ep0 closed +0.995R/signal (+0.338 episode-first);
  ep1 (4 ETH SHORT, pivot -1.90..-2.57) now OPEN, unrealized
  +0.63..+0.77R each — provisional, one episode, not evidence.
- Integrity current_alerts red 24h as expected (ETH 92.71%, lag p95
  16.04m); clears ~2026-12-20 13:00Z if runner stays clean.
- Proximity: LTC LONG 1.373 ATR nearest, rest >=3.719 ATR. No NEAR.
- Something better? YES — see below.

## Finding (grep-verified)
PDCA_LOOP cycle 35: "v17 runs FIRST in every 15m DO run."
journal/run_pdca_15m.py had NO turtle_v17 reference. v17 ran only in
hourly PDCA cycles: entry/exit alert latency up to ~1h after a 4H
close, worse if the PDCA cron stalls. Documented != wired.

## DO (one lever, frozen in PDCA_CYCLE37_PREFLIGHT.md)
run_pdca_15m.py now, before asyncio.run(main()):
1. boundary alignment wait (same align_wait_seconds; PDCA_NO_ALIGN=1
   skips) so v17 sees the just-closed 4H bar at 00/04/08/12/16/20Z;
2. turtle_v17_paper.py subprocess (timeout 300), stdout printed
   verbatim — STATUS + ALERT lines surface in the 15m cron report;
3. V17_FAILURE printed on error, never blocks the 15m engine.
Strategy/rules/state untouched; v17 runner idempotent.

## Verification (frozen acceptance, all met)
- py_compile OK.
- Live run (venv python, PDCA_NO_ALIGN=1): v17 STATUS line first,
  exit 0, signals.jsonl 359 rows before = after (no duplicates),
  v17 state 0/0/0 (only last_run_utc moved).
- Note: system python3 lacks httpx (engine import fails) — the 15m
  cron must use ai-forecast-audit/venv/bin/python; v17 block itself
  ran fine under both interpreters and failure-isolated the engine.

## ACT
Adopted. Alert latency for Stage B entries/exits now <=15m (was ~1h).
K=39 unchanged. Paper only, edge NOT proven, Stage B 0/200 decides.
Next: watch first 4H close (20:00Z) processed by 15m runner;
integrity current_alerts clear ~12-20 13:00Z.
