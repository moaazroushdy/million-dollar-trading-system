# PDCA Cycle 47 — 2026-12-20 ~16:57 EET (candidate funnel, non-K, K=46)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK (MaFin original first)
- MaFin-original: 519 verdicts (505 STAND ASIDE / 2 TACTICAL GO / 12 WAIT),
  equity $97.78 (-$2.22, 2 closed, 0 open), alerts []; integrity post-fix
  coverage 100%/100%, lag p95 3.27m, current_alerts [].
- K40 bull cell: 0/200 closed, forward blocked 2.
- K46 pivot shadow: first forward blocked episodes CLOSED 2/200,
  E +0.024R (BTC SHORT -1.13R stop; ETH SHORT +1.178R TP2), passed 0.
  n=2 — no conclusion, gate verdict unchanged.
- Turtle v17 (background, one line): 0 open / 0 closed, Stage B 0/200.
- Something better? YES — K40 starvation is upstream of the optimizer:
  candidate generation inverted vs regime (below).

## PLAN (frozen in PDCA_CYCLE47_PREFLIGHT.md)
Non-K diagnostic ledger journal/candidate_funnel.py, read-only, CHECK
order after k46_pivot_shadow. No gate/strategy/alert change. K stays 46.

## DO / verification
Selftest 6/6; live funnel: BULL candidates>0 10/124 (8.1%, zero 114),
BEAR 2/67 (3.0%), CHOP 10/157, SIDEWAYS 128/171 (74.9%, squeeze_brk
148 audit rows). Jayce bias bearish 519/519; raw 1H+4H bearish 521/521
jayce files (BASE bullish 257); bull KER median 0.307, >=0.45 in 33/124
(pro_jayce_long escape hatch). BTC flat 46,431->46,284 over journal —
HTF bearish may be genuine, not proven bug. signals/equity/v17 md5
invariant.

## ACT
Adopted as CHECK diagnostic; PDCA_LOOP wired, GEMINI v4.6. K=46, paper
only, MaFin-original edge NOT proven. Next: K47 frozen spec — HTF Jayce
bias recompute audit (raw 1H/4H candles vs journalled bias) before any
mechanism change; K40/K46 rows keep accruing untouched.
