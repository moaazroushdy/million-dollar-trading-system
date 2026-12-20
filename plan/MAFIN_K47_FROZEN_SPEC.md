# K47 Frozen Audit Spec — MaFin original, Jayce HTF bias recompute
Frozen: 2026-12-20 18:54 EET, BEFORE running any recompute.
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Backtest-positive != edge proven. K=47 total.

## Question (one lever: is the bias input trustworthy?)
Jayce biases are constant across the entire journal (BTC bearish x3
272/272; ETH BASE bullish + 1H/4H bearish 265/265) while BULL_TREND
candidate supply is 8.1% and pro_jayce_long is bias-gated. Two rival
explanations: (A) genuine slow structural state (BOS/CHOCH flip only on
close beyond active key-level distal); (B) stale/frozen/wrong-frame
computation. This audit distinguishes A vs B. It tests no trading
mechanism and adopts no strategy change.

## Frozen method
- Sample: every 24th journal/jayce_<SYM>_*.json per symbol (sorted,
  index 0,24,48,...) + latest file per symbol. No cherry-picking.
- Recompute: from each sampled file's own journalled 15m candles only
  (t/o/h/l/c), imported enrich + resample_closed(1h/4h) +
  execute_pure_jayce_nci unchanged from ai-forecast-audit repo copy.
  Volume absent in journalled candles -> volume=1.0 constant (disclosed;
  trend state uses price structure, vrel only gates displacement flags).
- Compare recomputed vs journalled biases per label (BASE/1H/4H).
- Latest files only: flip distance = active key-level distal (plan zone
  for BASE; recomputed sell/buy zone distal for HTF where available) vs
  last close in % and 15m-ATR units; last macro swing age (days).
- Window-start sensitivity (latest files only, diagnostic): recompute
  biases after dropping first 1d/3d/7d of 15m candles. A bias that flips
  on window start alone is anchor-fragile, reported as such.

## Frozen verdict rules
- B (bug/stale) if ANY sampled recompute disagrees with journalled bias
  on any label -> fix computation first, K40/K46 epochs reviewed for
  contamination, owner informed same cycle.
- A (genuine slow structure) if all sampled recomputes match exactly.
  Then supply starvation is a design property: any bias-gate redesign
  is a NEW mechanism (K48+) with its own frozen forward spec; nothing
  changes today. Flip-distance/age numbers quantify how slow.
- Anchor-fragility flagged separately if start-shift flips any label;
  that alone adopts nothing.

## What this does NOT change
Live Jayce/optimizer/gates/alerts/equity, K40/K46 specs+epochs, Turtle
v17 background tracker. Read-only vs signals/equity/v17 (md5-checked).
