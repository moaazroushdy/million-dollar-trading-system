# PDCA 15m Timeout Repair — 2026-12-21

## Root cause (measured)
- Normal morning: BTC lag 1.51-1.60m, ETH 1.99-2.12m after candle close
  (engine ~30s/symbol sequential). From 12:00Z lag degraded (BTC 2.51-8.64m,
  ETH 3.84-12.83m) under VM load (load avg ~5, other heavy jobs); 13:45Z ETH
  registered at +12.83m, then ETH 14:00Z/14:15Z slots were missed and 3 cron
  runs hit the 900s deadline.
- Structural multipliers: (1) BTC then ETH fully sequential in one process
  (orchestrator _ANALYSIS_LOCK); (2) catch-up processed pending slots
  oldest-first, each a full engine run, starving the live slot; (3) bundle
  rebuilt from scratch every run: 31d x 2 series x 2 symbols, ~40 sequential
  OKX page requests; (4) equity tracker ran only AFTER the engine, so a
  deadline kill skipped close detection; (5) no in-flight guard, overlapping
  dispatches stacked engines.

## Fix (journal/run_pdca_15m.py only; MaFin strategy/code untouched)
1. Parallel BTC/ETH in separate processes (per-symbol bundle/report files;
   PDCA_SEQUENTIAL=1 restores old path).
2. Live slot first; backfill slots only inside soft deadline
   (PDCA_SOFT_DEADLINE_S, default 600s), else CATCHUP_DEFERRED to next run,
   still labelled backfilled, real engine on closed candle, end_time pinned.
3. Incremental bundle cache: merge one fresh 300-candle page per series into
   cached 31d bundle (dedupe by time, drop forming, trim); full fetch only
   if cache missing/stale >2d or PDCA_FULL_BUNDLE=1. Symbols in parallel.
4. Equity tracker FIRST and in finally (closes never wait on engine).
5. flock skip-if-in-flight guard (SKIP_IN_FLIGHT + equity run, exit 0).
6. TIMING prints per phase (v17/bundle/slot/total); --selftest for
   align/merge logic.

## Verification (live run 2026-12-21 14:32Z, PDCA_NO_ALIGN=1)
- Total 274.1s (4m37s wall) including catch-up, vs 900s deadline: PASS <12m.
- Equity[first] 27.2s and Equity[finally] 25.8s both ran: balance $96.68,
  cumulative -$3.32, 3 closed / 0 open (PAPER/UNPROVEN).
- v17 9.3s; bundle incremental 1.9s BTC / 2.4s ETH (2975 candles each).
- Slots: ETH 14:30Z 101.1s, BTC 14:30Z 108.0s (parallel, STAND ASIDE both),
  ETH 14:15Z backfilled 51.9s, ETH 14:00Z backfilled 46.2s — the two missed
  ETH verdicts recovered via real engine, labelled backfilled=true.
- Journal: 709 rows, 0 duplicate (symbol,candle) pairs; timing fields
  (atr14_15m, registration_lag_min, backfilled) present on new rows.
- Selftest PASS (align/merge).

## Remaining risk
- Engine slot time is load-dependent (~30s idle, ~50-108s under load);
  extreme VM load can still exceed soft deadline — then backfill defers and
  live slot + equity-first still land; journal-integrity audit keeps gaps
  visible. Parallel processes raise peak memory (6 engine subprocesses);
  PDCA_SEQUENTIAL=1 fallback exists if OOM appears.
- Equity tracker itself costs ~26s per run (price fetch) and now runs twice;
  acceptable vs deadline, could be trimmed later.
