# PDCA Cycle 38 — 2026-12-19 22:54 EET (v17 entry/exit alert selftest, non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK
- v17 primary ran first: new 4H bar (open 16:00Z) processed, 0 signals,
  0 open, 0 closed, cum pod-R 0.0. Stage B 0/200, edge NOT proven.
- Proximity: LTC LONG NEAR first time — 0.679 ATR (closed), 0.32 ATR
  forming; next nearest NEAR SHORT 3.881 ATR. Display only.
- 375 verdicts (364 STAND ASIDE / 2 TACTICAL GO / 9 WAIT), equity
  $97.78 (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT counterfactual: 4 closed, 4 wins, per-episode-first +0.632R,
  per-signal +1.289R — 2 episodes, provisional opens remain; NOT
  evidence, pivot gate unchanged.
- Integrity current_alerts still red in 24h window (ETH 93.75%,
  lag p95 15.99m); missing slots all <=08:00Z, new slots clean;
  expected clear ~2026-12-20 13:00Z. Timing outcomes unchanged
  (2 closed, median MAE 1.48R / MFE 0.30R).
- Something better? YES — first entry plausibly near, yet ENTRY/EXIT
  branches never executed live.

## PLAN (frozen in PDCA_CYCLE38_PREFLIGHT.md, before testing)
Non-K: journal/v17_alert_selftest.py — synthetic bars, temp state/
journal, funding stubbed (parity proven cycle 35). Acceptance frozen:
1 entry + 1 cap-direction shadow, Arabic alerts, stop=entry-2N,
idempotent rerun, STOP exit with complete record, real files md5
identical.

## DO / verification
16/16 PASS. Entry 102.5, N=2.05, stop 98.40, weight 0.5; exit STOP,
gross -1.000R, cum pod-R -0.5206 (0.5 weight, friction incl.);
journal unchanged on rerun; real turtle_v17_state.json /
turtle_v17_paper.jsonl md5 identical before/after.

## ACT
Adopted as regression harness; re-run after any runner edit, before
first fill especially. No rule/threshold/K change. K=39, paper only,
Stage B 0/200 decides. Lesson -> GEMINI v3.7.
Next: LTC 4H close watch (00:00Z bar); integrity current_alerts
clear ~12-20 13:00Z; WAIT cf provisional opens settle.
