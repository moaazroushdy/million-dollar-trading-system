# PDCA Cycle 32 — Preflight (frozen before testing)
2026-12-19 12:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Non-K (runner reliability), K stays 37.

## CHECK (this cycle, before PLAN)
v17 shadow ran first: 0 signals/open/closed, bar 04:00Z, parity OK.
check_status: 293 verdicts (286 STAND ASIDE, 2 TACTICAL GO pre-schema,
5 WAIT), last signal 9.1m old, alerts none, equity $97.78 (-$2.22,
2 closed, 0 open), Stage B v11 0/200 gate NOT passed.
timing_outcomes n=2 unchanged (median MAE 1.48R / MFE 0.30R,
stop-first-then-target 1/2, BTC 24h window still provisional).
wait_counterfactual unchanged: 2/5 cf CLOSED_BE_AFTER_TP1 (+0.672R
per-signal, +0.338R episode-first), 3 OPEN provisional, 1 episode.
journal_integrity alerts persist: BTC coverage 92.59% (150/162),
ETH 88.27% (143/162), lag median 4.08m / p95 16.19m / max 23.43m,
0 duplicates/violations.
Something better to do? YES — cycle 31's own next step: root-cause the
missing slots / ETH-leg asymmetry / 12-18 lag regime in the 15m runner.
A missing slot can hide a GO candidate; no strategy work outranks
knowing whether the data collection itself is trustworthy. No new K:
falsified families stay closed, v17 decision still owner's.

## PLAN (one step, frozen)
Root-cause audit, evidence only, no rule/threshold/K change:
1. For every missing (symbol, slot): does a signal_*.json / jayce_*.json /
   gemini_*.json artifact exist near that slot? Artifact present but no
   journal row = journal-append/registration failure. No artifact at all
   = run never reached that symbol (cron miss, timeout, or crash before).
2. Classify missing slots: both-symbols (whole run absent) vs BTC-only
   vs ETH-only; check adjacency to present slots (isolated vs streaks).
3. Lag anatomy: ts-candle_close by day/symbol; BTC->ETH ts gap within a
   slot (runner leg duration); is 12-18's ~15m median a dispatch shift
   (both symbols shifted, leg gap normal) or slow legs?
4. Read run_pdca_15m.py + run_live_sample.py for failure modes matching
   the evidence (sequential legs, no retry, exception handling, timeout
   exposure, journal append timing). Quote file:line.
5. Deliver ONE fix only if evidence identifies a code-level cause that
   is safe and non-K (e.g. per-symbol try/except so one leg cannot kill
   the other, retry, or journal-first registration). If cause is cron
   dispatch outside the code, say so with numbers and propose the
   mitigation (e.g. catch-up/backfill-as-labelled-gap check) without
   silently backfilling verdicts — missed bars are never rewritten as
   live verdicts (lookahead honesty).
Frozen verdict rule: cause claimed only where artifact/file evidence
distinguishes it; otherwise labelled Unknown with the discriminating
test named. Synthetic/fixture test required if code changes; input
journal md5 unchanged except by the normal 15m runner itself.
