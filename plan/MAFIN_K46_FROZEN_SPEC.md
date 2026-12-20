# K46 Frozen Forward Spec — MaFin original, Livermore pivot gate shadow
Frozen: 2026-12-20 14:57 EET (12:57Z), BEFORE scoring any forward row.
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Backtest-positive != edge proven. K=46 total.

## Hypothesis (one lever)
The Livermore pivot gate (clearance >= +0.25 ATR vs prior-20 extreme)
applied to MaFin-original optimizer GO candidates destroys expectancy
by blocking pullback entries that would have been profitable; the
blocked arm, taken counterfactually, has positive expectancy.
Mined motivation (NOT proof): pre-spec blocked WAITs 3 episodes,
episode-first +0.925R; gate blocked 10/10 schema-era candidates;
entry-timing backtest pass population (258/409) does not match the
forward optimizer-GO population (0/10 pass).

## Forward epoch (untouched data only)
- Epoch start: candle_close_utc >= 2026-12-20T13:00:00Z. Earlier rows
  are pre-spec history: counted, never scored toward K46.
- Universe: BTCUSDT + ETHUSDT, 15m runner verdicts in
  journal/signals.jsonl (degraded-derivatives caveat stays).
- Blocked arm: verdict WAIT with verdict_original GO/TACTICAL GO and
  timing_gate TIMING_PIVOT_FAIL. Passed arm (reported beside, same
  epoch): post-gate verdict GO/TACTICAL GO.
- Unit of evidence: episode = same symbol+direction+arm candidates
  chained within 4h; only episode-first scored. Per-signal beside it.
- Regime/direction splits reported descriptively only; no sub-cell
  adoption without its own K and epoch.

## Outcome measurement (monitoring ledger)
- journal/k46_pivot_shadow.py derives the ledger read-only from
  signals.jsonl; outcomes via equity_tracker.simulate() imported
  unchanged, fixed $100 independent balance per signal (zone-midpoint
  fill, 24h entry validity, 50% TP1 -> breakeven -> TP2, stop-first
  in candle, 0.07%/side, funding NOT modeled — disclosed).
- Ledger R is monitoring-parity, NOT gate-final. Before any verdict,
  closed episode-first trades repriced at 1.5x costs + funding + gap;
  if repricing is impossible, no verdict.
- Open/pending/expired rows provisional, never in E/PF.
  EXPIRED_NO_FILL reported, excluded from E denominator, disclosed.

## Frozen verdict gate (unchanged hard gates)
Gate is declared harmful (candidate for removal/ redesign, owner
decision) ONLY if blocked arm reaches >=200 closed episode-first
trades with E >= +0.15R, PF >= 1.3, DSR >= 0.65 at true K (=46 + later
mechanisms), payoff >= 4x, after 1.5x costs + funding + gap, zero
lookahead. Below that, interim looks are monitoring only: no gate
change, no threshold tuning, no live money, no signal selling.
Any change to arms, epoch, unit, or gate = new K, new epoch.
NOTE: changing the pivot gate changes K40's candidate definition, so
it would force a new K40 epoch as well (K40 spec) — cost stated now.

## Stop / kill rule
If blocked-arm closed episodes reach 50 with E < -0.15R after
repricing, K46 is declared failed early (gate vindicated on this arm)
and the bear/range fix queue becomes primary. Silence (few
candidates) is pacing, reported with counts, not failure.

## What this does NOT change
Live pivot gate, alerts, equity tracker, K40 ledger/spec, and Turtle
v17 background tracker are unchanged. Blocked candidates still do not
trade; K46 only labels and scores them counterfactually.
