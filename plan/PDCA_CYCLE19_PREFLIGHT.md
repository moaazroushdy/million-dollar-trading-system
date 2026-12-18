# PDCA Cycle 19 Preflight — Funding-Complete Stage A Re-Score (non-K audit) — FROZEN BEFORE EXECUTION
2026-12-18 10:54 EET. Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK
- Journal signals.jsonl: 110 verdicts (109 STAND ASIDE, 1 known TACTICAL GO).
- Stage B v11: 0 open / 0 closed / 0.0 pod-R, gate 0/200, last runner
  2026-12-18T08:44Z, shadow_positions [], no blocker.
- Something better to do? YES — before burning K=34 on another mined
  variant (exit 120/30 or direction asymmetry), close the known cost
  hole: Stage A bundles carry funding for BTC only (293 rows; other 11
  symbols zero — Cycle 17), while Stage B live runner charges OKX
  funding for ALL 12 symbols (Cycle 13 parity fix). So champion v11's
  Stage A E+0.431 is scored under cheaper accounting than the forward
  journal that must pass the gate. Quantify the understatement first;
  it reprices every future K decision. This is pre-listed candidate
  (B) from Cycle 18. Audit only — K stays 33, no mechanism change,
  champion/Stage B/gate untouched whatever the number.

## PLAN — audit spec (frozen)
1. Fetch OKX `{SYM}-USDT-SWAP` funding-rate-history for all 12 v11
   symbols over the full Stage A bar window (same endpoint/pagination
   as journal/turtle_v11_paper.py fetch_funding). Cache raw rows to
   plan/funding_cache/{SYM}.json with fetch timestamp. Report per
   symbol: rows, first/last event, max gap; flag any symbol whose
   history starts after window start (partial coverage, stated).
2. Validity gate (must pass before reading audit numbers): original
   funding path (bundle funding, BTC only) reproduces v11 exactly —
   69 fills, E +0.4307, total +29.716 pod-R at 1.5x friction.
3. BTC cross-check: fetched BTC funding vs bundle BTC funding on
   overlapping timestamps (count, max abs rate diff). Mismatch =
   report, do not silently prefer either source.
4. Full re-score: identical v11 sim (12 syms, Donchian 120/60, 2N
   stop, cap max2/1-per-dir, long w0.5/short w1.0, pod halve DD>=15 /
   disable DD>=25, adverse-first, 45d, zero lookahead) with funding
   for all 12 symbols, funding_r = sum(-direction*rate/stop_pct) over
   entry_time<=ft<=exit_time (identical formula). Friction 1.5x
   primary, 1x/2x sensitivity. Full portfolio rerun (pod state can
   shift fills), NOT just re-pricing the same 69.
5. Attribution: on the original 69 fills, funding delta (full minus
   booked) in pod-R by symbol and by direction; count fills whose
   sign flips.

## Frozen materiality rules (decided before results)
- MATERIAL if any: |delta total_r| >= 2.0 pod-R, OR E crosses the
  +0.15 gate line, OR filled-trade count changes vs 69.
- If E_full < +0.15: champion's Stage A no longer clears even the E
  gate line under Stage B accounting — downgrade expectation in log +
  GEMINI changelog, K=34 priority becomes direction-asymmetry (long
  bleed + long funding drag compound) over exit-tuning.
- If not material: caveat retired, v11 numbers stand as scored,
  K=34 goes to pre-listed (A) exit 120/30 or (C) direction asymmetry
  on merit.
- Either way: gate NOT passed (Stage B 0/200), paper only, no live
  money, no signal selling. Adoption/rejection N/A — audit only.

## Risks stated pre-results
OKX funding history depth may not cover full window for every symbol
(coverage reported, gaps never filled with zeros silently — missing
events book 0 only where history is absent, and that is flagged).
Funding sign: longs pay positive funding, shorts receive — net effect
could help shorts (v11 profit engine) and hurt longs; direction of
delta is genuinely unknown pre-fetch. Stage A window remains mined
(K=33); DSR reported at K=33.

## ADDENDUM (2026-12-18, after first fetch, before hybrid re-score)
OKX funding-rate-history retention is only ~94 days (282 rows/symbol,
from 2026-09-15) — it cannot cover the Stage A window
2024-11-29..2026-12-15. First pass delta (-0.046 pod-R) is therefore
PARTIAL (tail-only repricing), NOT funding-complete; the frozen
materiality verdict is suspended, not "not material". Bundle BTC
funding is likewise tail-only (293 rows; 272 overlap OKX exactly,
max diff 0.0).
Binance fapi = 451 geo-blocked, Bybit = 403. Binance Vision monthly
fundingRate zips ARE reachable (verified BTCUSDT 2024-12, 94 rows,
calc_time/funding_interval_hours/last_funding_rate).
Amended source plan (frozen before hybrid numbers):
- Binance Vision monthly funding Nov 2024..Nov 2026, all 12 symbols,
  as historical proxy; OKX fetched series overrides from its first
  event (2026-09-15) onward (venue-true tail, matches Stage B).
- Proxy validation on overlap (2026-09-15..2026-11-30): per-symbol
  Binance vs OKX mean rate, mean abs diff, sign agreement. If proxy
  is poor, verdict = INCONCLUSIVE, not material/not-material.
- Venue caveat stated in report: historical funding is Binance, not
  OKX; Stage B charges OKX live. Same formula, same sim, K=33.
- Materiality rules unchanged from frozen spec above.
