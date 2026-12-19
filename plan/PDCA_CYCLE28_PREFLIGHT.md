# PDCA Cycle 28 Preflight — Livermore pivot live/backtest parity bug (non-K, K=37)
2026-12-19 04:54 EET. Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
CHECK finding: 3/3 schema-era GO candidates (ETH LONG 02:00/02:30/02:45Z) downgraded
WAIT TIMING_PIVOT_FAIL with clearance exactly 0.0 ATR; pivot_price == spot price in all 3.
Root cause (code read): journal/run_pdca_15m.py timing_fields() sets pivot = entry_zone
edge nearest spot; engine builds zone [entry, spot], so pivot==close and clearance==0
identically — gate can never pass, any symbol/direction.
Frozen tested definition (plan/ENTRY_TIMING_PREFLIGHT.md + entry_timing_sim.py:68):
pivot = prior 20-bar extreme EXCLUDING signal bar (max high LONG / min low SHORT);
pass iff close clears pivot by >=0.25 ATR14. Live code never implemented that pivot.
PLAN (one step, bug fix restoring frozen hypothesis, no new parameter, K unchanged):
timing_fields pivot := 20-bar extreme of candles[:-1]; threshold 0.25 unchanged;
journal adds pivot_source="prior20_excl_signal". Verify: synthetic LONG/SHORT pass+fail,
recompute clearance for the 3 blocked ETH signals from bundle candles (diagnostic only,
journal history NOT rewritten), py_compile, check_status alerts none.
Gate unchanged: Stage B v11 0/200 NOT passed, paper only, no live/selling.
