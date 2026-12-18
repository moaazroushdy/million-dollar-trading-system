# PDCA Cycle 15 — Preflight (frozen before execution, 2026-12-18 02:54 EET)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.

## CHECK (this cycle)
- `journal/signals.jsonl`: 49 verdicts — 48 STAND ASIDE, 1 TACTICAL GO
  (ETH SHORT, candle close 2026-12-18T00:00Z, entry zone 1438.03-1440.89,
  stop 1457.09, TP2 1406.42, RR 1.87; MaFin engine, paper/unproven,
  alerting is the 15m signal cron's job, not duplicated here).
- Stage B v11 forward paper: 0 open / 0 closed / 0.0 pod-R, gate
  distance 0/200, last runner run 2026-12-18T00:43Z, shadow 0.
  No blocker. Gate verdict unchanged: NOT passed, paper only.
- Something better to do? YES — Cycles 13/14 closed parity defects;
  the pre-listed K=31 candidate (B) from the v12 report is still
  untested: 60/30 agreement as a selection filter on Channel A
  (instead of v12's independent B pod, which diluted: B -1.84/127).

## PLAN (ONE hypothesis, K=31, frozen now)
- v13 = v11 byte-identical (12 symbols, 746d bundles, 4h Donchian
  120/60, next-open fill, ATR20 Wilder, 2N stop, adverse-first,
  gap-through, 45d time stop, cap max2/1-per-direction/1-symbol,
  long w=0.5 / short w=1.0 pod-R, pod halve DD>=15 / disable >=25,
  costs 1.5x friction + funding) PLUS one selection filter below.
- Filter definition (non-trivial form, stated before run): a naive
  "close beyond 60-bar channel" test is implied by breaking the
  120-bar channel, so agreement means B-STATE agreement. Generate
  Channel B candidates per symbol exactly as v12 (60 breakout close,
  30 opposite-channel exit, 2N stop, 45d, consumed until exit+1).
  An A candidate passes iff a B candidate exists on the same symbol,
  same direction, with B signal_time <= A signal_time < B exit_time
  (signal_time = entry_time - 4h). Filtered-out A candidates still
  consume the A scan until their hypothetical exit (Cycle 14
  consumption semantics preserved); filter applies before portfolio
  cap. No other change. No parameter grid.
- Mechanism claim: A breakouts that the faster 60/30 system has
  already abandoned (stopped out / 30-channel exit) are late/chop
  entries; requiring live B agreement should cut long bleed and
  chop stops without v12's dilution/contagion. Stated risk: v8-v10
  selection family all degraded the base; B-state may be redundant
  (like v9 regime gate) and only shrink the sample.
- Internal validity check (abort if failed): unfiltered A replay in
  the same script must reproduce v11 exactly (457 candidates,
  69 fills, E +0.431 pod-R at 1.5x) before v13 numbers are read.
- Decision rule (frozen): v13 becomes champion candidate only if
  ALL of E >= v11 E, PF >= 1.3, payoff >= 4x, top-3 removal E
  better than v11, maxDD <= v11. Otherwise REJECTED, v11 remains
  champion. Either way Stage B v11 journal continues untouched —
  no mid-flight replacement/restart without owner order; a winning
  v13 would need its own Stage B decision.
- Frozen gate unchanged: >=200 filled, E>=+0.15 pod-R, DSR>=0.65
  at true K=31, PF>=1.3, payoff>=4x, no cell <-5 pod-R, top-3
  removal E>0, max single loss <=1% equity. Mined window =
  kill/validation only. Paper only, no live money, no selling.
