# PDCA Cycle 159 Preflight — 2026-12-31 (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K operational POC, K=48. Paper only, edge NOT proven.
- Hypothesis: OKX 403 (cycle 158) may be transient; if not, a public
  Kraken/Coinbase 15m candle feed can supply BTC/ETH bundles with
  price parity tight enough to justify an owner-approved K49 feed
  switch (NOT adopted this cycle; candidate population unchanged).
- Frozen steps: (1) one OKX candles probe BTC; (2) if blocked, fetch
  Kraken + Coinbase 15m BTC/ETH (public, low rate), measure: rows,
  last closed candle age, inter-exchange close diff %, gap count in
  last 96 bars; (3) draft K49 frozen spec text for owner decision.
- Gate: POC succeeds iff both feeds return >=96 closed 15m bars,
  0 gaps in last 96, median |close diff| <= 0.10%. No journal write,
  no feed switch, no epoch reset this cycle regardless of result.
