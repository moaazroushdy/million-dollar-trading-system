# PDCA v13 Stage A — Report (Cycle 15, executed 2026-12-18 02:54 EET, frozen spec)

Mechanism: v11 Channel A (4h Donchian 120/60, long half-risk) +
B-state 60/30 agreement filter (A candidate passes only if a
same-symbol, same-direction 60/30 B candidate is live at A signal
time). K=31. Spec `PDCA_CYCLE15_PREFLIGHT.md` frozen before run;
sim `pdca_v13_sim.py` run once. Results
`PDCA_V13_STAGE_A_RESULTS.json`.
Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## Verdict: REJECTED — filter is redundant, gate NOT passed
Internal validity check passed first: unfiltered A replay reproduced
v11 exactly (457 candidates, 69 fills, E +0.4307 pod-R, total
+29.716, cap skips 388) before v13 numbers were read.

The filter dropped only **2 of 457** A candidates (1 long, 1 short;
kept 455). Both dropped candidates would have been correlation-cap
skipped anyway (cap skips 388 -> 386, fills unchanged). Result is
therefore **identical to v11 in every fill**:
- Trades 69 (gate >=200) ✗ · Win 24.6% · Total +29.716 pod-R
- E **+0.4307** ✓ · PF **1.828** ✓ · Payoff **5.593x** ✓
- MaxDD 6.695 pod-R · DSR K=31 **0.0768** ✗ (gate >=0.65)
- Top-3 removal E **-0.158** ✗ · Max single loss 0.269% ✓
- No symbol cell < -5 pod-R ✓ (worst DOT -4.154/8)
- Long 36 **-2.168** · Short 33 **+31.884** (unchanged asymmetry)
- Friction 1x E +0.4404 · 1.5x +0.4307 · 2x +0.4210
- Effective sample (week) 41.4, 49 weeks, max 3/week
- 5/8 gates, same as v11. Frozen decision rule required top-3
  strictly better for champion change: equal, so **v11 remains
  champion; Stage B v11 journal continues untouched** (0 open /
  0 closed / 0/200 at cycle start). Paper only, no live money,
  no signal selling.

## Diagnosis (why redundant)
Breaking the 120-bar channel implies price is beyond the 60-bar
channel, and the B scan re-signals on the next bar after any B
stop/30-channel exit while price stays beyond 60 — so a live
same-direction B candidate exists at 455/457 (99.6%) of A signals.
B-state agreement carries ~zero independent information over the A
breakout itself, same failure shape as v9's regime gate (redundant
with breakout). Selection-filter family on this base is now
falsified four ways: v8 universe queue, v9 regime gate, v10 slot
ranking, v13 B-agreement. K=31 spent honestly; DSR of the champion
series at true K falls 0.083 -> 0.077 — no free trials.

## Next cycle options (freeze first, K=32)
A) Exit-side mechanism (untested family): A entry 120 with faster
   30-bar exit — recycle slots sooner, less tail giveback; stated
   risk payoff amputation (v7 90/45 warning).
B) Universe expansion on v11 base with data-quality gate (v12
   option C, still untested on half-risk base; v8 diluted on v5).
C) Non-K robustness POC: subperiod/bootstrap audit of v11 series
   (E confidence interval, P(E<=0)) to price gate distance honestly
   while Stage B accrues — no new hypothesis, K unchanged.
Same gates; Stage B >=200 untouched mandatory before live money
or selling signals.
