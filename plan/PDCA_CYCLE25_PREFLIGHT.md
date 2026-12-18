# PDCA Cycle 25 Preflight — Stage B runner parity audit (non-K)
2026-12-18 22:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline.

## CHECK
Journal 192 verdicts (190 STAND ASIDE, 2 TACTICAL GO). Paper $100 equity
$97.78 (2 closed stops, -$2.22, 0 open). Stage B v11 0/200 closed, 0 open,
gate NOT passed, paper only. K=37 spent. Something better? YES — cycles
13/14 already found two material runner/sim parity bugs pre-first-fill;
v19 lesson (cycle 24) says audit that standing rules exist in code as
assumed. The forward journal is the only gate that matters and it runs
~5.9 years; a silent parity bug discovered after fills would void it.
Exit-economics POC (new K) queues behind this audit + owner v17 decision.

## PLAN (one step, non-K, no hypothesis, no rule change)
Audit `journal/turtle_v11_paper.py` against frozen sim `plan/pdca_v11_sim.py`
semantics, quantifying each candidate divergence:
1. ATR20 Wilder: runner seeds from 300 fetched bars, sim from full history.
   Measure max relative ATR diff (full vs last-300 window) over cache history.
2. Data source: sim bars aggregated from 15m bundle cache vs runner OKX spot
   4H. Measure OHLC diffs on overlapping bars (all 12 symbols if cache allows).
3. Same-bar multi-symbol cap allocation order (sim stable sort vs runner sort).
4. Pod halve/disable latch update ordering when multiple exits settle in one
   run (sim: exit_time order; runner: open_positions order).
5. Boundary edges by code inspection: forming-bar-None skip, cron lateness
   fill-at-open, downtime > fetch window (position gap journaling),
   channel-exit j>=60 window guard.
Gate: any material divergence found while 0 open / 0 closed = parity fix
allowed pre-first-fill (cycles 13/14 precedent, K unchanged, journalled);
after first fill any fix = new system. No frozen rule values change.
