# PDCA v8 — Frozen Preflight (2026-12-17, owner continuous order)

## Hypothesis (ONE change from v5, mechanism identical)
v5 (120/60 4h Donchian, cap max2/1-per-direction): 69 filled,
E=+0.399R, PF 1.56, payoff 4.77x, DSR 0.094, top-3 removal -0.196R.
v6 (1h) friction cliff, v7 (90/45) payoff amputated 3.65x. Binding
constraint = frequency/independent tails, not horizon.
v8 = v5 mechanism byte-identical; ONLY change: universe 12 -> 24
symbols. K floor = 26.

## Frozen universe (disclosed before run)
Existing 12: ADA AVAX BCH BTC DOGE DOT ETH LINK LTC NEAR SOL XRP.
Added 12: TRX APT ARB OP INJ SUI SEI TIA FIL ATOM UNI ETC.
(NEAR already in existing 12; ETC substituted from task list.)
Data: Binance Vision spot proxy 15m, same window as existing bundles
2024-11-29T06:15Z..2026-12-15T06:00Z (746d, 71,616 candles expected),
bulk monthly+daily archives. Funding absent on added symbols
(disclosed; only BTC bundle has funding rows in existing set).
Quality gate per added symbol, checked BEFORE sim run: completeness
>=99% of 71,616, zero dupes; symbol failing gate is EXCLUDED and
disclosed, not replaced. Results in PDCA_V8_DATA_QUALITY.json.

## Mechanism (v5 identical, no other change)
4h bars from 15m; Donchian 120-bar breakout close, next-open fill;
N=ATR20 Wilder 4h, stop 2N gap-through, opposite 60-bar channel exit,
adverse-first intrabar, 45d time stop, one position/symbol;
correlation cap max 2 concurrent total AND max 1 per direction;
pod -15R halve (0.125% risk) / -25R disable, R_pod=0.25% equity;
costs 1.5x friction (16.5bps round trip / stop width) + funding
where present + gap. Candidates processed by entry_time; cap/pod
skips permanent, counted. Zero lookahead.

## Gates (identical, unchanged)
Pass to forward paper only if ALL: >=200 filled; net E[R]>=+0.15R
(>=+0.20R if payoff ~6.7x); DSR>=0.65 at K=26; PF>=1.3; realized
payoff>=4x; no symbol cell < -5R; top-3 removal E>0; max single
loss <=1.0% equity. Mined window = kill/validation only; Stage B
forward >=200 untouched mandatory before live money/selling.
Paper only. Report: funnel, per-symbol, long/short, friction
1x/1.5x/2x, exits, weekly clustering/effective sample, fragility.

## Data quality result (checked before sim run)
All 12 added symbols PASS: 71,616/71,616 candles, completeness 1.0,
0 gaps, 0 missing files each (TRX APT ARB OP INJ SUI SEI TIA FIL
ATOM UNI ETC). No exclusions. Universe = 24 symbols as frozen.
