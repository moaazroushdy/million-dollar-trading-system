# PDCA Cycle 40 — 2026-12-20 02:54 EET (stale-open visibility, non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
- v17 primary ran first: 0 signals, 0 open, 0 closed, cum pod-R 0.0,
  new closed 4H bar open 2026-12-19T20:00Z. LTC close 43.86 < channel
  hi 44.39 => NO entry at 00:00Z close (cycle-39 watch resolved
  negative). Stage B 0/200, edge NOT proven.
- Proximity: LTC LONG still NEAR 0.521 ATR closed, forming 0.895 ATR
  (43.48, drifting away); next nearest ETH LONG 4.301 ATR. Display only.
- 407 verdicts (396 STAND ASIDE / 2 TACTICAL GO / 9 WAIT), equity
  $97.78 (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT counterfactual unchanged: 7 closed/7 wins, per-signal +2.168R,
  per-episode-first +0.632R, 2 provisional OPEN aged 22.4h/22.2h —
  still 2 episodes, NOT evidence, pivot gate unchanged.
- Integrity current_alerts still red (ETH 24h 94.79%, lag p95 15.99m),
  missing slots pre-fix, expected clear ~2026-12-20 13:00Z.
- Timing outcomes unchanged (2 closed, median MAE 1.48R / MFE 0.30R).
- FINDING: equity_tracker.simulate() has no time exit — OPEN stays OPEN
  until stop/TP2, provisional never settles, rebuild fetch window
  (1m signal->now) grows unbounded. The 2 cf opens cross 24h ~02:30Z.
- Something better? YES — count stale opens before deciding a
  time-stop (which would be a K mechanism change rewriting history).

## PLAN (frozen in PDCA_CYCLE40_PREFLIGHT.md, before testing)
Non-K display only, 24h horizon: wait_counterfactual row stale_open +
aggregate cf_stale_open; check_status equity_stale_open_gt24h. No new
alert, simulate() untouched, no rule/threshold/K change.

## DO / verification
Synthetic: is_stale_open 5/5 exact (24.0 False, 24.01 True, closed/
expired False); check_status temp root (old OPEN + fresh OPEN + old
CLOSED) => equity_stale_open_gt24h=1, alerts []. Live: cf aggregates
unchanged (+2.168/+0.632, 7 closed), cf_stale_open=0 (ages <24h),
check_status alerts [], equity_stale_open_gt24h=0, Stage B 0/200.
Equity/v17 state/journal md5 identical before/after.

## ACT
Adopted; wired into PDCA_LOOP, lesson -> GEMINI v3.9. K=39, paper only,
Stage B 0/200 decides. Next: cf_stale_open first reading after 24h
crossing; LTC NEAR watch; integrity clear ~13:00Z; time-exit K
decision only on counted stale evidence.
