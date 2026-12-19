# Cycle 38 preflight (frozen BEFORE testing) — 2026-12-19 22:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K tooling POC. K=39 unchanged. Paper only, Stage B v17 0/200.

## CHECK facts
- v17 processed new 4H bar (open 16:00Z, close 20:00Z): 0 signals,
  0 open, 0 closed. Attribution (15m runner vs this CHECK run) unknown.
- LTC LONG proximity NEAR first time: 0.679 ATR closed, 0.32 forming.
  Rest >=3.881 ATR. Display only, not a signal.
- 375 verdicts (364 STAND ASIDE / 2 TACTICAL GO / 9 WAIT), equity
  $97.78 (-$2.22, 2 closed), alerts [].
- WAIT cf: closed 4/4 wins, per-episode-first +0.632R, per-signal
  +1.289R, 2 episodes only — NOT evidence, pivot gate unchanged.
- Integrity current_alerts still red inside 24h window (ETH 93.75%,
  lag p95 15.99m); all missing slots <=08:00Z, new slots clean;
  expected clear ~2026-12-20 13:00Z.

## Something better? YES
First v17 entry is plausibly near (LTC NEAR) yet the ENTRY/EXIT
branches of turtle_v17_paper.py have NEVER executed: alert string,
state mutation, journal records, cap-shadow, idempotency all unproven
live. A bug there corrupts Stage B record #1 or swallows the alert.

## PLAN (one lever)
journal/v17_alert_selftest.py: import runner, monkeypatch BASE/
STATE_F/JOURNAL_F to a temp dir, SYMS=["BTC","LTC"], synthetic
fetch_bars, funding_r stubbed (funding parity already proven cycle 35;
default-arg binding noted). Scenarios, frozen acceptance:
1. Both long-breakout same bar -> exactly 1 ENTRY (sorted first),
   1 SKIP_CAP_DIRECTION shadow, Arabic entry alert printed,
   weight 0.5, stop = entry - 2N exactly.
2. Idempotent rerun same bars -> 0 new alerts, journal unchanged.
3. Next bar low <= stop -> exit alert printed, reason STOP,
   closed_trades=1, cum_pod_r < 0, journal exit record complete
   (gross/friction/funding/net/pod/equity_pct fields present).
4. Real turtle_v17_state.json + turtle_v17_paper.jsonl md5 identical
   before/after (checked outside harness too).
No strategy/rule/threshold change. Reject = any acceptance fails;
fix harness vs runner distinguished honestly, runner bug = finding.
