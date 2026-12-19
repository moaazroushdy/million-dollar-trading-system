# Stage B Forward Paper — Turtle v17 PRIMARY (owner decision 2026-12-19)
- Owner order 2026-12-19 18:21 EET: «صلح بقرار v17 واعمل كل الاصلاحات
  اللازمة علشان السيستم يبقى مظبوط…» — v17 adopted primary, cycle 35.
- Runner: journal/turtle_v17_paper.py; state journal/turtle_v17_state.json
  (seeded from shadow processed-bars, 0 trades — switch cost zero
  evidence; both v11 and v17 were 0/200). Journal append-only
  journal/turtle_v17_paper.jsonl. Alerts Arabic on entry/exit.
- v11: archived comparison only; state/journal preserved, never rewritten.
- Rules: v11 identical EXCEPT exit channel LONG 30 / SHORT 60. Entry
  Donchian 120 4h close, next-bar open, 2N stop (N=ATR20), cap 2/1/1,
  LONG 0.5 R_pod SHORT 1.0, pod halve DD>=15 disable>=25, costs 1.5x
  friction + OKX SWAP funding parity + gap-through, adverse-first,
  45d time stop, shadow-position parity for cap-skipped breakouts.
- Gate unchanged: >=200 forward closed, E>=+0.15R, DSR>=0.65 true K,
  PF>=1.3, payoff>=4x, top3-removal E>0, no cell <-5R, max loss<=1%.
- Stage A (mined, NOT proof): 87 fills, +33.841 pod-R, E+0.389,
  PF1.79, payoff5.29, maxDD6.036, DSR(K=37) 0.089, bootstrap
  P(E<=0)=10.4%, last third = 91% of total. FRAGILE.
- Rate ~87/746d = 42.6 trades/yr => 200 in ~4.7 years. Paper only,
  no live money, no selling until gate passes.
