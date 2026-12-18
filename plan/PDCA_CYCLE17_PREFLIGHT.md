# PDCA Cycle 17 — Preflight (frozen before execution, 2026-12-18 06:54 EET)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK (this cycle)
- `journal/signals.jsonl`: 80 verdicts — 79 STAND ASIDE, 1 known
  TACTICAL GO (ETH SHORT, already alerted by 15m cron, not duplicated).
  Last verdict 2026-12-18T04:46Z ETH STAND ASIDE.
- Stage B v11 forward paper: 0 open / 0 closed / 0.0 pod-R, shadow 0,
  gate distance 0/200. No blocker. Gate verdict unchanged: NOT passed,
  paper only, no live money, no signal selling.
- Something better to do? YES — Cycle 16 classified v11 FRAGILE
  (SE 0.407 ~94% of E, week-block P(E<=0)=13.5%, top-2 removal flips
  E negative) and reprioritized K=32 to universe expansion with a
  data-quality gate FIRST, because frequency/CI width is the binding
  constraint (n=237 needed for 95% CI>0 at Stage A E/sd; 33.8/yr).

## PLAN (ONE mechanism, K=32 logged before testing)
- v14 = v11 mechanism byte-identical (4h Donchian 120 breakout close,
  next-open fill, N=ATR20 Wilder, stop 2N, opposite 60-bar channel
  exit, adverse-first, gap-through, 45d time stop, cap max 2 total /
  max 1 per direction / max 1 per symbol, pod -15R halve / -25R
  disable, LONG weight 0.5 / SHORT 1.0 pod-R, costs 1.5x friction +
  funding where present). ONLY change: universe expands beyond the
  original 12 to every additional symbol already present as a
  `*USDT-15m-history-bundle.json` in the same backtest cache that
  passes the frozen DQ gate below. No symbol is added or dropped for
  performance reasons; the DQ gate is the only filter.
- Frozen DQ gate (applied to 4h bars aggregated exactly as v11 sim):
  a symbol is included iff ALL hold:
  1. >= 4,000 4h bars (>= ~667 days, vs original window ~746d);
  2. coverage: bar count >= 90% of BTC's 4h bar count in same cache;
  3. no gap between consecutive 4h bar starts > 7 days;
  4. OHLC sanity: high >= max(open,close) >= min(open,close) >= low
     and all prices > 0 on >= 99.9% of bars;
  5. funding rows present (>0) in bundle (cost parity with v11).
  Original 12 are included unconditionally (they define v11) but
  their DQ stats are reported for comparison.
- Internal validity (abort if failed): v11 replay on original 12
  reproduces 69 fills / E +0.4307 / total +29.72 within 1e-3 before
  any v14 number is read.
- Known risk stated in advance: cap max2/1-per-direction may be the
  real frequency bottleneck (457 candidates -> 388 cap skips in v11),
  so more symbols may mostly change WHICH trades fill (first-come
  selection) rather than HOW MANY. If fills barely rise, that itself
  is the finding: universe alone does not fix frequency under this cap.

## Decision rule (frozen)
- v14 becomes new Stage A champion ONLY if ALL: fills >= 90
  (>=1.3x v11, real frequency gain), E >= +0.35 pod-R, PF >= 1.5,
  payoff >= 4x, top-3 removal E > -0.05, no symbol cell < -5 pod-R,
  maxDD <= 10 pod-R. Otherwise REJECTED, v11 remains champion.
- Either way Stage B v11 forward journal continues UNTOUCHED (never
  silently replace the frozen test in flight); a champion change
  would only be a candidate for a separate future Stage B.
- Gates unchanged: >=200, E>=+0.15, DSR>=0.65 at true K=32, PF>=1.3,
  payoff>=4x, top-3 E>0, no cell <-5, max loss <=1% equity.
  Paper only, zero lookahead, 1.5x costs, publish win or lose.

## Addendum (2026-12-18 06:54 EET, BEFORE any v14 performance computed)
First DQ pass showed funding_rows=0 for every bundle except BTC (293)
— including 11 of the original 12 v11 symbols. Criterion 5 as written
("funding rows present") therefore does not describe v11's actual
cost treatment ("funding where present", PDCA_V11_PREFLIGHT) and
would exclude all 12 extra symbols for a property the base universe
itself lacks. No candidate/performance numbers for extra symbols had
been computed at this point (DQ metadata only), so this is a
spec-parity correction, not result tuning: criterion 5 is replaced by
"funding treatment identical to v11 — charged where present in
bundle, zero where absent; funding_rows reported per symbol".
Criteria 1-4 unchanged. K stays 32. Caveat recorded: Stage A funding
is mostly absent in bundles (BTC only), so Stage A costs understate
funding vs Stage B live charging (Cycle 13 magnitude ~0.006R/day).
