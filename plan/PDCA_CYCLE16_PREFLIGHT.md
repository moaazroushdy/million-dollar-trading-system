# PDCA Cycle 16 — Preflight (frozen before execution, 2026-12-18 04:54 EET)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK (this cycle)
- `journal/signals.jsonl`: 64 verdicts — 63 STAND ASIDE, 1 TACTICAL GO
  (the same ETH SHORT from Cycle 15; alerting is the 15m cron's job,
  not duplicated here). Last verdict 2026-12-18T02:45Z BTC STAND ASIDE.
- Stage B v11 forward paper: 0 open / 0 closed / 0.0 pod-R, shadow 0,
  last runner run 2026-12-18T02:43Z, gate distance 0/200. No blocker.
  Gate verdict unchanged: NOT passed, paper only, no live/selling.
- Something better to do? YES — before burning K=32 on a new mechanism
  (exit-side 120/30 or universe expansion, the Cycle 15 candidates),
  quantify how much of v11's E=+0.431 is even distinguishable from luck
  at n=69 / effective ~41. That decides whether the binding problem is
  signal quality or sample size/frequency. This is pre-listed Cycle 15
  candidate (C): non-K bootstrap/subperiod audit POC.

## PLAN (ONE audit POC, K unchanged at 31, frozen now)
- Input: `PDCA_V11_STAGE_A_RESULTS.json` trades_1_5x, net_r in pod-R
  (1.5x friction + funding already charged). No new hypothesis, no
  parameter search, no re-simulation — pure uncertainty audit, so K
  does NOT increment.
- Internal validity (abort if failed): n=69, total +29.72, E +0.4307
  reproduced within 1e-3 before any audit number is read.
- Frozen computations (seed 20261218, 20,000 resamples each):
  1. IID bootstrap of per-trade net_r: E distribution, 90%/95% CI,
     P(E<=0), P(E<0.15 gate).
  2. Week-block bootstrap (group by ISO week of entry_time, resample
     weeks with replacement, mean per trade) — respects the known
     clustering (49 weeks, effective sample 41.4): same outputs.
  3. Chronological subperiods: halves and thirds by entry order —
     n / total / E each. No cherry-picked windows.
  4. Concentration: top-k removal E for k=1..5; leave-one-symbol-out
     E range; long vs short E (already known, recomputed for record).
  5. Sample-size math: sd of net_r; n needed for 95% CI lower bound
     >0 if true E equals observed E, n=(1.96*sd/E)^2; and for 80%
     power one-sided alpha=0.05, n=((1.645+0.842)*sd/E)^2; converted
     to years at Stage A rate 69 trades/746d.
- Decision rule (frozen): audit only — champion, Stage B journal and
  gate verdict do NOT change whatever the outcome. Classification:
  FRAGILE if week-block P(E<=0) > 10% OR any chronological third has
  E<0 OR leave-one-symbol-out E turns negative; else STABLE-BUT-SMALL.
  Either way next K=32 must attack frequency/universe or exits, never
  selection (falsified 4 ways, Cycle 15). If FRAGILE, frequency/
  universe outranks exit-tuning (more independent trades shrink the
  CI; exit-tuning on 69 trades just re-mines the same tails).
- Hard rules unchanged: paper only, no live money, no signal selling
  until Stage B >=200 untouched trades passes frozen gates
  (E>=+0.15, DSR>=0.65 at true K, PF>=1.3, payoff>=4x, top-3 E>0,
  no cell <-5, max loss <=1% equity). Zero lookahead, 1.5x costs.
