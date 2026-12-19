# PDCA Cycle 34 Preflight — integrity window split (non-K, K=37)
2026-12-19 16:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen BEFORE testing.

## CHECK evidence prompting this
327 verdicts (320 STAND ASIDE, 2 TACTICAL GO, 5 WAIT), equity $97.78
(2 closed, 0 open), Stage B v11 0/200 gate NOT passed, v17 shadow 0/0/0
parity OK, WAIT cf +0.995R/+0.338R (1 episode, not evidence).
Cycle-33 alignment verified live: slots >=13:00Z lag 1.36-3.74m
(median ~1.9m), 8/8 slots both symbols, vs 15.04-16.08m pre-fix.
Something better? YES — integrity alerts still fire on all-history
coverage (BTC 93.3% / ETH 89.39%, lag p95 16.19m) even though current
operation is clean; a permanently-red alert trains ignoring alerts.

## PLAN (one step, non-K tooling)
`journal/journal_integrity.py`: add rolling last-24h window anchored at
max candle_close (deterministic): per-symbol coverage (96 slots) + lag
median/p95/max for rows in window. New alerts LOW_COVERAGE_24H (<95%),
LAG_P95_24H (>10m); `current_alerts` = 24h alerts + duplicates /
negative-lag / consistency. Historical alerts/coverage unchanged and
still reported — nothing hidden, current health separated.
No verdict/gate/threshold/strategy change. K stays 37.

## Frozen acceptance
Selftest: old fixture still yields historical kinds + LOW_COVERAGE_24H;
new fixture (ancient gaps, clean last 24h, lag 1m) yields historical
LOW_COVERAGE but current_alerts == []. Live run: 24h numbers printed,
signals.jsonl md5 unchanged. Adopt iff all pass; else revert.
