# PDCA Cycle 48 preflight — 2026-12-20 18:54 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK evidence (MaFin original first)
- MaFin-original: 535 verdicts (521 STAND ASIDE / 2 TACTICAL GO / 12 WAIT),
  equity $97.78 (-$2.22, 2 closed, 0 open), alerts []; integrity post-fix
  coverage 100%/100%, lag p95 3.27m, current_alerts [].
- K40 bull cell 0/200 (forward blocked 2). K46 pivot shadow blocked
  closed 2/200, E +0.024R, passed 0 — n=2, no conclusion.
- Candidate funnel: BULL candidates>0 10/125 (8.1%).
- Turtle v17 (background, one line): 0 open / 0 closed, Stage B 0/200.
- Something better? YES — queued K47: Jayce biases never changed in the
  whole journal (BTC BASE/1H/4H bearish 272/272 files; ETH BASE bullish
  265/265, 1H/4H bearish 265/265). Code read (CHECK, before scoring):
  trend = structural BOS/CHOCH state machine over the rolling 31d frame
  (2975x15m; 1H/4H resampled closed from base, bundle carries no HTF
  rows); flip needs a close beyond the active key-level distal with
  penetration. BTC last macro swing 2026-12-05. Persistence may be
  genuine slow structure OR stale/frozen computation — unproven either
  way until recomputed independently from journalled candles.

## PLAN (one step, K47 audit; spec in MAFIN_K47_FROZEN_SPEC.md)
journal/k47_jayce_bias_audit.py: deterministic sample (every 24th jayce
file per symbol + latest), recompute BASE/1H/4H biases from that file's
own journalled 15m candles via imported enrich/resample_closed/
execute_pure_jayce_nci unchanged; compare vs journalled biases; measure
flip distance (active key-level distal vs last close, % and ATR) and
last-macro-swing age on latest files; window-start sensitivity
(+1d/+3d/+7d start shift, latest files only) as robustness diagnostic.
Selftest first; md5 invariance on signals/equity/v17 state. Read-only:
no gate/strategy/alert/epoch change; K40/K46 keep accruing untouched.
K=47 logged before scoring (conservative DSR accounting).
