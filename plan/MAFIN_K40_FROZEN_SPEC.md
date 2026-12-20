# K40 Frozen Forward Spec — MaFin original, BULL_TREND-only cell
Frozen: 2026-12-20 12:57 EET (10:57Z), BEFORE scoring any forward row.
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Backtest-positive != edge proven. K=45 total (K40-K45 screened
2026-12-20 on mined Phase 2 records, plan/MAFIN_REFOCUS_2026-12-20.md).

## Hypothesis (one lever)
MaFin-original optimizer candidates taken ONLY in regime BULL_TREND have
positive expectancy; all other regime cells are counterfactual only.
Mined diagnostic that motivated it (NOT proof): Phase 2 pre-filter
BULL-only +4.73R/65, E +0.073, PF 1.33; OOS slice +2.36R/11.

## Forward epoch (untouched data only)
- Epoch start: candle_close_utc >= 2026-12-20T11:00:00Z (first 15m close
  after this freeze). Rows before epoch are pre-spec history: counted,
  never scored toward K40.
- Universe: BTCUSDT + ETHUSDT, 15m runner verdicts in journal/signals.jsonl
  (OKX bundles; degraded-derivatives caveat stays on every row).
- Candidate: verdict GO or TACTICAL GO AFTER the Livermore timing gate
  (the live verdict field). Timing-blocked WAIT rows with
  verdict_original GO/TACTICAL GO are counted separately as blocked,
  never scored as K40 trades (they were not taken).
- Cell: regime == BULL_TREND -> in-cell (candidate strategy);
  any other regime -> counterfactual cell. Direction is NOT filtered
  (K45 bull+long was dominated; K40 stays simpler).
- Unit of evidence: episode = same symbol+direction+cell candidates
  chained within 4h; only episode-first is scored. Per-signal counts
  reported beside it. Correlated 15m repeats are not independent trades.

## Outcome measurement (monitoring ledger)
- journal/k40_bull_cell.py derives the ledger read-only from
  signals.jsonl; outcomes via equity_tracker.simulate() imported
  unchanged, fixed $100 independent balance per signal (zone-midpoint
  fill, 24h entry validity, 50% TP1 -> breakeven -> TP2, stop-first
  in candle, 0.07%/side, funding NOT modeled — disclosed).
- Ledger R is monitoring-parity, NOT gate-final. Before any adoption
  verdict, closed episode-first trades are repriced at 1.5x costs +
  funding + gap; if repricing is impossible, no verdict.
- Open/pending/expired-no-fill rows are provisional, never in E/PF.
  EXPIRED_NO_FILL counts as a candidate episode with no trade (reported,
  excluded from E denominator, disclosed beside it).

## Frozen adoption gate (unchanged hard gates)
Adopt K40 as MaFin-original primary cell ONLY if, on forward epoch data:
>=200 closed episode-first in-cell trades, E >= +0.15R, PF >= 1.3,
DSR >= 0.65 at true K (=45 + any later mechanisms), payoff >= 4x,
after 1.5x costs + funding + gap, zero lookahead. Any change to cell,
epoch, unit, or gate = new K, new epoch, this ledger archived.
Interim looks are monitoring only; no adoption, no threshold tuning,
no live money, no signal selling before the gate passes.

## Stop / kill rule
If in-cell closed episodes reach 50 with E < -0.15R after repricing,
K40 is declared failed early (frozen now, not after seeing data) and
the bear/range fix queue (K46+) becomes primary. Silence (few
candidates) is not failure; it is pacing, reported with counts.

## What this does NOT change
Live alerts, equity tracker, timing gate, and Turtle v17 background
tracker are unchanged. Non-bull GO trades still journal/alert as today;
K40 only labels and scores cells. Adoption is a separate owner decision
after the gate.
