# PDCA Cycle 47 preflight — 2026-12-20 ~16:57 EET (frozen before DO)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK evidence (MaFin original first)
- 519 verdicts (505 STAND ASIDE / 2 TACTICAL GO / 12 WAIT), equity $97.78,
  alerts [], integrity post-fix 100%/100% lag p95 3.27m, current_alerts [].
- K40 bull cell 0/200 (forward blocked 2). K46 first forward episodes
  closed: blocked 2/200, E +0.024R (BTC -1.13R stop, ETH +1.178R TP2) —
  n=2, no conclusion. Turtle v17 background: 0/200, one line.
- Something better? YES — supply: why does BULL_TREND (124 verdicts)
  produce zero K40 candidates? Measured funnel from signal files:
  BULL candidates_evaluated=0 in 114/124; BEAR 65/67; SIDEWAYS only
  43/171 (squeeze_brk generates in range, 148 audit rows). Candidate
  generation is inverted vs the profitable cell.
- Jayce bias bearish 519/519 verdicts; raw 1H+4H bearish 521/521 files
  (BASE bullish 257). pro_jayce_long needs jayce bullish/neutral OR
  KER>=0.45; bull KER median 0.307. BTC flat 46,431->46,284 over journal
  (range 43,979-47,383) so HTF-bearish may be genuine — NOT proven bug.

## PLAN (one step, non-K diagnostic tooling, no gate/strategy change)
journal/candidate_funnel.py: read-only per-regime funnel from
signals.jsonl + signal-file optimizer_telemetry (candidates_evaluated,
vetoes, binding constraints, candidate sources/sides, jayce_bias,
gemini_mode, KER>=0.32/0.45 shares) -> CANDIDATE_FUNNEL.json/AR.md.
Selftest on synthetic rows first; md5 invariance on signals/equity/v17.
Wire into CHECK order after k46_pivot_shadow. K stays 46: this measures
supply, tests no mechanism. K47 candidate queued (frozen spec before
any scoring): HTF Jayce bias recompute-vs-journal audit — is 1H/4H
bearish stale computation or true HTF structure?
