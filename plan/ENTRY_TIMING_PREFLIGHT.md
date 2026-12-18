# Entry Timing — Preflight (frozen before run, 2026-12-18)
Trigger: ETH short 2026-12-18 hit stop 1457.09 before TP1 1422.71 (direction right, timing/stop wrong).
Question: which entry-timing rule improves E[R] vs immediate entry?
Data: OKX public 15m BTC/ETH SWAP, closed bars only. Signal: close beyond prior 20-bar extreme (Donchian), non-overlapping (skip 20 bars). Stop 1.5 ATR14, target 2R, time exit 96 bars, adverse-first, cost 0.05R/trade.
Variants: A immediate next open | B Livermore decisive pivot ≥0.25ATR | C retest limit at pivot ≤8 bars | D Minervini VCP contraction | E O'Neil follow-through delay | F Jones/Druckenmiller HTF(48h EMA) alignment | G volume+strong close (order-flow proxy) | H combo B+E+F | W Wyckoff spring/upthrust.
Zero lookahead: signal bar i closed; entry ≥ i+1. K += 9 variants declared. No tuning after seeing results; winner = hypothesis for forward paper, not proof.
