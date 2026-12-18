# PDCA Cycle 22 Preflight — Non-K audit: v17 vs v11 E/SE + thirds + total/year
2026-12-18 16:54 EET. Skills: quant-strategy-audit + btc-trading-masters +
thinking-project-pipeline. Frozen BEFORE computing.

## CHECK (at freeze)
- journal/signals.jsonl: 150 verdicts (148 STAND ASIDE, 2 TACTICAL GO).
- Paper $100 equity: $97.78, 2 closed (both stops, -$2.22 cum), 0 open.
  BTC short stopped 2026-12-18 14:44 UTC (-$1.11, -1.121R) since cycle 21.
- Stage B v11 forward: 0/200 closed, gate NOT passed, paper only.
- Something better to do? Cycle 21 (v17 K=35, REJECTED 6/7) explicitly
  queued this audit before any K=36 spend. Yes — this, not a new variant.

## PLAN — one step, NO new hypothesis, K stays 35
Recompute trade-level pod-R for corrected champion (exit60/60, hybrid
funding, 1.5x friction) and v17 (long30/short60) via pdca_v17_sim
machinery; validity must reproduce 69 / +27.918 / E+0.4046 and
87 / +33.841 / E+0.389 exactly, else abort.
Metrics (both variants): n, total, E, SD, naive SE, week-cluster SE
(ISO-week clusters), E/SE, 95% CI (E ± 1.96·cluster SE), span years
(first entry -> last exit), trades/year, total pod-R/year, maxDD (known),
chronological calendar thirds of the common sample span (entry_time in
third; per third n/total/E), direction split.
E-difference SE: independent-sample approximation, labelled as such
(trade sets overlap, so it overstates independence — conservative for
claiming a difference).

## Frozen interpretation (no adoption either way)
Support freezing total-per-year as CO-PRIMARY metric for a future fresh
test only if ALL: (a) v17 total/year > v11, (b) v17 total positive in
>=2 of 3 calendar thirds, (c) |E_v17 - E_v11| < 1x SE_diff.
Otherwise keep per-trade E as sole primary.
Either outcome: v11 remains champion, Stage B untouched, no K spend,
any v17 adoption would need owner decision + NEW Stage B. Paper only,
no live money, no signal selling. Zero lookahead (existing sim), 1.5x.
