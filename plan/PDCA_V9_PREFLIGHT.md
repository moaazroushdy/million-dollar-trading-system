# PDCA v9 — Frozen Preflight (2026-12-17, owner continuous order)

## Hypothesis (ONE change from v5, mechanism identical)
Long side bleeds every cycle while shorts carry: v5 long -4.34R/36 vs
short +31.88R/33; v8 long -11.83R/51 vs short +26.59R/42. Calibration
wallet direction-permission rule: regime side sized/allowed, counter
side restricted. v9 tests permission, not sizing: longs only in a
BTC-confirmed uptrend regime; shorts ungated (down-window evidence
cannot justify gating the carrying side; symmetric gate = later trial).

v9 = v5 mechanism byte-identical (12 symbols, 746d bundles, 4h bars,
120-bar Donchian breakout, next-open fill, N=ATR20 Wilder, stop 2N,
opposite 60-bar channel exit, adverse-first, 45d time stop, one
position/symbol, correlation cap max 2 total / max 1 per direction,
R_pod=0.25% equity, pod stops -15R halve / -25R disable, costs 1.5x
friction + funding where present + gap-through). ONLY change: regime
gate below. K floor = 27.

## Frozen regime gate (exact definition, before run)
- BTC 4h bars built from same BTCUSDT bundle, same aggregation as sim.
- SMA200 at signal bar i = mean of BTC 4h closes bars[i-199..i]
  inclusive (200 closes ending at signal bar; zero lookahead — signal
  bar close is known at signal time, entry is next bar open).
- Long breakout candidate allowed iff BTC close_i > SMA200_i.
  If i < 199 (insufficient history) long is DENIED.
- Short breakout candidates: ungated, always allowed.
- Gate applied at signal generation: a denied long signal is skipped,
  scanning continues at next bar (i += 1); it opens no position and
  does not flat-block later signals on that symbol. Counted as
  gated_longs per symbol and total.
- Rationale: attacks the persistent long leak directly with a
  market-wide trend permission (BTC = beta regime), no per-symbol
  parameter. Trade-off stated: in a mostly-down mined window this
  will cut long fills and may flatter results by removing down-regime
  longs — that is the hypothesis, and Stage B forward (incl. bull
  regime) remains mandatory; mined-window pass proves nothing alone.

## Gates (identical, unchanged)
Pass to forward paper only if ALL: >=200 filled; net E[R]>=+0.15R
(>=+0.20R if payoff ~6.7x); DSR>=0.65 at K=27; PF>=1.3; realized
payoff>=4x; no symbol cell < -5R; top-3 removal E>0; max single loss
<=1.0% equity. Mined 746d window = kill/validation only; Stage B
forward >=200 untouched trades mandatory before live money/selling.
Paper only. Post-hoc diagnostics labelled, never gate.
Report: funnel incl. gated longs, per-symbol, long/short, friction
1x/1.5x/2x, exits, weekly clustering/effective sample, top-winner
fragility. Sim frozen before first run, run once for gate.
