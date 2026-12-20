# K48 Frozen Shadow Spec — MaFin original, BASE-only Jayce bias eligibility
Frozen: 2026-12-20 20:54 EET, BEFORE scoring any forward row.
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Backtest-positive != edge proven. K=48 total.

## Question (one lever: bias aggregation)
Live consensus jayce_bias = majority(BASE,1H,4H) else BASE
(portfolio_optimizer.py:176; strategy_engine.py:291 same). K47 proved
the inputs are genuine slow structure. Would aggregating by BASE only
unlock primary-engine candidate eligibility forward — how often, which
symbol/side/regime — before paying the epoch-reset cost of changing
live candidate generation (K40/K46 populations are defined on it)?

## Frozen method
- Epoch: candle_close >= 2026-12-20T19:00:00Z. Pre-epoch rows counted
  as excluded only, never scored (no mined-window eligibility counts).
- Per forward verdict: biases from its journalled jayce file, gemini
  state (perm/perm_mode/state/ker) from its journalled gemini file,
  regime/symbol from signals.jsonl. Missing files counted, not guessed.
- Eligibility = exact primary branch gate (portfolio_optimizer.py:
  254-280): gem_perm GO + mode in {TREND,BREAKOUT} + ker>=0.32 +
  dir UP/DOWN + bias condition (LONG: bias in {bullish,neutral} or
  ker>=0.45; SHORT: bias in {bearish,neutral} or ker>=0.45).
  Evaluated with bias=consensus and bias=BASE, everything else equal.
- Unlocked: BASE-eligible and not consensus-eligible. Locked-out:
  reverse. Both-eligible / neither counted as controls.
- Unit of evidence: episode-first (same symbol+side+kind chained
  within 4h = one episode), per-signal counts beside it.
- Scope limit, stated: eligibility only. Magnets, extended flag,
  geometry, PAC/counter-jayce/squeeze branches, optimizer selection
  and timing gate are NOT evaluated; no candidate, entry, stop or R
  is claimed. An unlocked eligibility is supply potential, not a trade.

## Frozen decision rules
- Review at whichever first: 14 days post-epoch (2027-01-03T19:00Z)
  or 20 unlocked episodes.
- Propose K49 (full candidate replay / live shadow generation, own
  frozen spec, epoch-reset cost stated) ONLY if unlocked BULL_TREND
  LONG episodes >= 5 at review. Supply in other regimes alone does
  not serve the K40 profitable cell and does not justify the reset.
- Kill BASE-only direction if 0 unlocked episodes at 14d review
  (aggregation never binds forward; starvation is elsewhere).
- Anything between = keep monitoring, no threshold tuning, no
  adoption. This ledger adopts nothing by itself at any count.

## What this does NOT change
Live Jayce/optimizer/gates/alerts/equity, K40/K46 specs+epochs,
Turtle v17 background tracker. Read-only vs signals/equity/v17
(md5-checked). Run at every PDCA cycle CHECK after candidate_funnel.
