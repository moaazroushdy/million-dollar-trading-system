# MaFin الأصلي — إعادة تركيز وتحسين (قرار المالك 2026-12-20 12:15 EET)

Skills: quant-strategy-audit + btc-trading-masters + entry-timing-masters + bounded-hill-climbing.
Paper only. Backtest-positive ≠ edge proven. Zero lookahead, 1.5× costs.

## الخلاصة بالأرقام أولًا
- باكتيست MaFin الأصلي الأفضل: **79.2% فوز، 24 صفقة، +7.36R، PF 2.62** (90 يوم، BTC نازل 26.9%).
- تفكيكه: BEAR_TREND ‏7/7 فوز +5.90R (80% من الربح)، BULL ‏3/4 +1.67R، SIDEWAYS ‏9/13 فوز لكن **−0.21R** (الفوز الصغير والخسارة الكبيرة).
- الاختبار الأوسع Phase 2 (12 عملة، 746 يوم): optimizer ‏84 صفقة **−5.15R، PF 0.86**. الخلية الرابحة الوحيدة: optimizer×BULL_TREND ‏+6.08R/37، PF 1.50.
- اختبارات اليوم على سجلات Phase 2 (تشخيصية mined، مش إثبات): بوابة BULL-only هي الوحيدة الموجبة (+4.73R قبل فلتر المحفظة، OOS +2.36R/11). باقي الميكانيزمات مرفوضة بالأرقام تحت.
- **الحكم: MaFin الأصلي هو الأولوية من دلوقتي. Turtle v17 متتبع ورقي في الخلفية، سطر واحد في التقارير، وكل رقم يتلبّل باسم نظامه.**

