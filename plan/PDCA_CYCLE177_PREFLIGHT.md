# PDCA Cycle 177 Preflight — frozen before DO (2027-01-02 ~06:54 EET)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K operational hardening, K=48. Paper only, edge NOT proven.

## CHECK first (MaFin-original)
- signals.jsonl 2602 lines, last close 04:45Z, equity $96.68 3 closed 0 open.
- Turtle v17 background: closed 2/200, open 1 AVAX SHORT, cum -1.5425 pod-R.
- Is there something better for original MaFin? No new candidate/gate
  evidence; K49 parked (feed switch, owner). Best step = close the last
  crash class in CHECK readers.

## Hypothesis / defect (proven by probe before patch)
Cycles 172-176 made truncated lines counted skips, and equity_tracker +
run_pdca_15m also count non-dict JSON as bad. The other 10 parse_signals
copies + check_status inline reader still append non-dict JSON (42, "x",
[1]) with bad=0; first r.get() downstream raises AttributeError and the
whole CHECK step crashes. Probe 2027-01-02: gap_ledger/k40/candidate_funnel
all crash on that input.

## Frozen change
In each affected reader only: parsed value must be dict, else bad+=1
(same ALERT surface). No strategy/feed/gate/epoch/K change. Dict-row
semantics byte-identical.

## Gate
- Probe: mixed input -> rows=[dict], bad=3 in every patched reader.
- Each module --selftest PASS where present; py_compile clean.
- Full CHECK suite 15/15, alerts 0, signals md5 invariant during suite
  (15m runner may append between runs — compare within suite window).
- Reject/revert if any selftest or suite step fails.
