# Bull Pod v1 Stage A — Report (2026-12-16)

## Verdict: INCONCLUSIVE-SAMPLE (and negative) — gate NOT passed, no forward paper authorization on this evidence

Frozen spec: `BULL_POD_V1_PREFLIGHT.md`. No rules loosened after seeing results.

## What was run
- Full engine rerun: BTC+ETH, 730d, 4h step = 4,380 steps/symbol (8,760 records), frozen adaptation, QP off, range fades off, caches reused. BTC ~49min, ETH ~41min (one ETH restart after runtime kill at step 2,400 — same frozen run, not a new trial).
- Candidates (optimizer verdict GO/TACTICAL GO + LONG + BULL_TREND + Jayce bullish): **30** (ETH 25, BTC 5). STAND ASIDE was 98.7% of steps.
- Exit simulation (`bullpod_sim.py`, written before results): limit fill at entry_mid within engine wait window (4×15m bars), hard stop with gap-through, scratch at −0.35R before +1R, trail max_high−1R after +2R, 24h time stop, no fixed TP, non-overlap per symbol, pod stops −5R halve / −7.5R disable, R_pod=0.25% equity.
- Costs: round-trip friction (fee+slip)×2 converted to R via stop width; funding from bundle where available (BTC 293 rows, only Sep–Dec 2026; ETH none — funding mostly unmodeled, disclosed); gap-through-stop modeled on 15m opens.

## Results (1.5× friction: fee 6bps + slip 2.25bps)
| Metric | Value | Gate |
|---|---|---|
| Trades filled | **12** (ETH 11, BTC 1) | ≥200 ✗ |
| Win rate | 16.7% (2/12) | — |
| Total / E[R] | −5.10R / **−0.425R** | ≥+0.15R ✗ |
| Profit factor | 0.33 | ≥1.3 ✗ |
| Realized payoff | 1.65× (avg win +1.25R, avg loss −0.76R) | ≥4× ✗ |
| Max drawdown | 7.09R (pod halve triggered at trade 10) | — |
| DSR (K=10) | 0.008 | ≥0.65 ✗ |
| Top-3 removal | E=−0.80R (n=9, 0 wins) | >0 ✗ |
| Max single loss | 0.30% equity | ≤1.0% ✓ |
| Exits | SCRATCH 6, STOP 4, TRAIL 2, TIME 0 | — |

Friction sensitivity: 1.0× E=−0.377R PF 0.36 · 1.5× E=−0.425R PF 0.33 · 2.0× E=−0.474R PF 0.30 (pod disable triggered).
By symbol: ETH n=11 E=−0.351R PF 0.39 · BTC n=1 −1.24R.
DSR: K=1 0.097 · K=5 0.016 · K=10 0.008 · K=20 0.004 · K=50 0.002. True K: Phase 1 optimizer variants + Phase 2 opt/base/regime cells + this = honestly K≥10, likely 20+.

## Why so few trades / why payoff failed (diagnosis, not excuse)
1. **Signal starvation:** optimizer GO/TACTICAL in BULL_TREND long = 30 candidates in 2 years on BTC/ETH; limit-at-mid filled only 12. The Phase 2 bull cell (+6.08R/37) came from 12 symbols — BTC/ETH alone cannot produce 200 trades in any reasonable window at this selectivity. ≥200 trades would need ~30+ years, more symbols, or a different (new-trial) entry definition.
2. **Trail caps payoff:** max_high−1R trail exited winners at +1.17R/+1.33R net. Realized payoff 1.65× vs ≥4× gate. The exit design as implemented cannot produce 4× payoff except on gap-up runners.
3. **Friction in R is brutal:** stop widths ~0.74–2.12% ⇒ friction 0.08–0.22R/trade at 1.5×. Scratch exits gross −0.35R became −0.43…−0.52R net.
4. **Scratch too tight / entries adverse:** 6/12 scratched, several within 0–2 bars — entries fill on the way down through the zone and immediately invalidate.

## What was NOT modeled (limitations)
- Jayce POI/PAC not independently re-verified: candidates are engine consensus plans (require_pac=false on all 30); entry zone taken as POI proxy. No fabricated PAC fills.
- Funding mostly missing (spot-proxy bundles; ETH none, BTC partial 2026). Live funding would likely worsen longs slightly.
- Spot-proxy candles, not perp; no queue/partial fills; 15m intrabar path assumed adverse-first for stop vs trail ordering in same bar (stop checked first).
- Tiered pressing not modeled. Correlation cap never bound (max 2×0.25%).
- Same mined 746d window as Phase 2: validation only, never proof (per preflight).

## Decision
Stage A does **not** earn forward paper as designed: sample 12≪200 and every economic gate failed. This counts as frozen failure #1 for Bull Pod v1. Per preflight, ONE redesigned hypothesis with written mechanism may follow as a new K trial — it must solve signal frequency (universe/entry definition) and payoff capture (trail width) on paper before any rerun, and Stage B forward proof remains mandatory before live money or selling signals.
Artifacts: `BULL_POD_V1_STAGE_A_RESULTS.json`, `bullpod_sim.py`, records `phase2_records_bullpod_{btc,eth}_opt.json` in ai-forecast-audit.
