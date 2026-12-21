# PDCA Cycle 52 Preflight — frozen before scoring (2026-12-21 02:54 EET)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K, read-only POC audit. K stays 48. Paper only, edge NOT proven.

## CHECK summary (MaFin original first)
599 verdicts (584 STAND ASIDE / 2 TACTICAL GO / 13 WAIT), equity $97.78
(-$2.22, 2 closed, 0 open), alerts []; integrity post-fix 100%/100%,
lag p95 3.45m. K40 bull 0/200 fwd blocked 3. K46 blocked closed 3/200
E +0.1183R (new ETH SHORT episode +0.307R BE-after-TP1; n=3, not evidence).
K48 forward 48 unlocked 0. Funnel BULL cand>0 10/125. Supply pacing:
ETA200 bull 11.04y Phase-2 / 1.79y journal; accelerant = owner decision.
Turtle v17 background one line: 0 open/0 closed, Stage B 0/200, nearest
LTC LONG 1.077 ATR (no longer NEAR).
Something better? YES — every MaFin verdict carries degraded-derivatives
caveat: OI/long-short/taker/orderbook/liquidations empty, taker ratio
neutral 0.5, basis synthetic zero — yet build_bundle_okx.py already
fetches real spot candles and discards them for basis. Data quality is
a MaFin input defect fixable on the side without touching frozen gates.

## Frozen plan
`journal/derivatives_data_audit.py` (read-only, selftest first):
probe OKX public endpoints for BTC/ETH swaps:
1. rubik open-interest-volume (ccy, period 15m)
2. rubik long-short-account-ratio
3. rubik taker-volume
4. market books (orderbook depth)
5. public liquidation-orders (SWAP)
6. basis from existing bundle spot vs futures closes (no network)
Report per feed: HTTP/code, rows, newest ts age, field mapping to
bundle schema keys (open_interest/long_short_ratios/taker_flow/
order_book/liquidations/basis). md5 invariant signals/equity.
Frozen verdict rule: feed AVAILABLE iff code=0, rows>0, newest age
<= 2h (orderbook: snapshot rows>0). Overall WIRING_FEASIBLE iff
>=4/6 feeds available for both symbols; else PARTIAL/BLOCKED named.
No engine/bundle change this cycle: feeding new inputs changes the
candidate population = new K + epoch reset (K40/K46/K48), owner call.
