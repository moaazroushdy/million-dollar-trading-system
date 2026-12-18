# PDCA Cycle 22 — Non-K Audit v17 vs v11 (K stays 35)
2026-12-18 16:54 EET. Skills: quant-strategy-audit + btc-trading-masters +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE22_PREFLIGHT.md`.
Evidence: `pdca_cycle22_audit.py` + `PDCA_CYCLE22_RESULTS.json`.
Validity reproduced exactly: v11 69/+27.918/E+0.4046; v17 87/+33.841/E+0.389.
Sample 2024-12-19 -> 2026-12-15 (1.986y), 1.5x friction, hybrid funding.

## CHECK
Journal 150 verdicts (148 STAND ASIDE, 2 TACTICAL GO). Paper $100 equity
$97.78 (2 closed stops, -$2.22; BTC short stopped 2026-12-18 14:44 UTC
-$1.11/-1.121R). Stage B v11 0/200, gate NOT passed, paper only.
Something better? This audit was cycle 21's queued step before any K=36.

## Numbers
| metric | v11 champion 60/60 | v17 long30/short60 |
|---|---|---|
| n / total pod-R | 69 / +27.918 | 87 / +33.841 |
| E[R] | +0.4046 | +0.3890 |
| SD / week-cluster SE | 3.290 / 0.400 | 3.099 / 0.321 |
| E/SE (cluster) | 1.01 | 1.21 |
| 95% CI (cluster) | [-0.380, +1.189] | [-0.241, +1.019] |
| trades/year | 34.8 | 43.8 |
| total pod-R/year | 14.06 | 17.04 (+21%) |
| long / short R | -2.44/36, +30.36/33 | +4.53/53, +29.31/34 |

E difference -0.0156 vs SE_diff 0.513 (independent approx) = 0.03 SE:
the per-trade E gap that rejected v17 is statistically indistinguishable
from zero, while total/year and E/SE both favour v17. BUT neither E is
significant (both 95% CIs include 0; DSR K=35 was 0.094) — hypothesis,
not proof, for both variants.

## Calendar thirds (entry time) — concentration warning
| third | v11 n/total/E | v17 n/total/E |
|---|---|---|
| 2024-12-19..2025-08-18 | 24 / -0.068 / -0.003 | 33 / -2.640 / -0.080 |
| 2025-08-18..2026-04-17 | 25 / +4.789 / +0.192 | 27 / +5.194 / +0.192 |
| 2026-04-17..2026-12-15 | 20 / +23.198 / +1.160 | 27 / +31.287 / +1.159 |

Last third = 83% of v11 total, 92% of v17 total. v17's entire edge
(+5.92) is last-third (+8.09) minus first-third drag (-2.57): the
asymmetric exit helped only in the recent regime. E per third is nearly
identical between variants in thirds 2-3; v17 wins by taking more fills
at the same E, not by better trades.

## ACT / verdict (frozen interpretation)
All 3 frozen checks pass (total/year higher; positive 2/3 thirds;
|E diff| < 1 SE) => evidence supports freezing total-per-year as
CO-PRIMARY beside E for any FUTURE fresh test. No adoption now: v11
stays champion, Stage B untouched (0/200, gate NOT passed), K=35,
paper only, no live money, no signal selling. Adopting v17 would need
owner decision + a NEW Stage B journal; it cannot replace the running
one, and its edge is regime-concentrated, so the honest recommendation
is: keep Stage B v11 running, queue the metric-design decision for the
owner, spend K=36 only on a mechanism that attacks first/mid-third
flatness (regime-conditional participation) — pre-listed, not yet frozen.
