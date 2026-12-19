---
name: entry-timing-masters
description: Entry timing from world masters, measured. Timing is metric #1 in MaFin PDCA review.
---
# Entry Timing Masters — توقيت الدخول

Trigger case (2026-12-18): ETH short direction right, stop hit before TP1.
Lesson: direction ≠ trade. Entry timing + stop placement decide.

## Essence per master (الزتونة)
- **Livermore — Pivotal Point:** لا تدخل على أول لمسة؛ ادخل لما السعر يعدّي نقطة محورية بحسم. اختبارنا: إغلاق يتجاوز البيفوت ≥0.25 ATR. *الأفضل مقاسًا عندنا.*
- **Minervini — VCP:** انكماش التقلب قبل الانطلاق = زنبرك مضغوط؛ دخول عند كسر آخر انكماش بستوب ضيق. عندنا بصيغتنا: سلبي — لا تعتمد قبل إعادة صياغة واختبار جديد.
- **O'Neil — Follow-Through:** يوم تأكيد بعد محاولة الانعكاس/الكسر قبل الالتزام الكامل. عندنا: قوي BTC، سلبي ETH — غير ثابت.
- **Raschke — First Pullback:** أول تراجع بعد الكسر (Higher Low) دخول أأمن من مطاردة الكسر. عندنا (retest limit): أسوأ من الفوري — السوق هنا لا يعيد الاختبار بلطف.
- **Dennis/Turtles:** كسر القناة + ATR sizing + ترك الرابح يجري؛ التوقيت ميكانيكي بلا رأي.
- **Paul Tudor Jones:** «الدفاع أولًا»؛ لو التوقيت غلط اخرج بسرعة، حجم صغير عند الشك، لا متوسط للخسارة.
- **Druckenmiller:** ادخل بقوة فقط عندما تتفق الصورة الكبيرة (HTF) مع الزناد؛ غير كده حجم رمزي أو لا شيء. عندنا HTF وحده لم يحسّن.
- **Wyckoff — Spring/Upthrust:** كسر كاذب ثم استرجاع = فخ للطرف الآخر. عندنا بصيغة 15m البسيطة: سلبي بوضوح.
- **Order Flow:** تأكيد عدوانية المشتري/البائع (حجم + إغلاق قوي في اتجاه الكسر كبديل تقريبي). عندنا: محايد/غير ثابت.

## Measured (2026-12-18, OKX 15m BTC+ETH, 11,999 bars each, Donchian-20 signal, stop 1.5ATR, target 2R, cost 0.05R, adverse-first, zero lookahead)
| Variant | n pooled | E[R] | BTC E | ETH E |
|---|---|---|---|---|
| A immediate | 409 | +0.070 | +0.128 | +0.002 |
| **B Livermore pivot ≥0.25ATR** | **258** | **+0.144** | **+0.194** | **+0.082** |
| C retest limit | 328 | +0.019 | +0.064 | −0.034 |
| D VCP | 112 | −0.056 | +0.023 | −0.125 |
| E follow-through | 178 | +0.121 | +0.280 | −0.057 |
| F HTF aligned | 300 | +0.046 | +0.097 | −0.012 |
| G volume+close | 238 | +0.061 | +0.169 | −0.080 |
| H combo B+E+F | 89 | +0.101 | +0.330 | −0.143 |
| W Wyckoff spring | 455 | −0.068 | −0.073 | −0.063 |
Files: plan/ENTRY_TIMING_PREFLIGHT.md, entry_timing_sim.py, ENTRY_TIMING_RESULTS.json. K += 9.
Verdict: adopt **B as timing gate hypothesis** for forward paper (only variant positive both symbols, ~2× immediate E). Not proof: one regime window (~125d), in-sample selection among 9.

## MaFin pipeline rule (effective now, paper)
1. GO/TACTICAL GO candidate must pass Livermore gate: signal close clears pivot/zone edge by ≥0.25 ATR14 (15m) in trade direction; else downgrade to WAIT, journal reason `TIMING_PIVOT_FAIL`.
2. No retest-limit chasing, no Wyckoff-spring entries, no VCP-only entries until new frozen test passes.
3. Stop distance recorded in ATR units; if stop <0.8 ATR or >2.5 ATR flag `STOP_ATR_OUTLIER`.

## PDCA continuous development — Timing is metric #1 (owner order 2026-12-18)
Every cycle CHECK measures, per signal/trade and aggregated:
- **MAE / MFE (R)** — أقصى انعكاس ضدك / أقصى تقدم معك قبل الخروج.
- **Time to target / time to stop** (bars + minutes); median + % hitting TP1 before stop.
- **Entry delay** — bars from signal close to fill; and pivot-clearance in ATR at entry.
- **Stop distance ATR** — distribution vs outcome (bucket <1, 1–1.5, 1.5–2, >2 ATR).
- Stop-first-then-target rate (حالة ETH) — الهدف خفضها دورة بعد دورة.
Loop: PLAN one timing hypothesis (frozen, K+1) → DO paper signals with timing fields in journal → CHECK timing metrics first, then E[R]/PF → ACT adopt/reject on evidence only. ≥10 developments/day cadence stays; timing review is first item of daily Check/Act.
Journal fields required: `pivot_clearance_atr, entry_delay_bars, stop_atr, mae_r, mfe_r, bars_to_exit, exit_reason, stop_first_then_target`.

<!-- bounded-hill-climbing:v1 -->
## Bounded Hill-Climb Contract

Core mechanics: [skills/bounded-hill-climbing/SKILL.md](../bounded-hill-climbing/SKILL.md). Apply them to **entry-timing-masters** — Entry timing from world masters, measured. Timing is metric 1 in MaFin PDCA review.
- **Candidates:** generate diverse production/QC candidates differing by workflow, check order, evidence capture, threshold, and repair lever; screen cheaply before expensive production/judging.
- **Objective (frozen before scoring):** defect detection 35, false-alarm control 20, speed/cost 15, evidence quality 15, learning value 15.
- **Hard gates:** hard gates cannot be averaged away; no fake scores; calibrated probability only; final artifact verified in real environment.
- **Evidence:** frame/evidence strip, gate ledger, before/after metrics, calibration log; proposer and judge stay separate where feasible, with blind randomised pairwise finalists for subjective choices.
- **Budget:** micro = 3 candidates, beam 2, 1 refinement + 1 final round; standard = 5–8 screened to beam 3, max 2 refinement rounds here + max 3 final-whole rounds; deep only by explicit owner order with a written cap.
- **Refinement:** keep a diverse beam/Pareto set, change one lever at a time (declare coupled surfaces), accept only improvement above evaluator noise with no hard-gate/guardrail regression, and revert losers.
- **Stop:** target reached, 2 no-keep rounds, marginal gain inside noise/below threshold, evaluator disagreement dominates, or time/cost/render cap reached; one bounded bold jump only if budget remains.
- **Final whole:** verify the shipped/published whole and feed measured outcomes into the next climb; then run the repo final-whole climb before ship/publish.
- **Ledger:** record candidate, lever, evidence, score, gates, cost, keep/revert/beam decision, and next hypothesis in the repo hill-climb ledger.
