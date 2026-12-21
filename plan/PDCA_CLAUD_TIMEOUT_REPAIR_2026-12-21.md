# Claud Engine Timeout Repair — 2026-12-21

## Failure
15:15Z slot: engine index 2 (`claudmeduim_rich_solution.py`) subprocess
timeout after 600.2s for BTC and ETH; FAILURE rows journalled 15:26Z.
Prior parallel repair (274s live 14:32Z) and cron timeout 1800s did not
prevent it: the 600s limit is per-engine inside the orchestrator.

## Profiling (measured, BTC replay bundle, load avg ~7, cell 1.5 CPU)
- Claud alone, default threads: ~10 threads/process. Killed unfinished
  at 694s wall, 440 CPU-s, RSS 223MB. Log tail: only the first line
  (2975 candles) — stuck in walk-forward/band-backtest compute.
- Same bundle, `OMP/OPENBLAS/MKL/NUMEXPR/VECLIB_NUM_THREADS=1`: finished
  137s wall, 28 CPU-s, RSS 291MB (Claud internal total 98s).
- Root cause: BLAS thread thrash. 2 symbols x 3 engines x ~10 threads
  = ~60 threads on a 1.5-CPU quota, plus external jobs (ffmpeg/pytest).
  Monte Carlo paths (1500, horizon 500) were NOT reduced — no parameter
  is exposed by the orchestrator and strategy inputs stay identical.

## Fix (journal/run_pdca_15m.py only; MaFin code/ai_forecast untouched)
1. Thread env capped to 1 via setdefault before numpy import; inherited
   by every engine subprocess. Same seed/paths/gates.
2. Progress-aware internal deadline replacing ProcessPoolExecutor:
   symbol processes in own process groups; killed only on stall
   (no new journal row >420s, PDCA_ENGINE_STALL_S) or cap 1200s
   (PDCA_ENGINE_DEADLINE_S). Pending slots then journalled as
   `verdict=WAIT, degraded=true, degraded_reason=...`, direction/entry
   null — honest abstention, no fabricated signal, no row rewritten.

## Verification
- `--selftest` PASS (align/merge/threadcap/degraded row).
- Live cron run with fix: 15:45Z live + 15:30Z/15:15Z catch-up real
  STAND ASIDE both symbols, ~150s per slot-round under load 7.8;
  oldest 15:00Z slots degraded WAIT (labelled) under the first 480s
  deadline version, since replaced by stall-aware deadline.
- Journal prefix (first 711 rows) md5 unchanged; 0 duplicate
  non-FAILURE (symbol,candle) rows; end_time pinning unchanged
  (no lookahead).
- Final stall-aware version, live 16:00Z slot: both symbols journalled
  16:03:57Z (lag 3.97m) under load avg 13.25, real STAND ASIDE, no
  degraded, no FAILURE.
