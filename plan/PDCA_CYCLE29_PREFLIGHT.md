# PDCA Cycle 29 Preflight — timing-outcome measurement gap (non-K, K=37)
2026-12-19 06:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline.
CHECK: 251 verdicts (244 STAND ASIDE, 2 TACTICAL GO pre-schema, 5 WAIT),
alerts none (check_status.py), equity $97.78 (2 closed, 0 open), Stage B v11
0/200 gate NOT passed, v17 shadow 0/0/0 bar parity OK. Post-cycle-28 WAITs
(03:31/03:45Z ETH LONG) carry real pivot 1573.74, clearance -1.27/-0.92 ATR:
fix verified live, correctly WAIT. Something better? YES — timing is metric
#1 (owner 2026-12-18) but mae_r/mfe_r/bars_to_exit/exit_reason/
stop_first_then_target are written null at signal time (run_pdca_15m.py:72)
and NO code ever fills them. The 2 closed GO trades have no MAE/MFE at all.
PLAN (one step, measurement tooling, no parameter, K unchanged):
journal/timing_outcomes.py, read-only vs signals/equity (md5 proof), for each
CLOSED equity trade fetches OKX 1m (same fetch as equity_tracker) over
[fill, fill+24h] (96x15m horizon from entry_timing_sim) and computes:
R=|entry-stop|; mae_r/mfe_r = max adverse/favorable excursion in R over
[fill, exit] inclusive (raw wick, may exceed 1R); entry_delay_min/bars15
(signal->fill); minutes/bars15 to exit; exit_reason=status;
stop_first_then_target = CLOSED_STOP before TP1 AND TP1 touched after exit
within fill+24h (tp2 variant reported separately); time_to_tp1_min if touched
in window. Output journal/TIMING_OUTCOMES.json + TIMING_OUTCOMES_AR.md,
idempotent. Verify: synthetic LONG/SHORT known-answer, live run on 2 trades,
inputs md5 unchanged, py_compile. Wire into PDCA_LOOP CHECK.
Gate unchanged: Stage B 0/200 NOT passed, paper only, no live/selling.
