# PDCA Cycle 28 — Livermore pivot parity bug fix (non-K, K=37)
2026-12-19 04:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE28_PREFLIGHT.md`.
Evidence: `PDCA_CYCLE28_RESULTS.json`.

## CHECK
237 verdicts (232 STAND ASIDE, 2 TACTICAL GO pre-schema, 3 WAIT), last 8.3m ago,
alerts none (check_status.py). Paper $100 equity $97.78 (-$2.22, 2 closed,
0 open). Stage B v11 0/200 gate NOT passed; v17 shadow 0 signals/open/closed,
bar parity OK. Something better? YES — the 3 WAITs exposed a live bug.
All 3 schema-era GO candidates (ETH LONG 02:00/02:30/02:45Z) failed the
Livermore gate with clearance exactly 0.0 ATR and pivot_price == spot.
Root cause: `timing_fields()` set pivot = entry_zone edge; the engine builds
zone [entry, spot], so pivot == close and clearance == 0 identically — the
gate could NEVER pass, any symbol/direction. The backtested pivot
(ENTRY_TIMING_PREFLIGHT, entry_timing_sim.py:68) is the prior 20-bar extreme
excluding the signal bar. Live code never implemented the tested hypothesis.

## DO
Fix in `journal/run_pdca_15m.py`: pivot := max high (LONG) / min low (SHORT)
of prior 20 candles excluding signal bar; 0.25 ATR threshold unchanged;
journal adds `pivot_source="prior20_excl_signal"`; short-history -> clearance
None (gate fails safe to WAIT). No new parameter (20 from frozen preflight),
K unchanged. Verified: py_compile OK; synthetic LONG pass clr +1.75, LONG
fail -0.25, SHORT pass +1.75, short-history None.
Honest recompute of the 3 blocked ETH signals under the true pivot
(1573.74): clearance -0.92 / -0.71 / -0.47 ATR — all still correctly WAIT
(close below prior-20 high, stop_atr 2.57-2.87 outlier). No missed trade;
journal history not rewritten.

## ACT
Adopted: live gate now matches the measured hypothesis (E +0.144R, n=258,
hypothesis not proof). K=37, v11 champion, Stage B 0/200 gate NOT passed,
paper only, no live money, no signal selling. Lesson ->
GEMINI_STUDIO_INSTRUCTIONS v2.7. Next: owner v17 decision queued; watch first
schema-era GO with real clearance; K only outside falsified families.
