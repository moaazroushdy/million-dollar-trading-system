# PDCA Cycle 23 — v18 ADX Regime Participation (K=36) — REJECTED 3/8
2026-12-18 18:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE23_PREFLIGHT.md`.
Evidence: `pdca_v18_sim.py` + `PDCA_V18_STAGE_A_RESULTS.json`.
Validity filter-OFF reproduced exactly: 69 / +27.918 / E +0.4046.

## CHECK
Journal 164 verdicts (162 STAND ASIDE, 2 TACTICAL GO). Paper $100 equity
$97.78 (2 closed stops, -$2.22, 0 open). Stage B v11 0/200, gate NOT
passed, paper only. Something better? Cycle 22 queued this K=36 spend:
regime-conditional participation vs first/mid-third flatness.

## DO — v18 = v11 + Wilder ADX(14) >= 25 at signal bar (literature
threshold, no grid), skipped signal does not lock the symbol.
Funnel: 650 signals scanned, 264 skipped by ADX, 386 candidates,
63 fills (v11: 457 candidates, 69 fills).

| metric (1.5x, hybrid funding) | v11 champion | v18 ADX>=25 |
|---|---|---|
| n / total pod-R | 69 / +27.918 | 63 / +21.236 |
| E[R] | +0.4046 | +0.3371 |
| PF / payoff | — / — | 1.627 / 4.779 |
| max DD | 6.709 | 9.462 |
| top3-removal E | -0.169 | -0.2323 |
| DSR (true K) | 0.094 @35 | 0.0373 @36 |
| long / short R | -2.44/36, +30.36/33 | +1.09/32, +20.15/31 |
| timing: median hold / stop-exit / give-back | 26b / 63.8% / 1.81R | 39b / 65.1% / 2.15R |

Thirds (entry time): v18 -5.870/26, +1.476/20, +25.630/17 vs v11
-0.068/24, +4.789/25, +23.198/20. First+mid = -4.394 vs frozen bar
>+4.721. Last third now 121% of total (was 83%): concentration got
WORSE, not better.

## ACT / verdict — REJECTED 3/8 (PF, payoff, fills pass; E, total,
maxDD, top3, first+mid fail). No threshold retune.
Honest read: ADX>=25 at a 120-bar breakout selects breakouts that are
already extended (ADX is lagging by construction), and freeing the
symbol after a skip lets later, worse signals consume pod slots —
first-third bleed deepened from -0.07 to -5.87. This is the 5th
falsification of the selection family on this base (v8/v9/v10/v13,
GEMINI v1.4 warned exactly this; cycle 22 pre-listed regime anyway —
that tension is now resolved by evidence: selection is closed).
v11 stays champion, Stage B untouched (0/200, gate NOT passed),
paper only, no live money, no signal selling. K=36 spent and logged.
Next mechanisms must change sizing/exits/universe economics or be
non-K audits/tooling — not who gets selected. Owner decision still
queued from cycle 22 (v17 metric/Stage B question) — unchanged.
