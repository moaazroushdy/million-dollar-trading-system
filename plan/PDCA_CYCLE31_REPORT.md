# PDCA Cycle 31 — Journal integrity audit (non-K, K=37)
2026-12-19 10:54 EET. Skills: btc-trading-masters + quant-strategy-audit +
thinking-project-pipeline. Frozen first: `PDCA_CYCLE31_PREFLIGHT.md`.
Evidence: `PDCA_CYCLE31_RESULTS.json` (= journal/JOURNAL_INTEGRITY.json).

## CHECK
v17 shadow 0/0/0 parity OK; check_status 277 verdicts (270 STAND ASIDE,
2 TACTICAL GO pre-schema, 5 WAIT), alerts none, equity $97.78 (-$2.22,
2 closed, 0 open), Stage B v11 0/200 gate NOT passed. Timing n=2
unchanged. WAIT counterfactual moved: 2/5 cf trades closed BE-after-TP1
(R +0.338 episode-first, +0.334), 3 open provisional; closed sum
+0.672R per-signal / +0.338R per-episode-first. In this ONE ETH LONG
episode the pivot gate has so far cost, not saved — n=1 episode, 3 exits
open, 3/5 pre-fix-bug era: NOT evidence to move 0.25 ATR. Something
better? YES — every CHECK tool trusts signals.jsonl; nothing audited
the journal itself, and BTC/ETH counts differed (142 vs 135).

## DO
`journal/journal_integrity.py` (read-only, input md5s unchanged,
synthetic fixture fired exactly DUPLICATES/LOW_COVERAGE/NEGATIVE_LAG/
CONSISTENCY). First reading, 2026-12-17T18:15Z→2026-12-19T08:30Z:
- Coverage: BTC 142/154 slots = 92.21%, ETH 135/154 = 87.66%
  (alerts: both <95%). Last 24h still BTC 90.7% / ETH 85.6%.
- Missing anatomy: 7 slots missing on BOTH symbols (whole run missed),
  5 BTC-only, 12 ETH-only — the ETH leg (run second) fails >2x BTC.
- Lag ts-candle_close: median 3.51m, p95 16.19m (alert >10m), max
  23.43m. By day: 12-17 median 2.62m, 12-18 median 15.21m (systematic
  ~15m shift all day), 12-19 median 2.28m — lag regime changed, cause
  unproven (cron dispatch vs runner duration).
- Clean: 0 duplicates, 0 consistency violations, 0 off-boundary,
  0 out-of-order, 0 negative lag. Timing-schema rows 152/277.
Verdict: ~1 in 10 ETH candle closes never got a verdict; a GO in a
missing slot is invisible to every downstream tool. Data-collection
reliability, not strategy, is the current weakest link.

## ACT
Adopted; PDCA_LOOP CHECK runs it after wait_counterfactual.py.
K=37, v11 champion, Stage B 0/200, paper only, no live money, no
signal selling. Lesson -> GEMINI_STUDIO_INSTRUCTIONS v3.0.
Next: root-cause the missing slots / ETH-leg failures + 12-18 lag
regime in the 15m runner (non-K); owner v17 decision still queued.
