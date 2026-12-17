# PDCA Cycle 14 — Preflight (frozen before execution, 2026-12-18 00:54 EET)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK (this cycle)
- `journal/signals.jsonl`: 35 verdicts, all STAND ASIDE, 0 GO/TACTICAL GO
  (last candle close 22:45Z). Stage B v11: 0 open / 0 closed / 0.0 pod-R,
  gate distance 0/200, unchanged. No blocker.
- Something better to do? YES — before spending K=31 on a new mechanism,
  audit Stage A sim vs Stage B runner semantic parity (Cycle 13 fixed
  funding; other divergences may remain). Suspected divergence found by
  code read:
  1. Sim `candidates()`: per symbol, after a breakout candidate the scan
     jumps to `exit_i+1` EVEN IF portfolio cap skipped the candidate —
     a cap-skipped breakout can never re-signal.
  2. Runner: evaluates breakout on every new closed bar; a cap-skipped
     symbol whose close stays beyond the 120-bar channel re-signals on
     later bars and can enter late (worse price) once a slot frees.
  3. Minor: runner TIME45D bar also allows STOP/CHANNEL on bar 270;
     sim checks stop/channel only up to bar 269, then time-exits.
  4. Minor: runner ATR seeded on 300 fetched bars vs sim full history
     (Wilder decay makes this negligible — verify magnitude).
  5. Runner evaluates only the LAST closed bar: cron downtime >4h
     silently drops intermediate signal bars (exits still scan all).

## PLAN (ONE step, parity audit POC — not a new hypothesis, K stays 30)
- Offline POC on the same Stage A cache bundles (746d, 12 symbols):
  A) sim path: `pdca_v11_sim.candidates` + `run_portfolio(1.5x)`.
  B) runner-style bar-by-bar replay: every-bar breakout signal,
     next-open fill, same stop/channel/time exits, cap max2/1-dir/
     1-symbol, same sizing/pod/friction/funding. Exits processed
     before entries at each bar (runner order).
- Compare: fills, E[R], total pod-R, fill overlap (symbol+entry_time),
  runner-only fills and their pod-R contribution.
- Decision rule (frozen now): if runner-only fills >10% of fills OR
  |E diff| >0.05 pod-R, divergence is material -> fix runner BEFORE
  first Stage B fill to sim semantics (candidate consumed until its
  hypothetical exit, cap-skip included), K unchanged, pre-first-trade
  parity fix like Cycle 13. If immaterial, document and leave runner.
- Frozen gate unchanged. Paper only, no live money/selling.
