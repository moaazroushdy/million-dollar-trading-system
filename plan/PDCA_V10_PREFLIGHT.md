# PDCA v10 — Frozen Preflight (2026-12-17, owner continuous order)

## Hypothesis (ONE change from v5)
v8+v9 diagnosis: queue displacement — who gets the single direction
slot decides outcomes, and v5 allocation is arbitrary: candidates
sorted by entry_time only (stable sort over symbol-append order
ADA..XRP), so same-bar competition for a direction slot is won by
alphabetical symbol order, not signal quality. v9's gated longs
freed the slot for later worse longs (BTC cell -5.27R new).

v10 = v5 mechanism byte-identical (12 symbols, 746d bundles, 4h
Donchian 120 breakout close, next-open fill, N=ATR20 Wilder, stop
2N, opposite 60-bar channel exit, adverse-first, gap-through,
45d time stop, one position/symbol candidate generation,
correlation cap max 2 total / max 1 per direction, pod -15R halve
/ -25R disable, R_pod=0.25% equity, costs 1.5x friction + funding
where present). ONLY change: slot-allocation ranking below.
K floor = 28.

## Frozen ranking rule (exact, before run)
- Breakout strength at signal bar i (all inputs <= i, zero
  lookahead): long strength = (close_i - max(high[i-120:i])) / ATR_i;
  short strength = (min(low[i-120:i]) - close_i) / ATR_i.
  ATR_i = same Wilder ATR20 used for N. Strength > 0 by construction.
- Candidates grouped by entry_time (same 4h bar). Pod-disabled check
  first (as v5). Within a bar, per direction: if that direction
  slot is free (and total open < 2), ONLY the highest-strength
  candidate of that direction may fill; weaker same-bar
  same-direction candidates are skipped permanently, counted
  skipped_ranking. Ties: alphabetical symbol (deterministic).
- If direction slot already occupied by an earlier trade, all
  same-bar candidates of that direction are correlation-skipped
  exactly as v5 (ranking does not evict open trades, no queue).
- Long and short same bar: independent slots, both may fill (v5).
- Rationale: strongest normalized breakout = most decisive channel
  penetration per unit volatility; calibration wallet pressed A+
  setups. Trade-off stated: strength may select late/chasing
  entries (v9 lesson); gate judges, not comfort.

## Gates (identical, unchanged)
Pass to forward paper only if ALL: >=200 filled; net E[R]>=+0.15R
(>=+0.20R if payoff ~6.7x); DSR>=0.65 at K=28; PF>=1.3; realized
payoff>=4x; no symbol cell < -5R; top-3 removal E>0; max single
loss <=1.0% equity. Mined window = kill/validation only; Stage B
forward >=200 untouched mandatory before live money/selling.
Paper only. Report: funnel incl. skipped_ranking, per-symbol,
long/short, friction 1x/1.5x/2x, exits, weekly clustering/
effective sample, top-winner fragility, v5 comparison.
