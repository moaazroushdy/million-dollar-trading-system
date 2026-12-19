# PDCA Cycle 39 Preflight (frozen before testing) — 2026-12-20 00:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline. Non-K tooling, K=39.

## CHECK evidence
- v17 primary ran first: 0 signals/open/closed, cum pod-R 0.0, last closed
  4H bar open 2026-12-19T16:00Z (next closes 00:00Z). Stage B 0/200.
- 391 verdicts (380 STAND ASIDE / 2 TACTICAL GO / 9 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open).
- check_status NEW alert: "v11_archived stale: last run 402.5 min ago
  (>300)" — v11 is ARCHIVED by owner decision cycle 35 and will never run
  again, so this alert fires forever and will mask real alerts.
- WAIT counterfactual: 7 closed / 7 wins, per-signal +2.168R,
  per-episode-first +0.632R, 2 provisional opens, still only 2 episodes
  => NOT evidence, pivot gate unchanged.
- Integrity current_alerts still red in 24h window (ETH 93.75%, lag p95
  15.99m), missing slots all pre-fix; expected clear ~2026-12-20 13:00Z.
- Proximity: LTC LONG 0.679 ATR closed, 0.243 ATR forming (44.14 vs
  channel hi 44.39) — first v17 entry plausibly at 00:00Z 4H close.
- Something better? YES — kill the permanent false alert before the
  first real entry, when alert signal-to-noise matters most.

## PLAN (one step)
journal/check_status.py: staleness (>300m) alert applies ONLY to
v17_primary. v11_archived: missing/unparsable state still alerts (data
loss), age still reported, staleness never alerts. No threshold, rule,
or K change; v11 files untouched.

## Frozen acceptance
1. Synthetic temp root (fresh signals, fresh v17, v11 last_run 10000m
   ago): alerts == [].
2. Same root with v17 last_run 10000m ago: exactly one alert, naming
   v17_primary stale.
3. Same root with v11 state file absent: alert names v11_archived
   missing (data-loss guard preserved).
4. Live run: alerts == [] (v17 fresh), all other fields unchanged in
   meaning; real journals/state md5 identical before/after test runs.
