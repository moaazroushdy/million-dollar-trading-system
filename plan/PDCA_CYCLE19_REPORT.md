# PDCA Cycle 19 — Funding-Complete Stage A Re-Score (2026-12-18, non-K audit, K=33)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.
Spec frozen in `PDCA_CYCLE19_PREFLIGHT.md` (+ addendum) before execution.
Scripts `pdca_cycle19_funding_audit.py`, `pdca_cycle19b_funding_hybrid.py`.
Results `PDCA_CYCLE19_RESULTS.json`, `PDCA_CYCLE19B_RESULTS.json`.

## Verdict: NOT MATERIAL (barely) — caveat retired with corrected numbers
Gate verdict unchanged: NOT passed, paper only, no live money, no signal
selling. Stage B v11 forward 0/200, journal untouched (110 verdicts:
109 STAND ASIDE, 1 known TACTICAL GO). Champion v11 and Stage B untouched
(audit only, K stays 33).

## Why this cycle
Stage A bundles carried funding for BTC only (tail-only, 293 rows);
Stage B live runner charges OKX funding on all 12 symbols. Champion
E+0.431 was scored under cheaper accounting than the forward journal.
Before burning K=34, quantify the understatement.

## Source reality (measured, not assumed)
- OKX funding-rate-history retention = ~94 days only (282 rows/symbol,
  from 2026-09-15). First-pass tail-only delta was -0.046 pod-R —
  partial, verdict suspended per addendum, not reported as final.
- Binance fapi 451 geo-blocked, Bybit 403. Binance Vision monthly
  fundingRate zips reachable: full coverage Nov 2024–Nov 2026, all 12
  symbols, zero missing months, max gap 8h, 2,333 events/symbol after
  OKX override from 2026-09-15 (venue-true tail).
- Proxy validation on overlap (~230 pairs/symbol): mean Binance vs OKX
  rates close (e.g. BTC 4.9e-05 vs 4.8e-05), sign agreement 75–84%,
  mean abs diff 2.4–5.4e-05. Good aggregate proxy, not venue-identical
  — historical leg is Binance funding, stated plainly.
- BTC bundle vs OKX fetched: 272 overlapping events, max diff 0.0.

## Evidence (identical v11 sim, funding all 12, 1.5x friction, pod-R)
Validity first: original path reproduces v11 exactly (69 / E+0.4307 /
+29.716). Full-funding rerun: **69 fills (unchanged), total +27.918,
E +0.4046, PF 1.769, payoff 5.412, maxDD 6.709, top3-removal -0.169,
DSR K=33 0.069**, effective sample 41.4 (unchanged).
- Funding delta on the same 69 fills: **-1.798 pod-R** (-6.0% of total,
  E -0.026). No sign flips. By direction: shorts -1.529, longs -0.269
  — shorts pay when funding goes negative during their winning down
  moves; the profit engine carries most of the funding bill, not longs.
- By symbol: BCH -0.882, DOT -0.467, AVAX -0.343 dominate (long holds).
- Frozen materiality: |delta| 1.798 < 2.0 threshold, E stays above
  +0.15 gate line, fills unchanged => NOT MATERIAL, but close to the
  line; corrected champion numbers are E+0.405 / +27.92, use these.

## ACT / decision (per frozen rule)
- Funding caveat retired: v11 Stage A under Stage B accounting is
  E+0.405, still fragile (Cycle 16: SE 0.407, block P(E<=0)=13.5% —
  funding correction is small vs sampling noise). No champion change,
  no Stage B change, gate NOT passed, paper only.
- All future Stage A sims must use funding_cache hybrid series (or
  fresher equivalent) — bundle funding is tail-only BTC, never again
  score 11 symbols at zero funding.
- Next K=34 candidates unchanged: (A) exit-side 120/30, (C) direction
  asymmetry (long bleed -2.44/36 under full funding). Selection/cap/
  universe frequency plays remain falsified.
- Lesson -> GEMINI_STUDIO_INSTRUCTIONS v1.8: exchange funding-history
  APIs may retain only ~94 days (OKX measured); verify history depth
  covers the backtest window before trusting a cost audit, and use
  bulk archives (Binance Vision) + venue-true tail override, with
  overlap proxy validation reported.
