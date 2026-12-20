# PDCA Cycle 40 Preflight (frozen before testing) — 2026-12-20 02:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline. Non-K tooling, K=39.

## CHECK evidence
- v17 primary ran first: 0 signals/open/closed, cum pod-R 0.0, new closed
  4H bar open 2026-12-19T20:00Z. LTC close 43.86 < channel hi 44.39 =>
  NO entry at 00:00Z close (cycle-39 watch resolved negative). Stage B 0/200.
- Proximity: LTC LONG still NEAR 0.521 ATR (closed), forming 0.895 ATR
  (43.48, drifting away); next nearest ETH LONG 4.301 ATR. Display only.
- 407 verdicts (396 STAND ASIDE / 2 TACTICAL GO / 9 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT counterfactual unchanged: 7 closed/7 wins, per-signal +2.168R,
  per-episode-first +0.632R, 2 provisional OPEN now aged 22.4h/22.9h —
  2 episodes, NOT evidence, pivot gate unchanged.
- Integrity current_alerts still red (ETH 24h 94.79%, lag p95 15.99m),
  missing slots pre-fix, expected clear ~2026-12-20 13:00Z.
- Timing outcomes unchanged (2 closed, median MAE 1.48R / MFE 0.30R).
- FINDING (code read): equity_tracker.simulate() has NO time exit. An OPEN
  trade stays OPEN until stop/TP2 however long that takes; provisional
  never settles, and every rebuild fetches 1m candles from signal ts to
  now (fetch window grows unbounded, 300/page). The 2 WAIT cf opens cross
  24h within ~1-2h. A time-stop exit would rewrite history on rebuild =
  mechanism change = new K hypothesis, NOT done silently here.
- Something better? YES — make stale opens visible/countable now (display
  only, no alert that can become a permanent false alarm, cf. cycle 39),
  so the eventual time-exit decision is made on counted evidence.

## PLAN (one step)
Stale-open visibility, threshold 24h (the declared entry-validity horizon):
- journal/wait_counterfactual.py: pure is_stale_open(status, age_h);
  row field stale_open (OPEN/PENDING_ENTRY and age_h>24), aggregate
  cf_stale_open, Arabic suffix. simulate() untouched.
- journal/check_status.py: equity_stale_open_gt24h count from
  equity_100.json trades (OPEN/PENDING_ENTRY, signal_ts age>24h),
  reported in JSON + Arabic md. No new alert.
No rule/threshold/K change; no history rewritten.

## Frozen acceptance
1. is_stale_open synthetic: (OPEN,24.0)=False, (OPEN,24.01)=True,
   (PENDING_ENTRY,100)=True, (CLOSED_STOP,100)=False,
   (EXPIRED_NO_FILL,100)=False.
2. check_status synthetic temp root: 1 old OPEN + 1 fresh OPEN + 1 old
   CLOSED equity trade => equity_stale_open_gt24h == 1, alerts == [].
3. Live wait_counterfactual: aggregates unchanged (+2.168/+0.632, 7
   closed), cf_stale_open == 0 now (ages <24h) or exact count if crossed.
4. Live check_status: alerts [], equity_stale_open_gt24h == 0 (0 open),
   Stage B 0/200; signals/equity/v17 state md5 identical before/after
   (signals.jsonl may grow only from the separate 15m runner).
