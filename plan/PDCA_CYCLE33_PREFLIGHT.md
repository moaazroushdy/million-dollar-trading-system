# PDCA Cycle 33 PREFLIGHT — boundary alignment for 15m runner (non-K, K=37)
2026-12-19 14:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen BEFORE any code change.

## CHECK evidence (this cycle, before PLAN)
- v17 shadow 0 closed/0 open/0 signals, parity OK, last bar 08:00Z.
- check_status: 309 verdicts (302 STAND ASIDE, 2 TACTICAL GO pre-schema,
  5 WAIT), alerts none, equity $97.78 (-$2.22, 2 closed, 0 open),
  Stage B v11 0/200, gate NOT passed. Paper only.
- Timing n=2 unchanged (median MAE 1.4838R, MFE 0.3R, stop-first 0.5).
- WAIT counterfactual moved: 3/5 closed (was 2), per-signal +0.995R,
  episode-first +0.338R, 2 open, still ONE episode = not evidence.
- Integrity: BTC 92.94% (158/170), ETH 88.82% (151/170) historical;
  lag median 15.05m / p95 16.18m.
- Cycle-32 catch-up live verdict: slots >= 2026-12-19T11:00Z (13:00 EET)
  are 7/7 BTC and 7/7 ETH, 0 backfilled rows needed. Coverage fix works
  on new slots; historical gaps stay.
- BUT every post-fix row has registration_lag_min 15.04-16.08m: the run
  is dispatched ~1m BEFORE the 15m boundary (signal stamps :44/:59),
  the bundle builder drops the forming candle at fetch time, so the
  freshest journaled verdict is always for the candle that closed
  15m ago. Signals are systematically one full candle stale; entry
  zones are priced off a 15m-old close. Timing is metric #1 (owner
  2026-12-18) — this outranks the integrity-window split queued last
  cycle. Something better? YES: fix staleness at the runner.

## PLAN (ONE development, non-K tooling, no strategy/gate change)
Mechanism: `align_wait_seconds(now, period=900, max_wait=240, settle=15)`
pure function in journal/run_pdca_15m.py. If the next 15m boundary is
within max_wait seconds, sleep until boundary+settle BEFORE building
bundles, so the just-closed candle is in the bundle and the verdict
registers ~1-2m after close instead of ~15.5m. If dispatched earlier
than max_wait before a boundary, proceed immediately (cycle-32 catch-up
still covers skipped slots). Env PDCA_NO_ALIGN=1 disables (manual runs).
Print the alignment decision every run (auditable, no silent sleep).

Frozen acceptance:
1. Pure-function fixture exact at phases: 60s before boundary -> wait
   75s; 300s before -> 0; exactly on boundary -> settle only if within
   window semantics defined in code; 10s after boundary -> 0 (proceed,
   bundle already contains the closed candle).
2. py_compile OK; signals.jsonl md5 unchanged by this cycle (no live
   run here — avoid overlapping the 15m cron on shared bundle files).
3. No verdict/gate/threshold/K change; K stays 37; v11 champion,
   Stage B 0/200 untouched.
Judge live by registration_lag_min of new slots from the first aligned
run: target median < 5m with coverage staying 100% on new slots.
Risk named: sleeping up to 240s lengthens the run; cadence is 15m and
observed run+engine ~2m, so no overlap expected; if dispatch phase
moves to just after boundary, wait=0 and behaviour is unchanged.
