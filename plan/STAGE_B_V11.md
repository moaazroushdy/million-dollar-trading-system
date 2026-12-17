# Stage B Forward Paper — Turtle v11 Champion

- **Start:** 2026-12-17 18:59 UTC (20:59 EET). First live run: 0 signals,
  0 open positions, all 12 symbols fetched OK from OKX, last closed 4h
  bar 2026-12-17T12:00Z. Idempotency verified by immediate rerun
  (no duplicates, processed signal bars recorded).
- **Why:** v11 is best Stage A yet (69 filled, E +0.431 pod-R, PF 1.828,
  payoff 5.59x, maxDD 6.70 pod-R, 5/8 gates) but gate NOT passed
  (69<200, DSR 0.083 at K=29, top-3 removal negative). Owner continuous
  PDCA order: start forward paper now. **Paper only — no live money,
  no signal selling until this Stage B gate passes.**
- **Runner:** `journal/turtle_v11_paper.py` (run after each 4h candle
  close; safe to rerun — idempotent per candle). State:
  `journal/turtle_v11_state.json`. Journal (append-only):
  `journal/turtle_v11_paper.jsonl`. Arabic alert printed only on new
  entry/exit, screenshot-ready summary included; STATUS JSON every run.

## Frozen rules (identical to PDCA_V11_PREFLIGHT.md / Stage A sim)
- Universe: ADA AVAX BCH BTC DOGE DOT ETH LINK LTC NEAR SOL XRP (OKX spot 4H).
- Entry: 4h close beyond prior 120-bar Donchian channel; fill at next
  bar open. N = ATR20 Wilder at signal bar; stop = entry ∓ 2N.
- Exit: hard stop (gap-through at open), opposite 60-bar channel touch,
  or 45d (270 bars) time stop. Adverse-first intrabar ordering.
- Cap: max 2 open, max 1 per direction, max 1 per symbol.
- Sizing: LONG weight 0.5 R_pod (0.125% equity), SHORT 1.0 R_pod
  (0.25% equity); 1 R_pod ≡ 0.25% equity. Pod halve at DD ≥15 pod-R
  (both weights ×0.5), disable at DD ≥25 pod-R.
- Costs at exit: 1.5x friction (16.5 bps round trip / stop_pct) PLUS
  funding identical to Stage A sim — OKX `{SYM}-USDT-SWAP`
  funding-rate-history, `sum(-direction*rate/stop_pct)` over
  entry_time..exit_bar (Cycle 13 parity fix 2026-12-17, executed at
  0 open / 0 closed, K unchanged at 30; fetch failure journals
  `funding_missing=true`, never silent).
- Cycle 14 parity fix (2026-12-18, 0 open/0 closed, K unchanged):
  cap-skipped breakouts shadow-tracked and consumed until hypothetical
  exit (sim candidate semantics; POC showed runner re-signalling gave
  12/72 extra fills, E +0.567 vs sim +0.431 on mined window — untested
  variant, rejected). Shadow replay reproduces sim exactly (69/69).
  TIME45D bar-270 ordering aligned; missed signal bars journalled,
  never backfilled.
- No rule changes mid-Stage-B. Any change = new system, new journal,
  Stage B restarts, K incremented.

## Gate (identical, unchanged)
Pass only if ALL on forward untouched trades: ≥200 closed trades;
net E[R] ≥ +0.15 pod-R/trade (≥+0.20 if payoff ~6.7x); DSR ≥0.65 at
true K (floor 29); PF ≥1.3; realized payoff ≥4x; no symbol cell
< −5 pod-R; top-3 removal E > 0; max single loss ≤1.0% equity.

## Duration honesty (binding constraint)
Stage A rate: 69 filled trades / 746 days ≈ 34 trades/year on
12 symbols at this selectivity/cap. At that rate **200 forward trades
takes ~5.9 years**. Stage B is therefore a slow proof journal, not a
quick unlock. Frequency mechanisms (shorter channel, 1h bars, wider
universe) are separate PDCA hypotheses with their own K and Stage A;
they do not shorten this journal retroactively. Meanwhile revenue
path = tools/education, never unproven signals.
