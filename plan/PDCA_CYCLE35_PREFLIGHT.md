# Cycle 35 Preflight — Owner v17 decision + repairs + bounded backtests
Frozen BEFORE any run in this cycle. Skills: btc-trading-masters +
quant-strategy-audit + entry-timing-masters + bounded-hill-climbing.

Owner order 2026-12-19 18:21 EET (verbatim): «صلح بقرار v17 واعمل كل
الاصلاحات اللازمة علشان السيستم يبقى مظبوط وعايزك تعمل باكتيست وتظبط كل
حاجة لغاية ما الباكتست استنمتج ان السيستم فعلا عنده edge حقيقيى»

Honesty boundary (frozen): backtest on the mined 746d window can NEVER
conclude true edge. Tuning until it does = overfitting/K inflation,
forbidden. Edge proof = untouched forward Stage B >=200 trades passing
frozen gates (E>=+0.15R, DSR>=0.65 true K, PF>=1.3, payoff>=4x,
top3-removal E>0, no cell <-5R, max loss <=1% equity). Paper only.

## 1. Adoption
v17 (long exit 30 / short exit 60, else v11 identical) becomes PRIMARY
Stage B forward paper by owner decision. v11 archived comparison,
state/journal preserved, never rewritten. Both 0/200, 0 trades: switch
costs zero evidence. Primary runner journal/turtle_v17_paper.py, state
seeded from shadow processed-bars (no re-signalling old bars), alerts ON.
Shadow runner retired (file kept, marked superseded).

## 2. Backtest verification (non-K reproduction)
Re-run frozen v17 Stage A; expect 87 fills, total +33.841, E +0.389,
PF 1.79, payoff 5.29, maxDD 6.036 at 1.5x. Robustness: week-block
bootstrap P(E<=0), chronological thirds, top-3 removal, per-symbol
cells, DSR true K, cost stress 1x/1.5x/2x, exit neighbourhood
25/35 long, 50/70 short = SENSITIVITY ONLY, never selection.

## 3. Bounded new mechanisms (max 2, then stop regardless)
K=38 faster signal family: Donchian 60-bar entry (vs 120), exit
long15/short30, all else v17 identical (cap, sizing, 2N stop, costs
1.5x+funding+gap, adverse-first). Hypothesis: ~2x frequency at
acceptable E. Adoption bars (ALL): total>=33.841, E>=0.389, PF>=1.5,
payoff>=4, maxDD<=6.036, top3-removal E>=-0.169, fills>=120.
Even if passed: POC only, Stage B stays v17 (mined data never
replaces forward test).
K=39 exit-economics: v17 + bank 50% at +2R (adverse-first same-bar),
remainder to channel/stop with stop moved to breakeven after partial.
All else identical. Adoption bars: total>=33.841, E>=0.389, PF>=1.5,
payoff>=4, maxDD<=6.036, top3-removal E>=-0.169, fills>=60.
Same POC-only rule. No selection/strength/sizing grids (families closed).
