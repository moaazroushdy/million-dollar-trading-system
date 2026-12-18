# PDCA Cycle 25 — Stage B Runner Parity Audit (non-K, K=37 unchanged)
2026-12-18 22:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE25_PREFLIGHT.md`.
Evidence: `pdca_cycle25_audit.py` + `PDCA_CYCLE25_RESULTS.json`.

## CHECK
Journal 192 verdicts (190 STAND ASIDE, 2 TACTICAL GO). Paper $100 equity
$97.78 (2 closed stops, -$2.22, 0 open). Stage B v11 0/200 closed, 0 open,
gate NOT passed, paper only. Something better? YES — audit the forward
runner before first fill; cycles 13/14 found material parity bugs this way,
and after first fill any fix voids the journal.

## DO — quantified divergences (runner vs frozen sim)
| candidate | verdict | evidence |
|---|---|---|
| ATR20 from 300 fetched bars vs full history | negligible | max rel diff 1.9e-6 (AVAX), mean ~6e-8, all 12 syms, 4,477 bars each |
| Same-bar multi-symbol cap order | identical | sim stable sort over SYMS-grouped candidates; runner sorted() — SYMS is alphabetical |
| Pod latch order, simultaneous exits | invariant | brute force: 0 order-diffs for n=2 (cap=2 max simultaneous); n=3 counterexample exists (-14,-14,+14) but unreachable under cap |
| OKX spot 4H (runner) vs 15m-bundle cache (sim) | disclosed venue diff | 278 overlapping bars/sym; median OHLC diff 0.005–0.03%, p99 ≤0.14%, wick extremes to 1.8% on crash bars (ETH low 2026-12-04, BTC low 2026-12-15) — stop/channel touches on wick bars are venue-specific; Stage B truth is OKX |
| Stop/channel/TIME45D/funding/friction formulas | identical | code inspection vs sim (adverse-first, gap-through, entry-bar check, funding t0..exit-bar-open, 16.5bps/stop_pct) |
| Forming-bar-None boundary skip | was silent | exact-boundary run skipped signal bar with no journal record and no missed-bar record (gap = 1 bar) |
| Position data gap (downtime > 300-bar window) | was silent | intra-gap stop/channel touches unobservable; only TIME45D bounds exit; nothing journalled |
| Entry fill lateness | unmeasured | fill at forming-bar open regardless of run lag (frozen parity), lag not recorded |

## ACT
Journal-only fixes applied pre-first-fill (0 open / 0 closed, cycles 13/14
precedent, K unchanged, no frozen rule value touched, py_compile OK):
`boundary_skip_no_forming_bar` and `position_data_gap` journal records;
`entry_lag_min` on every signal record for the timing-first audit.
v11 stays champion, Stage B untouched (0/200, gate NOT passed), paper only,
no live money, no signal selling. Lesson -> GEMINI_STUDIO_INSTRUCTIONS v2.4.
Next: exit-economics POC (new K, freeze first) or universe-economics;
owner v17 decision from cycle 22 still queued — v17 Stage B switch needs
his word, not another audit.
