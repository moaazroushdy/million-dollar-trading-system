# K49 DRAFT (not frozen, owner approval required) — feed switch OKX->Coinbase
- Trigger: OKX intermittent throttling since 2026-12-29 (cycles 158-159);
  journal dead ~2d, K40/K46/K48 frozen.
- Change: 15m spot+perp-proxy candles from Coinbase Exchange public API
  (BTC-USD/ETH-USD, granularity 900, paginated start/end for 31d);
  Kraken as cross-check only (720-bar cap). Funding: none available on
  spot feed -> funding=[] declared degraded, same caveat style as OI.
- Cost declared: candidate population changes -> K40/K46/K48 epochs
  RESET at switch candle_close; prior counts archived, not merged.
- Gate unchanged: >=200 closed in-cell episodes, E>=+0.15R, PF>=1.3,
  DSR>=0.65 true K=49, 1.5x costs+funding+gap. Paper only.
- Parity evidence cycle 159: median close diff vs Kraken ~0.01%, 0 gaps/96.
