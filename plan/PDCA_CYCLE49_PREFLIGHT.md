# PDCA Cycle 49 preflight — 2026-12-20 20:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK evidence (MaFin original first)
- MaFin-original: 551 verdicts (537 STAND ASIDE / 2 TACTICAL GO / 12 WAIT),
  equity $97.78 (-$2.22, 2 closed, 0 open), alerts []; integrity post-fix
  coverage 100%/100%, lag p95 3.08m, current_alerts [].
- K40 bull cell 0/200 (forward blocked 2). K46 pivot shadow blocked
  closed 2/200, E +0.024R, passed 0 — n=2, no conclusion.
- Candidate funnel: BULL candidates>0 10/125 (8.1%).
- Turtle v17 (background, one line): 0 open / 0 closed, Stage B 0/200.
- Something better? YES — queued K48 (cycle 48 ACT): K47 proved Jayce
  bias is genuine weeks-slow structure (0/25 mismatches; BTC flip
  +13.3%/+18.7%/+34.2%, ETH HTF +20.3%/+12.6%). Consensus bias =
  majority of BASE/1H/4H (portfolio_optimizer.py:176), so ETH BASE
  bullish is outvoted by HTF bearish and pro_jayce_long stays gated.
  Question: would BASE-only bias actually unlock candidate eligibility
  forward, in which regime/symbol/side — measured before any live
  generation change (which would reset K40/K46 candidate populations)?

## PLAN (one step, K48 shadow; spec in MAFIN_K48_FROZEN_SPEC.md)
journal/k48_bias_shadow.py: forward-only eligibility-delta ledger from
epoch candle_close >= 2026-12-20T19:00:00Z. Per verdict, exact primary
branch conditions (portfolio_optimizer.py:254-280) evaluated twice:
consensus bias vs BASE-only bias, all other journalled inputs identical
(gemini perm/mode/dir/KER from journalled gemini file, biases from
journalled jayce file). Unlocked = eligible under BASE-only, not under
consensus; locked-out = reverse. Episode-first unit (4h chain per
symbol+side+kind). Eligibility only — magnets/geometry/extended/optimizer
selection NOT evaluated, no entry/stop/R fabricated. Read-only vs
signals/equity/v17 (md5-checked); live generation, gates, alerts, K40/K46
epochs untouched. K=48 logged before scoring.
