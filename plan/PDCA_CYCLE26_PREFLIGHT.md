# PDCA Cycle 26 Preflight — v17 parallel shadow forward journal (non-K)
2026-12-19 00:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline.

## CHECK
Journal 208 verdicts (206 STAND ASIDE, 2 TACTICAL GO). Paper $100 equity
$97.78 (2 closed stops, -$2.22, 0 open). Stage B v11 0/200 closed, 0 open,
gate NOT passed, paper only. K=37 spent (v17 was K=35, cycle 21).
Something better? YES — instead of another exit-economics K spend on the
same mined tail (exit-speed family falsified cycles 20/21, selection 5x,
cap/universe/sizing falsified), start the forward clock on the one variant
that already earned it: v17 long30/short60 was REJECTED 6/7 only on
E +0.389 < +0.4046, a diff cycle 22 measured as 0.03x SE (noise), with
total/year +21% and E/SE 1.21 vs 1.01. Owner decision on switching Stage B
to v17 is still queued and is HIS, not this cycle's. A parallel SHADOW
journal collects untouched forward v17 data from today without touching,
replacing, or diluting the frozen v11 Stage B test — if the owner later
approves v17, months of pre-registered forward data already exist instead
of starting at zero; if he never does, shadow data still answers the
question honestly. Waiting idle is the only strictly dominated option.

## PLAN (one step, non-K, no new hypothesis, no rule tuning)
v17 rules are already frozen (cycle 21 preflight, K=35 counted then):
v11 identical except opposite-channel exit long=30 bars / short=60 bars.
This cycle only builds its forward runner:
1. `journal/turtle_v17_shadow.py` = copy of `journal/turtle_v11_paper.py`
   with ONLY: exit channel by direction {long:30, short:60}, separate
   state `turtle_v17_shadow_state.json`, separate journal
   `turtle_v17_shadow.jsonl`, SHADOW labelling, owner alerts suppressed
   (journal + STATUS line only — shadow is not the champion, no noise).
   Everything else byte-identical semantics: 12 syms, 120-bar breakout,
   entry next-bar open, ATR20, stop 2N, adverse-first, gap-through,
   TIME45D, cap 2/1-per-direction, weights long 0.5/short 1.0, pod
   halve@15/disable@25, friction 16.5bps + OKX funding at exit,
   cap-skipped shadow-consumption (cycle 14), cycle-25 journal records.
2. Verify: diff vs v11 runner shows only intended lines; py_compile;
   synthetic-bar unit check that long exits on 30-bar channel where v11
   (60) would not, and short still uses 60; v11 runner+state hashes
   unchanged; one live run (OKX fetch) + idempotent rerun (no duplicate
   signal records for same candle).
3. Cadence: shadow runner runs at each PDCA cycle (~2h < 4h bar, entry
   lag journalled as in v11); missed bars journalled, never backfilled.
   Note added to PDCA_LOOP.md so future cycles run it. v11 Stage B runner
   and its 15m cadence are NOT modified.
Gate: shadow adoption still requires owner decision + frozen Stage B gates
(>=200 untouched trades, E>=+0.15R, DSR>=0.65 at true K, PF>=1.3,
payoff>=4x) with total/year co-primary (cycle 22). Shadow data alone
adopts nothing. Paper only, no live money, no signal selling.
