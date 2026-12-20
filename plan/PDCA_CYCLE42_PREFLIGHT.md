# Cycle 42 preflight — FROZEN before testing (2026-12-20 06:54 EET, non-K, K=39)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

CHECK facts: v17 new closed 4H bar 2026-12-20T00:00Z, 0 signals/0 open/
0 closed, Stage B 0/200. LTC LONG was NEAR (0.521 ATR, cycle 40-41) and
closed 42.55 < channel hi 44.39 = NO entry; now 1.774 ATR away, NEAR
cleared. That near-miss left no durable record: v17_proximity.py writes
only the latest snapshot, overwritten every run. Stage B pacing
(~43 trades/yr backtest => 200 gate ~4.7y) cannot be measured forward
without a NEAR denominator: how often symbols get NEAR, for how many
consecutive 4H bars, and whether NEAR converts to entry or expires.

PLAN (one step, non-K display/bookkeeping only): append-only proximity
history in journal/v17_proximity.py:
- journal/v17_proximity_history.jsonl: one row per symbol per NEW closed
  4H bar (symbol, last_bar, nearest_side, nearest_atr, near, last_close,
  channel_hi/lo). Dedup key (symbol,last_bar): re-running on the same
  bar appends 0 rows (idempotent). Forming-bar fields never recorded
  (zero lookahead: closed bars only).
- V17_PROXIMITY.json gains `history` summary: rows, bars_covered,
  near_rows, near_episodes (maximal consecutive-bar NEAR runs per
  symbol+side, 4H adjacency), min_nearest_atr. No alert, no threshold
  change, NEAR stays display-only <=1 ATR.
- Backfill: NONE. History starts today; the LTC cycle 38-41 NEAR episode
  is noted in the report as pre-ledger, never reconstructed into rows.

Frozen gate: synthetic fixtures exact (dedup, episode counting incl.
side-flip and gap breaking an episode, empty history); live run appends
exactly 12 rows (one per symbol, bar 00:00Z), immediate re-run appends 0;
signals/equity/v17-state md5 invariant. Paper only, edge NOT proven.
