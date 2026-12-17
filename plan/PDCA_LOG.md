# PDCA Log — MaFin Million-Dollar System

Owner order 2026-12-17: continuous PDCA, ~12 cycles/day, >=10
developments/day, POCs on the side, never stop unless owner says.
Gates frozen: >=200 filled, E[R]>=+0.15R, DSR>=0.65 at true K,
PF>=1.3, payoff>=4x, no symbol cell <-5R, top-3 removal E>0,
max single loss <=1% equity. Paper only; no live money / signal
selling until Stage B forward >=200 untouched trades passes.
Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## Cycle ledger (Stage A, mined window 746d, 1.5x friction)
| Cycle | Date | One change | K | Trades | E[R] | PF | Payoff | DSR | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Bull Pod v1 | 12-16 | Jayce zones | — | 12 | -0.425 | 0.33 | 1.65x | — | FAIL |
| Bull Pod v2 | 12-17 | filtered zones | — | 16 | -0.483 | 0.05 | 0.75x | — | FAIL (owner broke 2-failure rule) |
| v3 | 12-17 | Turtle Donchian breakout as-run | 22 | 9 | -1.016 | — | — | — | INCONCLUSIVE neg (pod-stop miscalibrated; post-hoc diag +0.190R NOT a pass) |
| v4 | 12-17 | pod-stop recalibration only | 23 | 46 | -0.527 | 0.365 | — | — | INCONCLUSIVE neg |
| v5 | 12-17 | 4h 120/60, cap max2/1-dir | 24 | 69 | +0.399 | 1.560 | 4.77x | 0.094 | INCONCLUSIVE pos — best so far, 4/8 gates fail |
| v6 | 12-17 | 1h bars (frequency) | 25* | 114 | -0.148 | 0.834 | — | — | INCONCLUSIVE neg (friction cliff at tight stops) |
| v7 | 12-17 | 4h 90/45 channel | 25 | 92 | +0.194 | 1.289 | 3.65x | 0.052 | INCONCLUSIVE pos (payoff amputated) |
| v8 | 12-17 | universe 12->24 symbols | 26 | 93 | +0.159 | 1.207 | 4.14x | 0.043 | INCONCLUSIVE pos (cap binds: 805/898 skipped; quality diluted) |
| v9 | 12-17 | regime-gated longs (BTC>SMA200) | 27 | 64 | +0.386 | 1.526 | 4.58x | 0.069 | INCONCLUSIVE pos (gate redundant w/ breakout; long R worse) |
| v10 | 12-17 | slot ranking by breakout strength | 28 | 75 | +0.242 | 1.322 | 4.87x | 0.047 | INCONCLUSIVE pos (ranking = chasing longs; worse than v5) |

*K labels per each report; DSR always computed at stated K floor.

## Proven lessons (evidence, not opinion)
1. Frequency vs tail trade-off is real: every horizon/universe step
   that adds fills dilutes E and worsens top-3 fragility (v6/v7/v8).
2. Cap max2/1-per-direction is the binding constraint (v8: 90% of
   candidates skipped), but every smarter slot allocation tried
   (v9 gate, v10 ranking) degraded v5's arbitrary allocation —
   slot competition is noise-dominated at this sample size.
3. Long side bleeds in every variant (v5 -4.3R, v8 -11.8R, v10
   -13.9R); all profit = ~3 short tail trades (top-1 BCH short
   +22.67R). DSR <=0.094 in all variants: indistinguishable from
   luck after honest K accounting. No variant is sellable/live.
4. Friction is fine at 4h/2N stops, fatal at 1h (v6 cliff).

## CHECK 2026-12-17 20:54 EET (this cycle)
- Journal `journal/signals.jsonl`: 4 verdicts, all STAND ASIDE
  (BTC CHOP_HAZARD, ETH BULL_TREND; last candle close 18:45Z),
  0 GO/TACTICAL GO. Forward paper trades: 0. Gate distance:
  Stage B 0/200 — unchanged, no blocker from journal.
- Something better to do? Yes: PDCA_LOG.md did not exist despite
  8 cycles — created this cycle (bookkeeping gap closed) and
  pushed to GitHub. Next mechanism cycle should NOT be another
  slot-allocation tweak (v8/v9/v10 falsified that family);
  candidates frozen-first at K=29: (A) v5 as Stage B forward
  paper, (B) half-risk long sizing permission, (C) new signal
  family POC on the side. Owner report warranted: v8+v9+v10
  landed today, all gate-fail, v5 still champion.