## 1) Reproduction / decomposition of the 79.2% run
Source artifact (verified on disk): `repo/logs/optimizer_summary_20261202_212811.json`
in the ai_forecast audit copy. Exact logged config:
`days=90, symbols=BTCUSDT, step_minutes=45, eval_minutes=90, cvar=1.5, beta=1.25,
baseline=False`. QP calibration was ON inside the run (n=62 samples, weights
mc 0.151 / magnet 0.345 / jayce 0.248 / gemini 0.256) — i.e. weights adapted
on data overlapping the test window (audit flaw #4/#2). Result: 24 trades,
19 wins (79.2%), +7.36R, avg +0.307R, PF 2.62, maxDD 1.78R, net +1.96%,
DSR 0.601, bootstrap CI95 avg R [+0.008, +0.585], readiness
PROMISING_NEEDS_MORE_DATA (own gates failed: 24<200, DSR<0.65).
IS 14 trades +2.63R PF1.78; "blind OOS" 10 trades +4.74R PF5.04 (not blind:
QP calibrated inside it). Friction stress: 1.5× → +6.03R PF2.24; 2× → +4.69R PF1.90.
9 candidate trades skipped for overlap.

Cell decomposition (regime): BEAR_TREND n=7, 7 wins, **+5.90R**, PF 99 (no loser);
BULL_TREND n=4, 3 wins, +1.67R, PF 2.53; SIDEWAYS_RANGE n=13, 9 wins (69.2%),
**−0.21R**, PF 0.94, maxDD 2.33R. Avg win +0.63R vs avg loss −0.91R.

**Why it won:** one BTC bear leg (−26.9% in 90d) where trend-aligned shorts
went 7/7; the optimizer stood aside ~97% and only took high-agreement setups.
**Why it did not generalize (Phase 2, 12 symbols × 746d, 12h step, frozen
adaptation, 1.5× friction):** bear shorts inverted (BEAR cell −9.18R/30
portfolio, PF 0.47; pre-filter bear shorts −12.43R/57, PF 0.40), range stayed
negative (−1.11R), and only BULL_TREND stayed positive (+6.08R/37, PF 1.50).
The 79.2% was regime concentration + small n + in-window QP adaptation, not a
portable edge. Exact bit-for-bit rerun is **not possible** from repo artifacts:
the live data/ledgers and the exact bundle snapshot of 2026-12-02 are not in
the repo (data/ excluded), and QP state at run time is only summarized. The
decomposition above is from the logged summary artifact itself — verified, not
reconstructed. Blocker stated, nothing faked.

## 2) Improvement programme — bounded hill climbing, frozen before test
Frozen objective: E[R] and PF on untouched forward/paper data; hard gates
unchanged (≥200 trades, E≥+0.15R, DSR≥0.65 at true K, PF≥1.3, payoff≥4×,
1.5× costs+funding+gap, zero lookahead). One lever at a time. Today's screen
is **diagnostic on mined Phase 2 records** (160 active pre-portfolio trades,
total −9.75R, E −0.061, PF 0.77; win% here = realized_r>0 strict, BE/NO_FILL
counted non-win, hence lower than portfolio win%). Diagnostic ≠ proof; any
survivor must pass a frozen forward test before adoption. K continues from 39.

| K | Mechanism (one lever) | n | Total R | E[R] | PF | Verdict |
|---|---|---|---|---|---|---|
| 40 | BULL_TREND-only gate on optimizer trades | 65 | **+4.73** | +0.073 | 1.33 | **Survivor → frozen forward test** (OOS slice +2.36R/11, E +0.214, PF 2.08) |
| 41 | Trend-aligned only (long@bull + short@bear) | 121 | −8.28 | −0.068 | 0.76 | REJECTED (bear shorts poison it) |
| 42 | Trend regimes only (drop range/chop) | 124 | −7.70 | −0.062 | 0.78 | REJECTED |
| 43 | Drop trend_pullback source | 73 | −4.08 | −0.056 | 0.81 | REJECTED (still negative) |
| 44 | Planned RR ≥ 2 only | 88 | −5.04 | −0.057 | 0.77 | REJECTED |
| 45 | BULL + LONG only | 64 | +4.15 | +0.065 | 1.29 | Dominated by K40 (one bull short +0.58R); keep K40 simpler |

Cell truth table (pre-filter): BULL long +4.15R/64 PF1.29; BEAR short
−12.43R/57 PF0.40; SIDEWAYS long −2.44R/14; SIDEWAYS short +1.33R/18 PF2.15
(small n, mined — hypothesis only, not a mechanism yet). Sources:
trend_pullback −5.68R/87, pro_jayce_gemini −3.17R/30, squeeze_brk −2.20R/35,
claud_7gate +1.30R/7 (tiny n). Direction: LONG +1.71R/82 PF1.08 vs SHORT
−11.46R/78 PF0.50 — MaFin's short side is the defect to fix, not tune around.

## 3) What changes in MaFin going forward
1. **Headline = original MaFin.** Every report labels which system a number
   belongs to (MaFin original vs Turtle v17 background). v17 = one line.
2. **K40 frozen forward test:** optimizer GO/TACTICAL GO trades journalled
   paper-only; the BULL_TREND cell is the candidate strategy, all other cells
   journalled as counterfactual. Adoption only after ≥200 forward trades in
   cell pass frozen gates — at Phase 2 rate (~37 bull trades/746d portfolio)
   that is slow; finer step (240m) + perp derivatives data are the honest
   accelerants, not looser gates.
3. **Bear/range fix queue (one lever each, frozen spec before test):**
   (a) bear-short redesign — direction-aware PAC already pushed 2026-12-19,
   needs forward measurement; (b) range fades stay gated off (pushed);
   (c) short-side payoff gate (planned RR + stop-ATR outlier flag from
   entry-timing-masters) as K46 candidate, spec before any scoring.
4. Audit fixes already in ai_forecast (2026-12-19): direction-aware PAC,
   range-fade gate, deterministic Telegram alert, numpy import, tfSecs.
   Owner local `D:\Moaaz\proj\MaFin` still needs `git pull`.

## 4) Exact next step
Next PDCA cycle: write K40 frozen spec file (cell definition, journal fields,
gate, stop rule) BEFORE scoring any new data, wire bull-cell counterfactual
journal into the 15m runner, and report MaFin-first. No strategy change is
adopted today — K40 is a survivor hypothesis, not a proven edge.
