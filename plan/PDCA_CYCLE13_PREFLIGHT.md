# PDCA Cycle 13 — Preflight (frozen before execution, 2026-12-17 22:54 EET)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK (this cycle)
- `journal/signals.jsonl`: 20 verdicts, all STAND ASIDE, 0 GO/TACTICAL GO
  (BTC CHOP_HAZARD, ETH BULL_TREND; last candle close 20:45Z).
- Stage B v11 forward paper: 0 open, 0 closed, 0.0 pod-R — gate distance
  0/200, unchanged. No blocker from journal.
- Something better to do? YES. Known disclosed defect: Stage B runner
  books `funding_r=0` while Stage A sim (`pdca_v11_sim.py:82-84`) charges
  funding `sum(-direction*rate/stop_pct)` over entry..exit. Stage B is
  therefore NOT cost-identical to the frozen spec — an optimistic bias
  for longs in positive funding (the bleed side), pessimistic for shorts.
  Fixing it now, with 0 trades opened/closed, restores spec parity
  before any fill exists. This beats a K=31 mechanism (v12 options B/C):
  a new hypothesis on a mis-costed forward journal wastes the journal.

## PLAN (ONE step, accounting parity — not a new hypothesis)
- Mechanism: unchanged. v11 frozen rules untouched (entry/exit/cap/
  sizing/pod). Only exit cost accounting gains the funding term Stage A
  already had: fetch OKX `funding-rate-history` for `{SYM}-USDT-SWAP`,
  paginate with `after=` (verified: returns records older than ts),
  sum `-direction*rate/stop_pct` for entry_time <= ft <= exit_bar_time
  (identical window/sign to sim). Fetch only for symbols with an open
  position at exit-check time.
- Failure mode: if funding fetch fails, exit still books with
  `funding_r=0` + `funding_missing=true` + error string journalled —
  never silent, recomputable later from history endpoint.
- K: unchanged at 30. No new trial, no parameter, no selection change.
  (If this were after first fill it would restart Stage B; at 0/0 it is
  a pre-first-trade spec-parity fix, logged here before execution.)
- Frozen gate: unchanged (>=200, E>=+0.15, DSR>=0.65 true K, PF>=1.3,
  payoff>=4x, no cell <-5R, top-3 E>0, max loss <=1%). Paper only.

## Verification (pre-stated)
1. Live: funding history reachable for all 12 SWAP symbols.
2. Unit: synthetic events — long pays positive funding (funding_r<0),
   short receives (funding_r>0), out-of-window events excluded,
   pagination merges without duplicates.
3. Runner rerun: idempotent, 0 alerts, state 0/0 unchanged.
4. Magnitude sanity: typical 8h rate ~0.01% => per-event ~0.01%/stop_pct;
   at stop_pct ~5% that is 0.002R/event, ~0.006R/day — small vs 1R but
   over a 45d hold ~0.27R, material vs E gate 0.15R. Worth fixing.
