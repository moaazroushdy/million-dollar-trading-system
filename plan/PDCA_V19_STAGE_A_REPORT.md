# PDCA Cycle 24 — v19 Pod DD Sizing halve@5R/disable@7.5R (K=37) — REJECTED 5/8
2026-12-18 20:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE24_PREFLIGHT.md`.
Evidence: `pdca_v19_sim.py` + `PDCA_V19_STAGE_A_RESULTS.json`.
Validity 15/25 thresholds reproduced exactly: 69 / +27.918 / E +0.4046.

## CHECK
Journal 176 verdicts (174 STAND ASIDE, 2 TACTICAL GO). Paper $100 equity
$97.78 (2 closed stops, -$2.22, 0 open). Stage B v11 0/200, gate NOT
passed, paper only. Something better? Cycle 23 queued sizing; audit
found standing rule (halve -5R / disable -7.5R) never implemented —
v11 code used 15R/25R, which never bound (maxDD 6.709R).

## DO — v19 = v11 exactly, pod thresholds 5.0/7.5R (standing-rule values,
no grid), same latch semantics as v11 code.

| metric (1.5x, hybrid funding) | v11 champion | v19 halve@5/disable@7.5 |
|---|---|---|
| n / total pod-R | 69 / +27.918 | 69 / +11.626 |
| E[R] | +0.4046 | +0.1685 |
| PF / payoff | — / — | 1.561 / 4.774 |
| max DD | 6.709 | 5.688 |
| top3-removal E | -0.169 | -0.1198 |
| DSR (true K) | 0.047 @37 basis | 0.0471 @37 |
| long / short R | -2.44/36, +30.36/33 | -1.485/36, +13.11/33 |
| halved entries | 0 | 62/69 |
| timing: median hold / stop-exit / give-back | 26b / 63.8% / 1.81R | 26b / 63.8% / 1.806R |

Thirds: v19 -2.368 / +2.394 / +11.599 vs v11 -0.068 / +4.789 / +23.198.
First+mid = +0.026 vs frozen bar >+4.721. Disable never triggered.

## ACT / verdict — REJECTED 5/8 (PF, payoff, maxDD, top3, fills pass;
E, total, first+mid fail). No threshold retune.
Honest read: the mechanism as coded is not drawdown control, it is a
one-way latch — halved triggers on the first 5R peak-to-trough dip
(early, first third) and NEVER resets, even after new highs, so 62/69
entries ran at half weight and the last-third tail (+23.2R at full
size) was collected at half size (+11.6R). maxDD fell only because
everything shrank; first-third bleed got WORSE in pod-R (-2.37 vs
-0.07) because early full-size losses preceded the latch while later
recoveries were halved. A DD-sizing rule that does not reset at a new
high-water mark is just global half-sizing with worse sequencing.
Any future sizing test must freeze reset semantics (un-halve at new
HWM) as part of the mechanism — that is a new K, not a retune of this
one, and it queues behind the owner v17 decision.
v11 stays champion, Stage B untouched (0/200, gate NOT passed), paper
only, no live money, no signal selling. K=37 spent and logged.
Next: non-K audit/tooling or exit-economics; owner v17 decision from
cycle 22 still queued.
