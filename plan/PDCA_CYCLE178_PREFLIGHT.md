# PDCA Cycle 178 Preflight — 2027-01-02 ~08:54 EET
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Paper only. Non-K operational, K=48. Frozen before testing.

## CHECK (MaFin-original first)
- 2618 verdicts (2542 STAND ASIDE / 48 WAIT / 3 TACTICAL GO / 25 FAILURE),
  equity $96.68, 3 closed 0 open. K40 BULL 0/200, K46 blocked 14/200
  E+0.0031R, K48 unlocked 1. Suite 15/15 ALL_GREEN alerts 0, 25.54s.
- Turtle v17 background (one line): closed 2/200, open 1 AVAX SHORT
  @5.413 unreal +0.3153 pod-R, cum -1.5425 pod-R.
- Better step for original? No new gate evidence; K49 parked (owner feed
  decision). Remaining unhardened CHECK reader: v17_proximity history.

## Hypothesis (mechanism)
v17_proximity.main() reads v17_proximity_history.jsonl via bare
[json.loads(x) ...] — the only CHECK-suite jsonl reader cycles 172-177
missed (they covered signals.jsonl). A truncated tail line (kill
mid-append, same failure class) raises JSONDecodeError and kills the
step; non-dict / key-missing rows crash merge_history r["symbol"].
Fix: parse_history(text) -> (rows, bad): unparsable, non-dict, or
missing symbol/last_bar counted as bad, ALERT when bad>0,
unparsable_lines in V17_PROXIMITY.json history doc. Valid-row semantics
unchanged; append slice uses valid existing count.

## Gate (frozen)
Probe proves crash pre-patch on mixed input; post-patch rows=1 bad=4
(truncated + 42 + "x" + missing-keys); selftest PASS incl. new case;
suite 15/15 ALL_GREEN alerts 0; signals.jsonl md5 invariant; live
history bad=0. No strategy/feed/gate/epoch change, K stays 48.
Reject if any valid-row output changes.
