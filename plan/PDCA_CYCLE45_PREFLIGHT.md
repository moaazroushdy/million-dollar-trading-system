# PDCA Cycle 45 Preflight — K40 frozen spec + bull-cell ledger wiring
Frozen before testing: 2026-12-20 12:57 EET. K unchanged (45; K40 already
counted in the 2026-12-20 refocus screen). Non-K tooling cycle.
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.

## CHECK (MaFin original first)
- 487 verdicts (475 STAND ASIDE / 2 TACTICAL GO / 10 WAIT), equity $97.78
  (-$2.22, 2 closed both non-bull SHORT stops, 0 open), alerts [].
- Regime x verdict: BULL_TREND 115 verdicts, 0 GO, 5 timing-blocked WAIT;
  the only 2 GO trades ever taken were BEAR/SIDEWAYS shorts — exactly the
  cells Phase 2 said lose. K40 cell has zero forward trades so far.
- Integrity post-fix 100%/100%, lag p95 3.44m; legacy alert clears 12:45Z.
- Turtle v17 (background, one line): 0 open / 0 closed, Stage B 0/200.
- Something better? YES — refocus next step is explicit: K40 survivor
  hypothesis has no frozen forward spec and no cell ledger; scoring new
  rows without freezing epoch/unit/gate first would mine them.

## PLAN (one step)
1. Write plan/MAFIN_K40_FROZEN_SPEC.md (epoch 2026-12-20T11:00Z, candidate
   = post-timing-gate GO/TACTICAL GO, cell = BULL_TREND, episode-first
   unit, frozen gate + early-kill rule) BEFORE any forward row exists.
2. journal/k40_bull_cell.py: read-only ledger deriving in-cell vs
   counterfactual aggregates from signals.jsonl, outcomes via
   equity_tracker.simulate unchanged; --selftest synthetic exact cases
   (classification, epoch exclusion, episode chaining, PF/E maths);
   outputs journal/K40_BULL_CELL.json + K40_BULL_CELL_AR.md, one-line
   stdout summary.
3. Wire into run_pdca_15m.py after equity tracker (failure-isolated,
   stdout verbatim) and into PDCA_LOOP CHECK order.
Acceptance: selftest exact; live run pre-spec counts match independent
count (2 GO pre-spec, 0 forward candidates); signals/equity/v17 md5
invariant; runner syntax compiles with venv python. No alert/gate/
equity behaviour change. Paper only, edge NOT proven.
