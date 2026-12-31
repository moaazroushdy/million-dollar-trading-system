# PDCA Cycle 160 Preflight — 2026-12-31 ~20:55 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K operational, K=48. Paper only, edge NOT proven.

## CHECK
- MaFin-original: 2325 verdicts (2255 STAND ASIDE / 47 WAIT / 3 TACTICAL
  GO / 20 FAILURE), equity $96.68, 3 closed 0 open, last real verdict
  2026-12-29T22:15Z, TAIL_GAP 164/symbol. K40 0/200, K46 blocked closed
  13/200 E=-0.0874R, K48 forward 1746 unlocked 1 (unchanged, journal dead).
- Turtle v17 background: closed 2/200, open 0, cum -1.5425 pod-R.
- Something better for original MaFin? Yes: make the K49 decision
  executable in one step if owner approves — build + live-test the
  Coinbase adapter to bundle schema, WITHOUT wiring it into the runner
  (no population change, no epoch reset, no silent feed switch).

## PLAN (one step)
journal/feed_coinbase.py: paginated Coinbase Exchange public candles
(granularity 900, <=300/req) -> exact _candle_row dict shape of
run_pdca_15m.py; funding=[] declared degraded (spot feed).
Frozen gate (live, BTC+ETH, 31d): >=2900 closed bars each, 0 gaps,
schema keys == OKX row keys, last closed bar age <30min, OHLC sane
(low<=open/close<=high). Fail = report, adapter not adopted.
Also one single OKX probe (no burst) to recheck throttling.
