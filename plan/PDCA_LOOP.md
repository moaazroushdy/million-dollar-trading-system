# PDCA Continuous Loop — MaFin / Million-Dollar System (owner order 2026-12-17)

## PRIORITY — owner decision 2026-12-20 12:15 EET (MaFin original FIRST)
Original MaFin (moaazeng/ai_forecast) is the primary system to improve.
Turtle v17 is a BACKGROUND paper tracker only: one-line reporting, never
the headline. Every number in every report is labelled by system
(MaFin original vs Turtle v17). Improvement programme + K40-K45 screen:
plan/MAFIN_REFOCUS_2026-12-20.md. K=45. Gates unchanged, paper only.


Owner: "تفضل شغال على طول، تحدث النظام وتشغل البرنامج كل نهاية شمعة ربع ساعة،
ولو فيه دخلة تبعتلي، وتطور النظام باستمرار لحد ما يبقى نظام ناجح جدًا على
GitHub، مش عايز توقف خالص" + "استخدم PDCA".

## The loop
- **PLAN** (daily): one written hypothesis max, mechanism + frozen gate + K+1
  logged BEFORE testing. No parameter grids, no mid-test tuning.
- **DO** (every 15m candle close): run MaFin signal engine BTC/ETH on fresh
  OKX candles (Binance geo-blocked from VM), journal every verdict to
  `journal/signals.jsonl` (timestamp, regime, verdict, plan levels).
  Entry candidate (GO/TACTICAL GO) = immediate alert to owner in chat,
  labelled PAPER / UNPROVEN until Stage B gate passes.
- **CHECK** (daily): score journal vs subsequent candles (forward paper
  outcomes), update E[R]/PF/win% running stats, compare vs frozen gates
  (>=200 trades, E>=+0.15R, DSR>=0.65 true K, PF>=1.3, payoff>=4x).
  Publish numbers win or lose to GitHub repo.
- **ACT** (daily, only on evidence): adopt/reject hypothesis, one mechanism
  change per cycle, update skills + GEMINI_STUDIO_INSTRUCTIONS changelog,
  push repo. Two frozen failures = kill/pivot to tools/education.

## Paper $100 equity tracker (owner order 2026-12-18)
- Start $100 paper, risk 1% of realized balance per GO trade, notional =
  risk / stop-distance (cap 3x). Exit 50% TP1 -> stop to breakeven -> TP2.
  Costs 0.07%/side estimate, funding not modeled. Entry fills at zone
  midpoint on first 1m candle intersecting zone, valid 24h.
- `journal/equity_tracker.py` runs at end of every 15m DO run; state in
  `journal/equity_100.json`, Arabic report `journal/EQUITY_100_AR.md`.
- Any `ALERT_EQUITY_CLOSED` line = report to owner immediately in Arabic:
  trade result $, R, balance now, cumulative P/L from $100. PAPER/UNPROVEN.
- GO alerts must include: balance before, risk $, notional $, leverage x.

## Non-negotiables
- Paper only. No live money, no signal selling, until Stage B forward
  >=200 untouched trades passes gates.
- Zero lookahead. Costs 1.5x friction + funding + gap in every score.
- WhatsApp: external WhatsApp send unavailable from this chat (verified
  2026-12-15); alerts deliver in this chat for owner to forward, until a
  working WhatsApp route is verified — never claim sent otherwise.
- Cadence honesty: 15m cron dispatched approx. quarter-hour, may run a few
  minutes early/late; candle-close alignment approximate, journal records
  actual candle timestamp used.

## Owner override 2026-12-17 20:17 EET
Bull Pod v1+v2 both failed frozen. Owner explicitly broke the two-failure
kill/pivot rule: "أيوه أكسر قاعدة الفشلين وكمل PDCA بميكانيزم جديد كليًا".
PDCA continues with a genuinely new mechanism (not Jayce-zone tweaks).
Gates unchanged. Paper only until Stage B passes. No signal selling.

## Timing-first review (owner order 2026-12-18)
Timing is metric #1. Every CHECK cycle measures MAE/MFE (R), time to target/stop, entry delay (bars), pivot clearance (ATR), stop distance (ATR buckets), stop-first-then-target rate — before E[R]/PF. Livermore pivot gate >=0.25 ATR applied to GO candidates (paper hypothesis, K declared). Journal must carry timing fields per skills/entry-timing-masters.

## v17 shadow forward journal (cycle 26, 2026-12-19)
- `journal/turtle_v17_shadow.py` runs at EVERY PDCA cycle (before CHECK
  scoring): v17 long30/short60 frozen rules, separate state/journal,
  alerts suppressed (journal only). It does NOT replace v11 Stage B and
  adopts nothing; owner v17 decision + frozen gates still required.
  Report shadow closed/open count in CHECK; missed bars are journalled
  by the runner, never backfilled.

## Automated CHECK (cycle 27, 2026-12-19)
- Run `journal/check_status.py` at every PDCA cycle CHECK (after the
  v17 shadow): verdict counts, equity, gate distance, staleness,
  v11/shadow bar parity, GO timing completeness -> CHECK_STATUS.json
  + CHECK_STATUS_AR.md. Any alert line = investigate before PLAN.

## Timing outcomes (cycle 29, 2026-12-19)
- Run `journal/timing_outcomes.py` at every PDCA cycle CHECK (after
  check_status.py): MAE/MFE (R), entry delay, time to exit, stop-first-
  then-target for every CLOSED paper GO trade -> TIMING_OUTCOMES.json/AR.md.
  Read-only vs signals/equity; 24h window incomplete = provisional, labelled.

## WAIT counterfactual ledger (cycle 30, 2026-12-19)
- Run `journal/wait_counterfactual.py` at every PDCA cycle CHECK (after
  timing_outcomes.py): every WAIT (gate-blocked) candidate simulated via
  equity_tracker unchanged, per-signal + per-episode (4h cluster) R sums
  -> WAIT_COUNTERFACTUAL.json/AR.md. Prices the pivot gate; changes no
  threshold. Provisional while cf trades open; one episode != evidence.

## Journal integrity (cycle 31, 2026-12-19)
- Run `journal/journal_integrity.py` at every PDCA cycle CHECK (after
  wait_counterfactual.py): 15m slot coverage per symbol, duplicates,
  registration lag, consistency -> JOURNAL_INTEGRITY.json/AR.md.
  First reading: BTC 92.21% / ETH 87.66% coverage, lag p95 16.19m —
  missing slots are invisible GO candidates; any alert = investigate
  the 15m runner before PLAN. Read-only, non-K.

## 15m runner catch-up (cycle 32, 2026-12-19)
- Root cause of missing slots: bundles built BTC-then-ETH sequentially,
  forming candle dropped at fetch time; a build straddling a 15m
  boundary gave BTC the previous slot and ETH the new one, and the
  jumped-over slots were permanently skipped (last-candle-only).
- `run_pdca_15m.py` now processes every unjournaled slot among the
  bundle's last 4 closed candles (oldest first, end_time pinned,
  engine slices <= end_time = zero lookahead), rows labelled
  `backfilled` + `registration_lag_min`; backfilled GO = delayed
  alert, no screenshot. Slots older than 1h stay missing/visible.
  Judge coverage on new slots only; historical gaps are not rewritten.

## Boundary alignment (cycle 33, 2026-12-19)
- Post-cycle-32 new slots: coverage 7/7 both symbols, 0 backfilled,
  BUT registration lag 15.04-16.08m on every row: dispatch ~1m before
  the boundary + forming candle dropped at fetch = verdict always one
  candle stale. `run_pdca_15m.py` now sleeps until boundary+15s when
  dispatched within 240s before a boundary (`align_wait_seconds`,
  printed every run, `PDCA_NO_ALIGN=1` opt-out). Judge live by
  new-slot lag median <5m with coverage staying 100%.

## Integrity window split (cycle 34, 2026-12-19)
- journal_integrity.py reports all-history AND last-24h (anchor=max
  candle_close) coverage/lag; `current_alerts` = 24h alerts +
  duplicates/negative-lag/consistency. Judge runner health by
  current_alerts; historical red stays visible, never deleted.
  Alignment live-verified cycle 34: post-13:00Z lag median ~1.9m.

## v17 PRIMARY Stage B (cycle 35, owner decision 2026-12-19 18:21 EET)
Owner decided v17. Primary runner journal/turtle_v17_paper.py (alerts
ON) runs FIRST in every 15m DO run and every PDCA cycle CHECK.
v11 archived comparison (preserved, do not run as primary, never
rewrite). Shadow runner superseded, do not run. check_status reports
stage_b_primary=v17. K=39 after K38/K39 rejections (cycle 35).
Backtest-positive != edge-proven; forward 0/200 decides. Paper only.

## v17 proximity gauge (cycle 36, 2026-12-19)
- Run `journal/v17_proximity.py` at every PDCA cycle CHECK (after
  journal_integrity.py): per-symbol distance (ATR + %) from last closed
  4H close to next-bar 120-bar entry channel, ranked nearest first ->
  V17_PROXIMITY.json/AR.md. NEAR <=1 ATR display only, never a signal.
  First reading: LTC LONG 1.37 ATR nearest, rest >=3.7 ATR.

## v17 in 15m runner (cycle 37, 2026-12-19)
- Cycle 35 documented "v17 first in every 15m DO run" but it was never
  wired; v17 ran hourly only. run_pdca_15m.py now aligns to the 15m
  boundary, runs journal/turtle_v17_paper.py FIRST (stdout verbatim,
  V17_FAILURE isolated, never blocks engine), then the signal engine.
  Stage B entry/exit alert latency <=15m. Cron interpreter must be
  ai-forecast-audit/venv/bin/python (system python3 lacks httpx).

## v17 alert selftest (cycle 38, 2026-12-19)
- journal/v17_alert_selftest.py exercises ENTRY/cap-shadow/idempotent/
  STOP-exit branches on synthetic bars in a temp dir (16/16 PASS,
  real state/journal md5-invariant). Re-run after ANY runner edit;
  first real entry must not be the first execution of that code path.
  LTC LONG first NEAR reading this cycle: 0.679 ATR.

## Archived-runner false alert killed (cycle 39, 2026-12-20)
- check_status.py staleness (>300m) alert now applies ONLY to
  v17_primary. v11_archived never runs again (cycle 35), so its age
  grows forever; alerting on it was a permanent false alarm masking
  real ones (first fired cycle 39 at 402.5m). v11 missing/unparsable
  state still alerts (archived data loss); age still reported.
  Synthetic 3/3 PASS, live alerts []. Non-K, K=39.

## Stale-open visibility (cycle 40, 2026-12-20)
- equity_tracker.simulate() has NO time exit: an OPEN trade stays OPEN
  until stop/TP2, provisional never settles, and each rebuild fetches 1m
  candles signal->now (unbounded window). wait_counterfactual rows now
  carry stale_open (OPEN/PENDING_ENTRY age>24h, entry-validity horizon)
  + aggregate cf_stale_open; check_status reports
  equity_stale_open_gt24h. Display only, NO alert (permanent-false-alarm
  lesson cycle 39), no rule change. A time-stop exit = new K hypothesis
  (rebuild would rewrite history), decide on counted stale evidence.
  First watch: 2 WAIT cf opens aged 22.4/22.2h at cycle 40, crossing
  24h ~2026-12-20 02:30-03:00Z if still open.

## Post-fix integrity slice (cycle 41, 2026-12-20)
- journal_integrity.py reports `post_fix`: last-24h window intersected
  with close > 2026-12-19T13:00Z (alignment fix, cycle 34) — coverage +
  lag median/p95/max, legacy_high_lag_rows_in_24h, and
  lag_alert_clears_after_utc (last legacy close + 24h). Display only;
  alerts/current_alerts unchanged. First reading: post-fix coverage
  100%/100% (55/55 both), lag median 1.92m p95 3.44m, 51 legacy rows,
  LAG_P95_24H exits window after 2026-12-20T12:45Z. Judge runner health
  by post_fix until then; a post-fix p95 >10m would be a real regression.

## Proximity history ledger (cycle 42, 2026-12-20)
- v17_proximity.py appends one row per symbol per NEW closed 4H bar to
  journal/v17_proximity_history.jsonl (dedup symbol+last_bar, idempotent
  re-run appends 0; forming fields never recorded). V17_PROXIMITY.json
  `history`: rows/bars_covered/near_rows/near_episodes (consecutive 4H
  NEAR runs per symbol+side)/min_nearest_atr. NEAR denominator for
  Stage B pacing; display only, no alert/threshold change. No backfill:
  LTC cycle 38-41 NEAR episode (0.679->0.521 ATR, expired no entry,
  1.774 ATR at 00:00Z bar) is pre-ledger, noted not reconstructed.

## Integrity regression on alert surface (cycle 43, 2026-12-20)
- CHECK order: v17 -> journal_integrity -> check_status ->
  timing_outcomes -> wait_counterfactual -> v17_proximity.
- check_status.py reads JOURNAL_INTEGRITY.json post_fix slice and
  alerts (all self-clearing): file missing/incomplete, generated
  >180m ago, post-fix min coverage <100%, post-fix lag p95 >10m.
  Legacy integrity alerts are NOT forwarded (cycle 39/41 lesson).
  `integrity_post_fix` summary in CHECK_STATUS.json/AR.md.

## Stage B pacing (cycle 44, 2026-12-20)
- Run `journal/stage_b_pacing.py` at every PDCA cycle CHECK (after
  v17_proximity): elapsed since adoption (2026-12-19T16:21Z), expected
  fills lambda at Stage A rate (87/746d = 42.6/yr), Poisson
  P(fills<=actual, fills=closed+open, shadow excluded), milestone
  dates 30/50/100/200 + gate ETA at Stage A rate -> STAGE_B_PACING
  .json/AR.md. Verdict display only (lambda<5 TOO_EARLY_TO_JUDGE,
  else p<=0.05 BEHIND / p>=0.95 AHEAD / ON_PACE), no alert.
  First reading: elapsed 0.692d, lambda 0.081, P(0)=92.25% — silence
  is normal; 200 ETA 2031-08-30 at Stage A rate (projection, not
  promise). Observed rate null until >=30d and >0 closed.

## K40 frozen forward ledger (cycle 45, MaFin original FIRST)
- Spec: plan/MAFIN_K40_FROZEN_SPEC.md (frozen 2026-12-20 12:57 EET,
  epoch candle_close >= 2026-12-20T11:00Z, K=45). Candidate =
  post-timing-gate GO/TACTICAL GO; BULL_TREND = in-cell, other regimes
  counterfactual; episode-first unit (4h chain); gate >=200 closed
  in-cell episodes + E>=+0.15R + PF>=1.3 + DSR>=0.65 true K after
  1.5x costs+funding+gap; early-kill at 50 closed with E<-0.15R repriced.
- Run `journal/k40_bull_cell.py` at every PDCA cycle CHECK (after
  stage_b_pacing) and in every 15m DO run after equity tracker
  (failure-isolated). Read-only vs signals/equity/v17; monitoring only,
  no alert/gate/equity change, no adoption before gate + owner decision.
- First reading: forward candidates 0, bull closed 0/200, pre-spec
  candidates 2 (both non-bull SHORT stops, excluded), blocked 10.

## K46 pivot-gate shadow ledger (cycle 46, MaFin original)
- Spec: plan/MAFIN_K46_FROZEN_SPEC.md (frozen 2026-12-20 14:57 EET,
  epoch candle_close >= 2026-12-20T13:00:00Z, K=46). Blocked arm =
  WAIT + verdict_original GO/TACTICAL GO + TIMING_PIVOT_FAIL scored
  counterfactually; passed arm = post-gate GO beside it; episode-first
  unit (4h chain); gate >=200 closed blocked episodes + E>=+0.15R +
  PF>=1.3 + DSR>=0.65 true K after 1.5x costs+funding+gap; early-kill
  at 50 closed with E<-0.15R repriced. Gate change would force new
  K40 epoch too (post-gate candidate definition).
- Run `journal/k46_pivot_shadow.py` at every PDCA cycle CHECK (after
  k40_bull_cell). Read-only vs signals/equity/v17; monitoring only,
  no alert/gate/equity change, no adoption before gate + owner decision.
- First reading: forward blocked 0/200, passed 0, pre-spec blocked 10
  excluded, pre-spec passed 2. Supply truth: 12 directional candidates
  /503 verdicts, pivot blocked 10/10 schema-era.

## Candidate funnel ledger (cycle 47, MaFin original, non-K)
- Run `journal/candidate_funnel.py` at every PDCA cycle CHECK (after
  k46_pivot_shadow): per-regime candidates_evaluated zero/pos, vetoes,
  binding constraints, candidate sources/sides, jayce_bias, gemini_mode,
  KER shares -> CANDIDATE_FUNNEL.json/AR.md. Read-only diagnostic.
- First reading: candidate generation inverted vs profitable cell —
  BULL_TREND candidates>0 only 10/124 (8.1%), BEAR 2/67, SIDEWAYS
  128/171 (74.9%, squeeze_brk). Jayce bias bearish 519/519, raw 1H+4H
  bearish 521/521 files; pro_jayce_long needs bullish/neutral or
  KER>=0.45 (bull median KER 0.307). HTF-bearish may be genuine (BTC
  flat over journal) — K47 candidate: HTF bias recompute audit, frozen
  spec before scoring. No gate change; K=46.

## K47 Jayce bias audit (cycle 48, MaFin original, K=47)
- Spec plan/MAFIN_K47_FROZEN_SPEC.md. journal/k47_jayce_bias_audit.py
  recomputes BASE/1H/4H biases from journalled candles (sample every
  24th file + latest): 25 sampled, 0 mismatches = genuine slow
  BOS/CHOCH structure, not stale computation. Flip distance BTC BASE
  +13.3% / 1H +18.7% / 4H +34.2%; ETH HTF +20.3%/+12.6%; window-start
  drop 1/3/7d flips nothing. Bias gate is a weeks-slow veto behind
  K40 supply starvation; redesign only via K48 frozen shadow spec
  (candidate-population change resets K40/K46 epochs — state cost).
  Re-run audit when a bias flips or weekly, not every cycle.

## K48 BASE-only bias shadow (cycle 49, MaFin original, K=48)
- Spec: plan/MAFIN_K48_FROZEN_SPEC.md (frozen 2026-12-20 20:54 EET,
  epoch candle_close >= 2026-12-20T19:00:00Z, K=48). Exact primary
  branch gate evaluated consensus-bias vs BASE-only bias, other
  journalled inputs identical; unlocked/locked-out episode-first
  (4h chain). Eligibility only — no candidate/R claimed.
- Run `journal/k48_bias_shadow.py` at every PDCA cycle CHECK (after
  candidate_funnel). Read-only vs signals/equity/v17; monitoring only,
  no alert/gate/equity change, no adoption before gate + owner decision.
- Review at 14d post-epoch or 20 unlocked episodes; propose K49 only
  if unlocked BULL_TREND LONG episodes >=5; kill if 0 unlocked at 14d.
- First reading: forward 0, pre-epoch excluded 551, unlocked 0.

## Payoff-template audit (cycle 50, MaFin original, non-K)
- Run `journal/payoff_template_audit.py` at every PDCA cycle CHECK
  (after k48_bias_shadow): rr_tp2 unique values / per-cell stdev /
  thresholds over directional verdicts -> PAYOFF_TEMPLATE_AUDIT.json/AR.md.
- Finding: rr_tp2 is a geometry template (TP2 floored entry+/-1.65risk
  in portfolio_optimizer.py:225,228), 4 unique values in 14 trades;
  payoff gate on rr_tp2 REJECTED (RR>=1.7 kills the K40 bull longs).
  Future payoff mechanism = varying geometry only, new frozen K spec.

## Supply pacing (cycle 51, MaFin original, non-K)
- Run `journal/supply_pacing.py` at every PDCA cycle CHECK (after
  payoff_template_audit): directional episodes by regime (GO + blocked
  WAIT, 4h chain), bull passed vs blocked, ETA 50/200 at Phase-2 rate
  (37/746d) and journal rate, universe multiplier. Display only.
- First reading: 8 episodes/3.188d, sole BULL episode timing-blocked,
  bull passed-gate 0 all-history; ETA200 11.04y Phase-2 / 1.75y journal
  (n=1 blocked). Accelerant (universe/step) = new K + epoch reset,
  owner decision, not taken.

## Derivatives data audit (cycle 52, MaFin original, non-K)
- Run `journal/derivatives_data_audit.py` weekly at CHECK (after
  supply_pacing): OKX public OI/long-short/taker (rubik period=5m;
  15m unsupported), orderbook, liquidations (nested details[]), basis
  from bundle spot vs futures -> DERIVATIVES_DATA_AUDIT.json/AR.md.
- First reading: 6/6 AVAILABLE BTC+ETH; basis real mean |rate| ~0.05%
  vs synthetic zero in bundle today. Wiring feeds into engine changes
  candidate population = new K + K40/K46/K48 epoch reset, owner call.

## Pivot-margin audit (cycle 53, MaFin original, non-K)
- Run `journal/pivot_margin_audit.py` at every PDCA cycle CHECK (after
  supply_pacing): episode-first WAIT margin to +0.25 ATR gate,
  near/mid/far buckets, threshold sensitivity -> PIVOT_MARGIN_AUDIT
  .json/AR.md. Display only, no threshold change.
- First reading: 6 true-definition episodes, near 1 (16.7%), median
  margin 2.5823 ATR, sensitivity flat to -2 => BINARY_VETO. K46 gate
  redesign, if ever, is a definition question, not threshold tuning.

## GO timing false-alert fix (cycle 54, 2026-12-21)
- First schema-era GO passed the pivot gate (ETH SHORT BEAR
  2026-12-21T03:00Z, clearance +0.4075 ATR, paper OPEN fill 1499.97,
  risk $0.9778, 0.864x). check_status false-alerted missing timing:
  TIMING_FIELDS required entry_delay_bars, an outcome field journalled
  null at signal time. Fixed to signal-time fields only
  (pivot_clearance_atr, stop_atr); synthetic 3/3, live alerts [],
  md5 invariant. K=48, no gate/epoch change. GEMINI v5.3.

## Payoff-audit verdict guard (cycle 55, 2026-12-21)
- payoff_template_audit verdict flipped to QUEUE_K at n=19 because
  BEAR|SHORT rr varies (1.79..2.63), but thresholds 1.70/1.80/2.00
  each kill 4-5 of 5 BULL_TREND|LONG rows (rr 1.65 floor, only
  positive cell). Guard: QUEUE_K only when a killing threshold spares
  >=50% of bull longs; else RR_VARIES_BUT_THRESHOLDS_KILL_BULL_CELL_NO_K.
  Empty input = NO_DIRECTIONAL_DATA (was QUEUE_K bug). Selftest 6/6,
  live n=19 NO_K verdict, md5 invariant. K=48, no gate change.

## CHECK suite runner (cycle 56, 2026-12-21)
- Run `journal/check_runner.py` as the single CHECK entry point every
  PDCA cycle: frozen 14-step order v17 -> journal_integrity ->
  check_status -> timing -> wait_cf -> v17_proximity -> stage_b_pacing
  -> k40 -> k46 -> funnel -> k48 -> payoff -> supply -> pivot_margin
  (derivatives weekly excluded). Writes CHECK_SUITE.json/AR.md, exits
  nonzero on any step failure. Wrong-order manual run read integrity
  119.6m old; runner live integrity age 0.0m, 14/14 green, md5 invariant.

## CHECK runner primary fix (cycle 57, 2026-12-21)
- check_runner STEPS[0] was turtle_v17_shadow (superseded cycle 35);
  now turtle_v17_paper. Alert lines (🐢/ALERT) captured per step +
  suite alerts, printed verbatim — last_line alone buried ENTRY
  alerts printed before STATUS. Selftest 8/8, live 14/14 green,
  signals/equity/shadow md5 invariant. K=48.

## CHECK latency cache (cycle 58, 2026-12-21)
- Suite took 179s (cycle 57: 133s) with no step durations recorded:
  equity_tracker.fetch_1m re-paged overlapping OKX 1m history per
  row (wait_cf 21 + k40 11 + k46 12), growing toward the 300s
  per-step timeout. fetch_1m now caches the widest range per
  instrument in-process (subset=slice, expansion=union refetch;
  closed 1m history immutable, outputs identical — verified vs
  snapshot). check_runner records duration_s per step + total_s +
  slowest_step. Live: wait_cf ~84s -> 14.4s, suite 92.4s, 14/14
  green, signals/equity md5 invariant. K=48.

## Journal tail-gap alert (cycle 59, 2026-12-21)
- journal_integrity window_24h anchors at max candle_close present,
  so a dead 15m runner reads 100% coverage forever (live proof:
  due 14:45Z missing both symbols, current_alerts []). Tail block:
  due_close=floor15(now-12m grace), per-symbol missing_tail_slots +
  tail_lag_min, TAIL_GAP in current_alerts iff missing_tail>=2
  (1 = catch-up may be in flight). check_status forwards TAIL_GAP
  only. Selftest now-injected 0/1/2/5. K=48, no gate change.

## Suite alert forwarding (cycle 60, 2026-12-21)
- check_runner forwards JSON "alerts" from check_status ONLY
  (designated alert surface, cycle 43); its 🐢/ALERT line filter
  never matched check_status JSON, so suite read alerts=0/ALL_GREEN
  over 2 real integrity alerts. journal_integrity JSON alerts stay
  unforwarded (legacy pollution). Verdict GREEN_WITH_ALERTS when
  alerts present and no step failure; exit unchanged. Selftest
  12/12; live alerts=2 GREEN_WITH_ALERTS, md5 invariant. K=48.

## Actionable duplicates (cycle 61, 2026-12-21)
- Duplicate slot actionable only with >=2 non-FAILURE verdict rows
  (real double verdict); FAILURE+backfill = benign repair pair
  (BTC/ETH 2026-12-21T15:15Z). journal_integrity exposes
  duplicates_actionable/repair_pairs, current DUPLICATES_ACTIONABLE
  only; check_status forwards actionable>0. Live: actionable 0,
  repair 2, alerts unchanged (coverage 98.96%, lag p95 11.5m).
  Selftest PASS, md5 invariant. K=48, no gate change.

## K48 catch-up suffix fix (cycle 62, 2026-12-21)
- Catch-up signal files carry extra -HHMM slot suffix
  (signal_ETHUSDT_20261221-1433-1430.json); k48 sibling() regex
  rejected them, counting 9 real verdicts as missing_inputs
  (13 total; only 2 FAILURE + 2 degraded legitimately input-less).
- sibling() accepts optional -HHMM suffix; selftest 13/13.
  Live: missing 13->4, neither 186->195, both 8 / locked_out 1
  unchanged, unlocked 0, md5 invariant. K=48, no gate/epoch change.

## Degraded-schema classification (cycle 63, 2026-12-22)
- journal_integrity: FAILURE + DEGRADED_* WAIT rows are known degraded
  schemas (null direction/price/levels = abstain), counted as
  degraded_rows, not consistency violations. Unmarked WAIT missing
  levels and degraded-with-entry stay violations. Live: violations
  16->0, degraded 4, current_alerts = [LAG_P95_24H] only, md5 invariant.
  K=48, no gate/epoch change.

## Integrity rows-behind staleness (cycle 64, 2026-12-22)
- check_status read a 116.6m-old JOURNAL_INTEGRITY.json (775 rows vs
  791 live = 16 rows/2h uncovered) silently; age threshold 180m too
  loose. Now integrity_rows_behind exposed; alert if >8 rows (>1h)
  or negative. Fixture 16 alert / 8 silent / -1 alert; live behind 0,
  known coverage+lag alerts unchanged, md5 invariant. K=48.

## Lag clears-after simulation (cycle 65, 2026-12-22)
- lag_alert_clears_after_utc was computed only from pre-fix legacy
  high-lag rows, so the active post-fix p95 alert (11.5m, 11 rows
  >10m from 2026-12-21 incident) carried clears=null. Now: if
  post-fix p95 >10, simulate window sliding in 15m anchor steps
  (cadence continues, future lag = post-fix median, same p95
  formula); legacy-only value preserved; no alert = null.
  post_fix_high_lag_rows_in_24h exposed + forwarded by check_status.
  Fixture clears last+105m exact; live clears 2026-12-22T14:00Z.
  K=48, no gate/epoch change.

## Coverage clears-after (cycle 66, 2026-12-22)
- Coverage alert was count-only (98.96%, 1 missing/symbol) naming
  neither slot nor exit time — same defect class as cycle 65 lag.
  post_fix per-symbol missing_slot_closes +
  coverage_alert_clears_after_utc = max missing close +24h (window
  win_lo < close <= anchor), null at 100%. check_status forwards
  both, alert text carries clear time. Fixture exact; live missing
  2026-12-21T14:45Z both symbols, clears 2026-12-22T14:45Z.
  K=48, no gate/epoch change.

## Lag alert text (cycle 67, 2026-12-22)
- check_status lag alert carries post_fix_high_lag_rows_in_24h +
  lag_alert_clears_after_utc; bare "runner regression" removed —
  incident residue was misread as a live regression (cycles 65/66
  defect class). Fixture 2/2; live alerts=2, lag clears
  2026-12-22T14:00Z, md5 invariant. K=48, no gate change.

## v17 bars_held display clamp (cycle 68, 2026-12-22)
- First v17 Stage B entry (NEAR SHORT 2.095 @ 2026-12-22T08:00Z, stop
  2.2270, closed 0/200 open 1) exposed STATUS bars_held=-1: MTM used
  (last_closed - entry_time)//BAR, last closed = signal bar on entry
  bar. bars_held_display() clamps at 0; exit logic unchanged (entry
  bar bars_held=0 there). Selftest 17/17 incl. entry-bar check; live
  suite 14/14 alerts=2, bars_held=0, md5 invariant. K=48.

## Funnel printed-bucket reconciliation (cycle 69, 2026-12-22)
- candidate_funnel AR line omitted cand_missing_telemetry: UNKNOWN
  read "4 verdicts, candidates>0 in 0, zero in 0" (JSON correct:
  missing=4). format_regime_line() prints missing telemetry in every
  regime line; selftest asserts pos+zero+missing==verdicts + line
  text, 8/8. Live suite 14/14 alerts=2, signals md5 invariant,
  equity values invariant. K=48, no gate change.

## Degraded WAIT excluded from counterfactual (cycle 70, 2026-12-22)
- wait_counterfactual counted 2 DEGRADED_ENGINE_TIMEOUT abstain WAITs
  (null direction/levels) as episodes 8/9, INVALID_SIGNAL provisional
  forever. is_gate_blocked_wait() now gates episodes/simulation/sums;
  invalid rows reported separately (invalid_rows + count + AR line),
  never episodes. Live: WAIT 23 = 21 gate-blocked in 8 episodes + 2
  invalid; cf sums unchanged (+2.147 / +0.469). Selftest 8/8, suite
  14/14 alerts=2, signals md5 invariant. K=48, no gate change.

## Refocus labels on alert surface (cycle 71, 2026-12-22)
- check_status AR report still labelled v17 "primary" (2026-12-19),
  contradicting owner refocus 2026-12-20 (MaFin-original primary, v17
  background); equity line named no system. render_md() pure function:
  equity = MaFin-original, v17 = background only; JSON stage_b_primary
  -> stage_b_role="v17_background" (no other consumer). Selftest 6/6;
  live suite 14/14 ALL_GREEN alerts=0 (incident residue aged out
  14:00/14:45Z), signals md5 invariant, equity $96.68. K=48.

## Refocus key rename (cycle 72, 2026-12-22)
- Cycle 71 fixed AR text + stage_b_role but left runners key
  "v17_primary" in CHECK_STATUS.json. Renamed to v17_background at
  all 5 sites in journal/check_status.py (grep: no external consumer);
  selftest 8/8 asserts new key present / old absent in live build.
  Suite 14/14 ALL_GREEN 75.0s alerts=0 (integrity rows-behind 16
  cleared by suite rerun), signals md5 invariant, equity $96.68. K=48.

## Funnel binding denominators (cycle 73, 2026-12-22)
- candidate_funnel binding counts are multi-label mentions: 122/935
  verdicts carry BELOW_MIN_NET_LCB + CRITIC_VETO together (SIDEWAYS
  431 mentions over 318 verdicts, multi 113), and sources/sides are
  per-candidate (186) beside per-verdict cand_pos (161) — all
  unlabelled, AR line omitted binding. Now binding_mentions_total +
  multi_binding_verdicts + candidates_total per regime, AR prints
  mentions/verdicts + multi; binding counts byte-identical pre/post.
  Selftest 12/12, suite 14/14 ALL_GREEN alerts=0, md5 invariant. K=48.

## Supply ETA basis (cycle 74, 2026-12-22)
- supply_pacing journal ETA (2.79y) was computed from ALL bull episodes
  (n=1, timing-blocked); bull passed-gate episodes = 0 all history, so
  K40 gate ETA at observed passed rate is undefined (0/day), not 2.79y.
  Now bull_passed_rate + eta_years_bull_200_passed_rate (None at 0) +
  eta_journal_rate_basis ceiling label in JSON/AR. Pre-existing keys
  identical. Selftest 8/8, suite 14/14 ALL_GREEN, md5 invariant. K=48.

## Funnel sides on AR surface (cycle 75, 2026-12-23)
- candidate_funnel AR printed candidate sources but not sides (JSON-only,
  sum == candidates_total every regime). Direction mix is the supply
  question: BULL_TREND 15 candidates = LONG 12 / SHORT 3 counter-regime;
  SIDEWAYS_RANGE 186 = SHORT 161 / LONG 25 — short dominance invisible
  to AR reader. format_regime_line now prints sides beside sources;
  selftest 15/15 asserts sides reconcile with candidates_total + line
  text. Funnel JSON regimes byte-identical pre/post, suite 14/14
  ALL_GREEN alerts=0, signals md5 invariant, equity $96.68. K=48.

## Funnel binding names on AR surface (cycle 76, 2026-12-23)
- candidate_funnel AR printed binding mention totals but not constraint
  names/counts (JSON-only). Names are the supply diagnosis: BULL_TREND
  NO_ELIGIBLE_CANDIDATES_OR_BUDGET 175/185 vs CRITIC_VETO 5 /
  BELOW_MIN_NET_LCB 5 — starvation is candidate generation, not
  critic/LCB rejection. format_regime_line prints binding dict;
  selftest 18/18 asserts sum(binding)==mentions + line text. Funnel
  JSON regimes byte-identical, suite 14/14 ALL_GREEN alerts=0,
  signals md5 invariant, equity $96.68. K=48, no gate change.
  Turtle v17 background: NEAR SHORT closed STOP -1.0241 pod-R,
  Stage B 1/200.

## Jayce HTF bias lock audit (cycle 77, 2026-12-23)
- Funnel printed jayce bearish per regime but not why: jayce files
  n=997, BASE bearish 502/bullish 495, 1H bearish 997/997, 4H bearish
  997/997. Vote >=2 of BASE/1H/4H locks jayce_bias bearish regardless
  of BASE; every LONG is counter-Jayce by construction, K40 BULL
  supply (cand>0 10/194) is HTF-gated. BTC bundle -21% over the month,
  so HTF bearish may be genuine — diagnostic, not a proven bug, no
  gate change. candidate_funnel.bias_audit() ships per-TF counts +
  vote + htf_locked_side (>=99% HTF unanimity) in JSON/AR; selftest
  24/24, regimes byte-identical, suite 14/14 ALL_GREEN alerts=0,
  equity $96.68. K=48.

## Gemini mode x candidate generation (cycle 78, 2026-12-23)
- Funnel printed gemini_mode totals (JSON-only) but not mode x
  generation: WATCH 65/65 cand_pos, RANGE 99/194, TREND 21/363
  (BULL_TREND+TREND 10/167), NO_EDGE 10/327, FORBIDDEN 0/11.
  K40 starvation is trend-mode sources not firing (167/195 BULL
  verdicts are gemini TREND), not trend undetected. candidate_funnel
  ships gemini_mode_cand {pos,zero,missing} per regime in JSON/AR,
  reconciling to verdicts; selftest 28/28, pre-existing regime
  fields identical, suite 14/14 ALL_GREEN alerts=0, equity $96.68.
  K=48, no gate change (mode-gating may be by design).

## Source x gemini mode (cycle 79, 2026-12-23)
- Cycle 78 showed generation is mode-gated; cycle 79 names the sources:
  WATCH squeeze_brk 77 candidates/66 verdicts, RANGE squeeze 112/203,
  TREND trend_pullback 17 + pro_jayce_gemini 13 + squeeze 4 /369,
  NO_EDGE squeeze 8 + claud_7gate 3 /378, FORBIDDEN none/11.
  BULL_TREND+TREND = 15 candidates total. Trend sources exist but fire
  ~0.08/verdict vs squeeze ~1.17 in WATCH — K40 supply is a trend-source
  firing-rate question, not a missing source. candidate_funnel ships
  gemini_mode_sources per regime in JSON/AR, reconciling to
  candidates_total + sources; selftest 32/32, pre-existing fields
  identical, suite 14/14 ALL_GREEN alerts=0, equity $96.68. K=48.

## Symbol dimension (cycle 80, 2026-12-23)
- Funnel had no symbol split. Measured 1047 verdicts: BULL_TREND BTC
  65 verdicts/0 cand_pos/0 candidates vs ETH 136/10/15 — all 15 BULL
  candidates are ETH; BEAR BTC 116/1/1 vs ETH 100/11/19; trend sources
  (trend_pullback, pro_jayce_gemini) fire only on ETH all-history.
  K40 supply is single-symbol (ETH-only), not only low firing rate.
  candidate_funnel ships symbols {verdicts,cand_pos,candidates_total,
  sources} per regime in JSON/AR, reconciling to regime totals;
  selftest 36/36, pre-existing fields identical, suite 14/14
  ALL_GREEN alerts=0, equity $96.68. K=48, no gate/universe change.

## Verdict outcome dimension (cycle 81, 2026-12-23)
- Funnel counted verdicts/regime but not outcome, so 3 new SIDEWAYS
  WAITs (original TACTICAL GO, TIMING_PIVOT_FAIL, first WAITs since
  2026-12-21) were invisible and cand_pos -> WAIT/GO conversion
  unmeasurable. Measured 1063: BULL 196 STAND ASIDE/5 WAIT/0 GO,
  SIDEWAYS 361/10/1, BEAR 206/8/2; timing_gate FAIL 24/PASS 1.
  candidate_funnel ships verdict_outcomes + timing_gate per regime
  in JSON/AR, outcomes sum to verdicts; selftest 40/40, pre-existing
  fields identical on same 1063 rows, suite 14/14 ALL_GREEN alerts=0,
  equity $96.68. WAIT counterfactual now 24 blocked/10 episodes,
  closed 21, sums unchanged (+2.147/signal, +0.469/episode) — new 3
  provisional, not evidence yet. K=48, no gate change.

## Recency dimension (cycle 82, 2026-12-23)
- Funnel was all-history only, hiding staleness: BULL_TREND last
  cand_pos 2026-12-20T06:47Z (~3.2d stale), last WAIT/GO
  2026-12-19T03:45Z, last verdict 2026-12-23T05:46Z, while SIDEWAYS
  cand_pos was live 2026-12-23T12:46Z. K40 starvation is a recency
  fact too. candidate_funnel ships last_verdict_utc /
  last_cand_pos_utc / last_wait_or_go_utc per regime in JSON/AR
  (max ts_utc, None when never); selftest 45/45, pre-existing fields
  identical on same 1079 rows, suite 14/14 ALL_GREEN alerts=0
  (112.49s), signals md5 + equity $96.68 invariant. K=48, no gate
  change. 1079 verdicts (1047/27/3/2), +16 since cycle 81 incl.
  1 new SIDEWAYS WAIT. Turtle v17 background: Stage B 1/200.

## Verdict direction dimension (cycle 83, 2026-12-23)
- Funnel had candidate sides but no verdict direction. Measured 1095:
  BULL_TREND NEUTRAL 196/LONG 5/SHORT 0 (all 5 BULL WAITs LONG);
  SIDEWAYS NEUTRAL 390/SHORT 12; BEAR 206/10; CHOP 271/1; UNKNOWN 4
  directionless. No LONG actionable verdict exists outside BULL —
  directional asymmetry (short-side defect surface) now on the funnel.
  candidate_funnel ships verdict_directions per regime in JSON/AR,
  summing to verdicts; selftest 49/49, pre-existing fields identical
  on same 1095 rows, suite 14/14 ALL_GREEN alerts=0 (107.42s),
  signals md5 + equity $96.68 invariant. K=48, no gate change.
  1095 verdicts (1063/27/3/2), +16 since cycle 82 all STAND ASIDE.
  Turtle v17 background: Stage B 1/200, open 0.

## Symbol outcome dimension (cycle 84, 2026-12-23)
- Funnel symbols bucket counted verdicts/candidates but not outcomes.
  Measured 1111: ETH 552 = 525 STAND ASIDE/24 WAIT/2 GO/1 FAILURE vs
  BTC 559 = 553/4/1/1; BULL BTC 0 actionable/65, BEAR BTC 0/122 —
  26/31 WAIT+GO are ETH. Actionable supply is single-symbol, now
  visible: symbols[].outcomes per regime in JSON/AR, summing to symbol
  verdicts and aggregating to verdict_outcomes; selftest 53/53,
  pre-existing fields identical on same 1111 rows, suite 14/14
  ALL_GREEN alerts=0 (121.93s, integrity alert cleared by suite order),
  signals md5 + equity $96.68 invariant. K=48, no gate change.
  1111 verdicts (1078/28/3/2), +16 since cycle 83 incl. 1 new ETH
  BEAR WAIT SHORT. Turtle v17 background: Stage B 1/200, open 0.

## Regime persistence dimension (cycle 85, 2026-12-23)
- candidate_funnel ships regime_runs {runs, median_bars, max_bars, bars}
  per regime per symbol (consecutive same-regime rows; candle_close
  gap != 15m breaks the run). Measured 1127: ETH BULL_TREND 22 runs
  median 4 bars/max 26, BTC BULL 11 runs median 6; SIDEWAYS median
  9-10 bars, CHOP 2.5-4.5. The K40 cell flickers in ~1h bursts while
  SIDEWAYS persists ~2.5x longer — pooled verdicts hid consecutive-bar
  supply. Gap-aware runs are stricter than naive transition counts
  (missing slots break runs). Selftest 57/57, pre-existing fields
  identical on frozen 1127 rows, suite 14/14 ALL_GREEN alerts=0,
  equity $96.68. K=48, no gate change.

## Run-position dimension (cycle 86, 2026-12-23)
- candidate_funnel ships run_position_cand buckets 1/2-4/5-8/9+
  {verdicts, cand_pos, wait_or_go} per regime in JSON/AR, sharing one
  gap-aware _run_scan with regime_runs. Measured 1143: BULL_TREND
  cand_pos only in run bars 1-4 (5/33, 5/71), zero at bar 5+ (0/104);
  SIDEWAYS_RANGE opposite (9+ bars 135/221). Bull supply decays inside
  a run — long BULL runs add verdicts, no candidates. Selftest 63/63,
  pre-existing fields identical on frozen 1127 rows, suite 14/14
  ALL_GREEN alerts=0, equity $96.68. K=48, no gate change.

## Run-origin dimension (cycle 87, 2026-12-24)
- candidate_funnel ships run_origin_cand {origin: {verdicts, cand_pos,
  wait_or_go}} per regime in JSON/AR, origin carried by the shared
  gap-aware _run_scan (START = journal start; same-regime origin =
  gap-restart after a missing slot, not a transition). Measured 1159:
  BULL_TREND cand_pos 6/77 gap-restarted, 3/21 from BEAR, 1/61 from
  CHOP, 0/55 from SIDEWAYS, and all 5 BULL WAITs sit in gap-restart
  runs — 60% of bull supply's "bar 1" (cycle 86 early burst) is a
  journal gap, and BULL entered from SIDEWAYS never generated.
  Selftest 69/69, pre-existing fields identical on frozen 1159 rows,
  suite 14/14 ALL_GREEN alerts=0 (156.31s), equity $96.68. K=48,
  no gate change. Small n (10 BULL cand_pos) — diagnostic only.

## Origin x position cross (cycle 88, 2026-12-24)
- candidate_funnel ships run_origin_position_cand {origin: {bucket:
  {verdicts, cand_pos, wait_or_go}}} per regime in JSON/AR, from the
  shared _run_scan + _run_bucket, reconciling to both marginals.
  Measured 1175: BULL_TREND bar-1 cand_pos fires from real transitions
  (BEAR-origin 2/8, CHOP 1/11, gap-restart 2/9, SIDEWAYS 0/6), but
  bars 2-4 cand_pos is 4/22 gap-restart vs 1/10 BEAR-origin, 0
  elsewhere, all 5 BULL WAITs gap-restart — bar-1 supply is a genuine
  transition effect, persistence past bar 1 is a journal-gap artifact.
  Selftest 75/75, pre-existing fields identical on frozen 1175 rows,
  suite 14/14 ALL_GREEN alerts=0 (126.93s), equity $96.68. K=48,
  no gate change. Small n (10 BULL cand_pos) — diagnostic only.

## Preceding-gap dimension (cycle 89, 2026-12-24)
- candidate_funnel ships run_preceding_gap_cand {bucket: {verdicts,
  cand_pos, wait_or_go}} per regime in JSON/AR, bucket fixed at run
  start (START/contiguous15/gap30/gap45_60/gap_gt60/gap_unknown)
  from the shared gap-aware _run_scan. Measured 1191: BULL_TREND
  contiguous15 136/4/0 vs gap30 94/6/5 (same-regime restart
  77/6/5) — all 5 BULL WAITs and 6/10 cand_pos sit in
  single-missing-slot restart runs, transition-after-gap BULL (17)
  generated nothing, no BULL run follows a >30m gap; SIDEWAYS
  contiguous15 407/198/13 is the opposite control. Selftest 84/84,
  pre-existing fields identical on frozen 1191 rows, suite 14/14
  ALL_GREEN alerts=0 (130.9s), equity $96.68. K=48, no gate change.
  Small n (10 BULL cand_pos) — diagnostic only.

## Gap x position cross (cycle 90, 2026-12-24)
- candidate_funnel ships run_gap_position_cand {gap: {bucket:
  {verdicts, cand_pos, wait_or_go}}} per regime in JSON/AR, from the
  shared _run_scan + _run_bucket, reconciling to both marginals.
  Measured 1207: BULL_TREND gap30 bars 1-4 = 40 verdicts / 6 cand_pos
  / 5 WAIT vs gap30 bars 5+ = 54 / 0 / 0, contiguous15 bars 1-4 =
  71 / 4 / 0 — all gap30 bull supply is in the first 4 bars after
  the missing slot; SIDEWAYS gap30 stays live at every position
  (40/23). Selftest 90/90, pre-existing fields identical on frozen
  1207 rows, suite 14/14 ALL_GREEN alerts=0 (181.62s), equity
  $96.68. K=48, no gate change. Small n (10 BULL cand_pos) —
  diagnostic only.

## Registration dimension (cycle 91, 2026-12-24)
- candidate_funnel ships registration_cand {live|backfilled|
  pre_schema: {verdicts, cand_pos, wait_or_go}} per regime in
  JSON/AR, bucket from the row's backfilled flag. Measured 1223:
  BULL_TREND pre_schema 101/9/all 5 WAIT vs live 143/2/0 vs
  backfilled 1/0/0 — cycles 87-90 gap30 bull supply is
  pre-schema-era rows, not backfilled ones; live-era BULL
  generation near zero, SIDEWAYS live 207/420 control. Selftest
  96/96, pre-existing fields identical on frozen 1223 rows,
  suite 14/14 ALL_GREEN alerts=0, equity $96.68. K=48, no gate
  change. Small n (11 BULL cand_pos) — diagnostic only.

## Registration x binding cross (cycle 92, 2026-12-24)
- candidate_funnel ships registration_binding {live|backfilled|
  pre_schema: {binding: mentions}} per regime in JSON/AR, same bucket
  rule as cycle 91, reconciling to the binding dict. Measured 1239:
  live BULL_TREND NO_ELIGIBLE 150/159 (94%), CRITIC/LCB 6 each,
  UNCONSTRAINED 3 (first live BULL WAITs, all pivot-blocked);
  pre_schema BULL 92/101 same shape; live SIDEWAYS NO_ELIGIBLE
  213/420, CRITIC 151, LCB 194 — BULL dies at generation in both
  eras, SIDEWAYS at selection. Selftest 100/100, pre-existing fields
  identical on frozen 1239 rows, suite 14/14 ALL_GREEN alerts=0,
  equity $96.68. K=48, no gate change. Small n — diagnostic only.

## Registration x source cross (cycle 93, 2026-12-24)
- candidate_funnel ships registration_sources {live|backfilled|
  pre_schema: {source: candidates}} per regime in JSON/AR, same
  bucket rule as cycles 91/92, reconciling to the sources dict.
  Measured 1255: live BULL_TREND trend_pullback 15 +
  pro_jayce_gemini 8 + squeeze_brk 2 (25 candidates, 17 cand_pos/
  175) vs pre_schema 7+5+2 (14, 9/101). Trend sources ARE firing
  live now — bottleneck moved to the pivot gate: all 7 live BULL
  WAITs TIMING_PIVOT_FAIL (clearance -0.18..-1.41 ATR vs >=+0.25),
  zero passed, K40 blocked forward 25 / passed 0/200. Selftest
  104/104, pre-existing fields identical on frozen 1255 rows,
  suite 14/14 ALL_GREEN alerts=0, equity $96.68. K=48, no gate
  change. Small n — diagnostic only.

## Registration x timing/clearance cross (cycle 94, 2026-12-24)
- candidate_funnel ships registration_timing {live|backfilled|
  pre_schema: {timing_gate counts, clearance_measured_n,
  clearance_placeholder_n, clearance min/median/max over measured
  rows only}} per regime in JSON/AR, same bucket rule as cycles
  91-93, timing counts reconciling to the timing_gate dict.
  Measured 1271: live BULL_TREND 7 WAIT all TIMING_PIVOT_FAIL,
  clearance -1.407..-0.184 ATR median -0.803; pre_schema BULL 5
  WAIT but 3/5 clearance exactly 0.0 with pivot_source=None
  (placeholder), only 2 measured (-1.269/-0.923, median -1.096) —
  pooled BULL clearance median read 0.0, placeholder-contaminated.
  Selftest 108/108, pre-existing fields identical on frozen 1271
  rows, suite 14/14 ALL_GREEN alerts=0, equity $96.68. K=48, no
  gate/threshold change. Small n — diagnostic only.

## Symbol x timing/clearance cross (cycle 95, 2026-12-24)
- candidate_funnel ships symbol_timing {symbol: {timing_gate
  counts, clearance_measured_n, clearance_placeholder_n, clearance
  min/median/max over measured rows only}} per regime in JSON/AR,
  timing counts reconciling to the timing_gate dict. Measured
  1287: pivot-gate encounters in trend regimes are ETH-only —
  BULL_TREND ETH 12 TIMING_PIVOT_FAIL (9 measured -1.407..-0.184
  ATR, median -0.923; 3 placeholders), BTC 0 encounters;
  BEAR_TREND ETH 9 FAIL + 1 PASS (+0.407), BTC 0. BTC meets the
  gate only outside trend (SIDEWAYS 4 FAIL median -1.47, CHOP 1
  FAIL). K40's wall is symbol-specific: BTC trend never reaches
  the pivot gate, ETH trend reaches it and fails clearance.
  Selftest 112/112, pre-existing fields identical on frozen 1287
  rows, suite 14/14 ALL_GREEN alerts=0, equity $96.68. K=48, no
  gate/threshold change. Small n — diagnostic only.

## Stop-ATR flag cross (cycle 96, 2026-12-24)
- candidate_funnel ships stop_atr_flags {flag-or-CLEAN: {rows,
  symbols, stop_atr min/median/max}} per regime in JSON/AR over
  numeric-stop_atr rows only, bucket rows reconciling to those
  rows (multi-flag rows count per flag, cycle 73 mentions rule).
  Measured 1303: 22/35 WAITs carry STOP_ATR_OUTLIER (stop outside
  0.8-2.5 ATR) stacked on TIMING_PIVOT_FAIL, all wide stops (min
  2.574, none tight) — BULL_TREND outlier 4 median 2.819 vs clean
  8 median 1.685; BEAR outlier 4 median 2.598 vs clean 6 median
  1.845; SIDEWAYS_RANGE 13/13 measured WAIT stops outliers
  (2.925-3.66, median 3.317); CHOP 1 at 4.187. Even a pivot pass
  leaves most WAITs with >2.5-ATR stops. Selftest 116/116,
  pre-existing fields identical on frozen 1303 rows, suite 14/14
  ALL_GREEN alerts=0, equity $96.68. K=48, no gate/threshold
  change. Small n — diagnostic only.

## Clearance x stop quadrants (cycle 97, 2026-12-24)
- candidate_funnel ships clearance_stop_quadrants {measured_n,
  both_bad, clearance_only, stop_only, neither} per regime in
  JSON/AR over measured rows only (pivot_source set + numeric
  clearance + numeric stop_atr; placeholder excluded).
  Measured 1319: 33 rows = both_bad 19 / clearance_only 13 /
  stop_only 0 / neither 1; BULL 9 = both 1 + clearance_only 8,
  SIDEWAYS 13 = both 13; clearance-stop corr -0.543. The stop
  wall never binds alone: fixing stops unlocks 0, fixing
  clearance leaves 19/33 wide-stop. Selftest 120/120,
  pre-existing fields identical on frozen 1319 rows, suite
  14/14 ALL_GREEN alerts=0, equity $96.68. K=48, no gate change.

## Clearance margin bands (cycle 98, 2026-12-24)
- candidate_funnel ships clearance_margin_bands {measured_n,
  pass, near, mid, far} per regime in JSON/AR over measured
  rows only (pivot_source set; placeholder excluded), distance
  to pass d = 0.25 - clearance: pass d<=0, near d<=0.5, mid
  d<=1.5, far d>1.5; bands sum to measured_n. Measured 1335:
  33 rows = pass 1 / near 3 / mid 14 / far 15; BULL 9 =
  0/1/6/2, SIDEWAYS 13 = 0/0/3/10. Only 4/33 within 0.5 ATR
  of passing — the pivot wall is far, not near-miss; no
  threshold tweak within reason unlocks supply (none
  proposed). Selftest 124/124, pre-existing fields identical
  on frozen 1335 rows, suite 14/14 ALL_GREEN alerts=0,
  equity $96.68. K=48, no gate change.

## Stop margin bands (cycle 99, 2026-12-25)
- candidate_funnel ships stop_margin_bands {measured_n, pass,
  near, mid, far} per regime in JSON/AR over measured rows only
  (pivot_source set; placeholder excluded), distance to the
  existing 0.8-2.5 ATR stop interval: pass inside, near d<=0.5,
  mid d<=1.0, far d>1.0 either side (tight never pass); bands
  sum to measured_n, reconciling to clearance_stop_quadrants.
  Measured 1351: 33 rows = pass 14 / near 7 / mid 9 / far 3
  pooled, but BULL 9 = 8/1/0/0, BEAR 10 = 6/4/0/0, SIDEWAYS
  13 = 0/2/9/2. Trend supply is clearance-blocked only;
  sideways is double-walled far on both walls. Selftest
  128/128, pre-existing fields identical on frozen 1351 rows,
  suite 14/14 ALL_GREEN alerts=0 (217.81s), equity $96.68.
  K=48, no gate change.

## Binding wall (cycle 100, 2026-12-25)
- candidate_funnel ships binding_wall {measured_n,
  clearance_binding, stop_binding, tie_or_pass} per regime in
  JSON/AR over measured rows only (pivot_source set; placeholder
  excluded), binding = larger distance-to-pass (clearance
  max(0,0.25-clearance) vs stop distance to 0.8-2.5 ATR);
  buckets sum to measured_n, reconciling to
  clearance_stop_quadrants. Measured 1367: 33 rows =
  clearance-binding 31 / stop-binding 1 (BULL) / pass 1;
  SIDEWAYS 13/13 clearance-bound despite the double wall —
  the stop wall is never the binding constraint at current
  distances. Selftest 132/132, pre-existing fields identical
  on frozen 1367 rows, suite 14/14 ALL_GREEN alerts=0
  (151.77s), equity $96.68. K=48, no gate change.

## Joint distance (cycle 101, 2026-12-25)
- candidate_funnel ships joint_distance {measured_n, min, median,
  max, pass, near, mid, far} per regime in JSON/AR over measured
  rows only (pivot_source set; placeholder excluded), joint =
  max(clearance distance, stop distance to 0.8-2.5 ATR), bands
  pass 0 / near <=0.5 / mid <=1.5 / far >1.5; bands sum to
  measured_n, reconciling to binding_wall. Measured 1383: 33 rows
  joint min/med/max 0.0/1.423/5.498 ATR, 1 pass + 3 near; BULL 9
  min 0.451 median 1.173 — even the nearest bull row is 0.45 ATR
  from both-pass, no near-unlock supply; SIDEWAYS 13 min 1.393
  median 2.153, zero near. Selftest 136/136, pre-existing fields
  identical on frozen 1383 rows, suite 14/14 ALL_GREEN alerts=0
  (149.44s), equity $96.68. K=48, no gate change.

## Episode-first joint distance (cycle 102, 2026-12-25)
- candidate_funnel ships joint_distance_episode {episodes,
  measured_rows, min, median, max, pass, near, mid, far} per
  regime in JSON/AR over measured rows only (pivot_source set;
  placeholder excluded), episode-first = first measured row of
  a 4h chain keyed symbol+direction within the regime (K46
  chain rule; missing ts = own episode); bands sum to
  episodes. Measured 1399: 34 rows = 14 episodes, pooled
  median 2.024 ATR vs row-level 1.461; BULL 9 rows = 2
  episodes both far (min 1.519) — row-level near was an
  in-episode repeat. Selftest 142/142, pre-existing fields
  identical on frozen 1399 rows, suite 14/14 ALL_GREEN
  alerts=0 (158.13s), equity $96.68. K=48, no gate change.

## Episode-best joint distance (cycle 103, 2026-12-25)
- candidate_funnel ships joint_distance_episode_best {episodes,
  measured_rows, min, median, max, pass, near, mid, far,
  improved_episodes, median_improvement} per regime in JSON/AR,
  best = min joint distance inside the cycle-102 4h chain,
  improvement = episode-first - best; bands sum to episodes.
  Measured 1415: BULL 2 episodes best median 0.812 vs first
  1.588 (both improved, median improvement 0.776, still 0 pass,
  min 0.451 near); BEAR best median 0.453 incl. the 0.0 pass;
  SIDEWAYS 8 episodes best median 2.415 vs first 2.514
  (median improvement 0.099, min 1.393, 0 near). Trend episodes
  improve inside the chain, sideways barely moves. Selftest
  146/146, pre-existing fields identical on frozen 1415 rows,
  suite 14/14 ALL_GREEN alerts=0 (387.11s, funnel slowest
  145.08s — latency watch), equity $96.68. K=48, no gate change.

## Episode-last joint distance (cycle 104, 2026-12-25)
- candidate_funnel ships joint_distance_episode_last {episodes,
  measured_rows, min, median, max, pass, near, mid, far,
  decayed_episodes, median_giveback} per regime in JSON/AR,
  last = joint distance of the cycle-102 4h chain's final
  measured row, giveback = last - best; bands sum to episodes.
  Measured 1431: BEAR 3 episodes best median 0.453 incl. the
  0.0 pass, but last median 1.500, decayed 2/3, median
  giveback 1.417 ATR; BULL last median 1.113 vs best 0.812,
  decayed 1/2; SIDEWAYS last 2.568 vs best 2.415, decayed 1/8.
  No episode in any regime ends pass/near — trend closeness is
  transient, best-only overstates durable supply. Selftest
  150/150, pre-existing fields identical on frozen 1431 rows,
  suite 14/14 ALL_GREEN alerts=0 (158.55s), equity $96.68.
  K=48, no gate change.

## Episode timing (cycle 105, 2026-12-25)
- candidate_funnel ships joint_episode_timing {episodes,
  measured_rows, median_rows, median_duration_h,
  median_best_row (1-based first minimum), median_time_to_best_h,
  best_at_first, best_at_last} per regime in JSON/AR, same
  cycle-102 4h chain; episodes reconcile to
  joint_distance_episode. Measured 1447: BULL 2 episodes both
  best at row 2 (median time-to-best 0.241h) vs median duration
  1.866h; BEAR 3 episodes median best row 2 / 0.244h vs duration
  1.244h; SIDEWAYS 8 episodes median 1.5 rows. Trend closeness
  is an early-chain event — deeper waiting buys decay (cycle
  104), not closeness. Selftest 154/154, pre-existing fields
  identical on frozen 1447 rows, suite 14/14 ALL_GREEN alerts=0
  (161.22s), equity $96.68. K=48, no gate change.

## Open-episode provisional flag (cycle 106, 2026-12-25)
- candidate_funnel ships joint_episode_open {episodes,
  open_episodes, closed_episodes, unknown_ts_episodes,
  open_measured_rows, soonest_close_h} per regime in JSON/AR,
  same cycle-102 4h chain; anchor = max ts_utc over all rows,
  open iff anchor - last measured t < 4h (chain can still
  grow), missing-ts = unknown; buckets sum to episodes.
  Measured 1463: 5 new ETH BULL_TREND LONG WAITs = 3rd BULL
  episode (14 measured rows / 3 episodes), joint 2.218 ->
  1.938 ATR still far, best = last row, OPEN with 3.5h to
  chain-close — cycles 102-105 first/best/last/timing for it
  are provisional, not final, and its best-at-last does not
  yet contradict cycle 105 early-best. All other regimes
  0 open. Selftest 158/158, pre-existing fields identical on
  frozen 1463 rows, suite 14/14 ALL_GREEN alerts=0
  (154.09s), equity $96.68. K=48, no gate change.

## Closed-only episode stats (cycle 107, 2026-12-25)
- candidate_funnel ships joint_episode_closed_stats
  {closed_episodes, first_median, best_median, last_median,
  median_giveback, best_at_first_closed, best_at_last_closed}
  per regime in JSON/AR over measured rows only, same 4h
  chain + anchor/open rule as cycle 106; closed iff anchor -
  last measured t >= 4h, open/unknown excluded, None medians
  when none closed. Measured 1479: BULL_TREND closed-only
  (2 eps, open 3rd excluded) first 1.588 / best 0.812 / last
  1.113 ATR, giveback 0.301, best_at_last 1/2; BEAR 3 closed
  best 0.453 last 1.500 giveback 1.417; SIDEWAYS 8 closed
  best 2.415 last 2.568. Pooled 102-105 medians are no longer
  the only quotable reading while an episode is open.
  Selftest 162/162, pre-existing fields identical on frozen
  1479 rows, suite 14/14 ALL_GREEN alerts=0 (159.17s),
  equity $96.68. K=48, no gate change.

## Closed-only episode timing (cycle 108, 2026-12-25)
- candidate_funnel ships joint_episode_closed_timing
  {closed_episodes, median_rows, median_duration_h,
  median_best_row, median_time_to_best_h, best_at_first_closed,
  best_at_last_closed} per regime in JSON/AR over measured rows
  only, same 4h chain + anchor/open rule as cycles 106-107;
  closed iff anchor - last measured t >= 4h, open/unknown
  excluded, None medians when none closed. Measured 1495: the
  BULL episode open in 106-107 closed (0 open anywhere) and
  final BULL closed stats moved vs provisional-era reading
  (best_median 0.812 -> 1.173 ATR, giveback 0.301 -> 0.0,
  best_at_last 1/2 -> 2/3); closed-only BULL timing 3 eps:
  median 5 rows / 1.0h, best row 2, time-to-best 0.249h.
  Pooled timing (105) is no longer the only timing reading
  while an episode is open. Selftest 166/166, pre-existing
  fields identical on frozen 1495 rows, suite 14/14 ALL_GREEN
  alerts=0 (157.92s), equity $96.68. K=48, no gate change.

## Episode symbol mix (cycle 109, 2026-12-25)
- candidate_funnel ships joint_episode_symbol_mix {episodes,
  episodes_by_symbol, measured_rows_by_symbol,
  closed_episodes_by_symbol, top_symbol, top_episode_share,
  single_symbol} per regime in JSON/AR over measured rows only,
  same 4h chain + anchor/open rule as cycles 106-108; sums
  reconcile to episode/row/closed totals. Measured 1511: trend
  episodes single-symbol — BULL_TREND 3/3 ETHUSDT (14 rows,
  share 1.0), BEAR_TREND 3/3 ETHUSDT (10 rows), BTC trend
  episodes 0; SIDEWAYS_RANGE 8 = ETH 6 / BTC 2 (share 0.75).
  Episode supply (the independent unit) is ETH-only in trend,
  so universe-expansion pricing on pooled medians overstates
  symbol breadth. Selftest 170/170, pre-existing fields
  identical on frozen 1511 rows, suite 14/14 ALL_GREEN
  alerts=0 (168.86s), equity $96.68. K=48, no gate change.

## Episode arrival gaps (cycle 110, 2026-12-25)
- candidate_funnel ships joint_episode_gap {episodes,
  known_start_episodes, unknown_start_episodes, gaps_n,
  min_gap_h, median_gap_h, max_gap_h, last_gap_h} per regime
  in JSON/AR over measured rows only, same 4h chain as
  cycles 102-109; gaps between consecutive known episode
  starts sorted ascending (pooled symbols/directions).
  Measured 1527: BULL_TREND 3 episodes gaps 123.743h then
  27.999h (median 75.871h), BEAR_TREND median 30.491h,
  SIDEWAYS_RANGE 8 episodes median 11.749h (0.25-61.181h).
  Trend supply arrives in rare clusters separated by
  multi-day droughts; mean-rate ETA to 200 hides burstiness.
  Selftest 174/174, pre-existing fields identical on frozen
  1527 rows, suite 14/14 ALL_GREEN alerts=0 (215.8s),
  equity $96.68. K=48, no gate change.

## Episode direction mix (cycle 111, 2026-12-26)
- candidate_funnel ships joint_episode_direction_mix
  {episodes, episodes_by_direction,
  measured_rows_by_direction, closed_episodes_by_direction,
  top_direction, top_episode_share, single_direction} per
  regime in JSON/AR over measured rows only, same 4h chain
  as cycles 102-110; sums reconcile to episode/row/closed
  totals. Measured 1543: single-direction everywhere —
  BULL_TREND 3/3 LONG (14 rows), BEAR_TREND 3/3 SHORT (10),
  SIDEWAYS_RANGE 8/8 SHORT (14), CHOP_HAZARD 1/1 SHORT; zero
  counter-trend measured episodes. Selftest 178/178,
  pre-existing fields identical on frozen 1543 rows, suite
  14/14 ALL_GREEN alerts=0 (174.32s), equity $96.68.
  K=48, no gate change.

## Episode row concentration (cycle 112, 2026-12-26)
- candidate_funnel ships joint_episode_row_concentration
  {episodes, measured_rows, rows_per_episode, top_episode_rows,
  top_row_share, median_rows, singleton_episodes,
  singleton_share, effective_episodes} per regime in JSON/AR
  over measured rows only, same 4h chain as cycles 102-111;
  effective_episodes = inverse Herfindahl of row shares.
  Measured 1559: BULL_TREND rows 7/5/2 (top share 0.5,
  effective 2.513/3), BEAR_TREND 5/4/1 (top 0.5, effective
  2.381/3), SIDEWAYS_RANGE top 0.286, effective 6.125/8 —
  one episode is half the trend row sample, so row-level
  readings overweight a single episode. Selftest 182/182,
  pre-existing fields identical on frozen 1559 rows, suite
  14/14 ALL_GREEN alerts=0 (171.84s), equity $96.68.
  K=48, no gate change.

## Episode best position (cycle 113, 2026-12-26)
- candidate_funnel ships joint_episode_best_position
  {episodes, multi_row_episodes, singleton_episodes,
  median_row_position, median_time_position,
  best_at_end_episodes, best_at_end_share,
  early_half_episodes, early_half_share} per regime in
  JSON/AR over measured rows only, same 4h chain as cycles
  102-112; position = (best_row-1)/(rows-1) and time share
  over multi-row episodes. Measured 1575: median position
  1.0 BULL_TREND (best_at_end 2/3) and SIDEWAYS_RANGE
  (3/4), 0.542 BEAR_TREND — closeness peaks at episode
  end; cycle 105's row-2 "early-chain" was short-episode
  artifact. Selftest 186/186, pre-existing fields identical
  on frozen 1575 rows, suite 14/14 ALL_GREEN alerts=0
  (212.4s), equity $96.68. K=48, no gate change.

## Episode tail after best (cycle 114, 2026-12-26)
- candidate_funnel ships joint_episode_tail_after_best
  {episodes, multi_row_episodes, singleton_episodes,
  median_tail_rows, max_tail_rows, median_tail_h, max_tail_h,
  zero_tail_episodes, zero_tail_share} per regime in JSON/AR
  over measured rows only, same 4h chain as cycles 102-113;
  tail = rows - best_row and (last - best_t)/3600 over
  multi-row episodes. Measured 1591: BULL_TREND tails 0/5/0
  (median 0, zero-tail 2/3, one 3.25h tail), SIDEWAYS_RANGE
  2/0/0/0 (zero-tail 3/4), BEAR_TREND 2/1 (median 1.5 rows /
  0.751h, zero-tail 0/2) — bear closeness always decays
  in-episode and must be caught mid-chain; bull/sideways
  closeness usually is the final measured row. Selftest
  190/190, pre-existing fields identical on frozen 1591 rows,
  suite 14/14 ALL_GREEN alerts=0 (183.79s), equity $96.68.
  K=48, no gate change.

## Episode approach rate (cycle 115, 2026-12-26)
- candidate_funnel ships joint_episode_approach_rate
  {episodes, multi_row_episodes, singleton_episodes,
  improved_episodes, best_at_first_episodes, rate_episodes,
  median_improvement_atr, median_hours_to_best,
  median_rate_atr_per_h, max_rate_atr_per_h} per regime in
  JSON/AR over measured rows only, same 4h chain as cycles
  102-114; rate = (first-best)/hours-to-best, only where
  best_t > start. Measured 1607: BULL_TREND median
  1.486 ATR/h (improvement 0.346 in 0.249h, 3/3 improved),
  BEAR_TREND 0.873, SIDEWAYS_RANGE 0.745 — bull approach is
  fast but stops short; the K40 wall is starting distance,
  not approach speed. Selftest 194/194, pre-existing fields
  identical on frozen 1607 rows, suite 14/14 ALL_GREEN
  alerts=0 (230.48s), equity $96.68. K=48, no gate change.

## Episode approach components (cycle 116, 2026-12-26)
- candidate_funnel ships joint_episode_approach_components
  {episodes, multi_row_episodes, singleton_episodes,
  improved_episodes, clearance_driven_episodes,
  stop_driven_episodes, equal_driven_episodes,
  median_clearance_delta_atr, median_stop_delta_atr,
  binding_at_first, binding_at_best, binding_switch_episodes}
  per regime in JSON/AR over measured rows only, same 4h chain
  as cycles 102-115; components at first and best row, driven =
  larger component delta among improved multi-row episodes.
  Measured 1623: all 9 improved episodes clearance-driven
  (BULL 3/3, BEAR 2/2, SIDEWAYS 4/4), stop-driven 0, median
  stop delta 0.0/-0.044/-0.273 ATR — approach is purely
  market-to-pivot; stop geometry never helps inside episodes.
  Binding clearance 15/15 at first; at best 13/1 stop/1 tie.
  Selftest 198/198, pre-existing fields identical on frozen
  1623 rows, suite 14/14 ALL_GREEN alerts=0 (189.03s), equity
  $96.68. K=48, no gate change.

## Episode path (cycle 117, 2026-12-26)
- candidate_funnel ships joint_episode_path {episodes,
  multi_row_episodes, singleton_episodes,
  median_improvement_steps, median_worsening_steps,
  median_flat_steps, monotonic_episodes, choppy_episodes,
  never_improved_episodes,
  median_largest_single_improvement_atr} per regime in
  JSON/AR over measured rows only, same 4h chain as cycles
  102-116; steps = consecutive measured-row joint deltas.
  Measured 1639: trend approach choppy (BULL multi 3 = 1
  monotonic/2 choppy, median 3 improvement/1 worsening steps,
  largest drop 0.346 ATR; BEAR multi 2 = 0/2), sideways
  monotonic (multi 4 = 3/1, median 1/0 steps, largest drop
  0.486) — a trend near print is a transient dip inside a
  choppy path, not a steady approach end; catch it on the
  print. Selftest 202/202, pre-existing fields identical on
  frozen 1639 rows, suite 14/14 ALL_GREEN alerts=0
  (232.65s), equity $96.68. K=48, no gate change.

## Episode path efficiency (cycle 118, 2026-12-26)
- candidate_funnel ships joint_episode_path_efficiency
  {episodes, multi_row_episodes, singleton_episodes,
  median_gross_movement_atr, median_net_improvement_atr,
  median_efficiency, efficient_episodes, churn_episodes,
  net_worse_episodes} per regime in JSON/AR over measured rows
  only, same 4h chain as cycles 102-117; gross = sum |step
  deltas|, net = first-end, efficiency = net/gross.
  Measured 1655: BEAR_TREND median gross 2.133 ATR, net -1.090,
  efficiency -0.509, net_worse 2/2 — bear movement is churn
  that ends farther than it started; BULL_TREND gross 0.848,
  net +0.346, efficiency 0.330, churn 2/3 efficient 1/3 —
  two-thirds of bull movement is wasted reversing;
  SIDEWAYS_RANGE gross 0.608, net +0.414, efficiency 1.000,
  efficient 3/4 — sideways movement is pure progress.
  Selftest 206/206, pre-existing fields identical on frozen
  1655 rows, suite 14/14 ALL_GREEN alerts=0 (185.15s), equity
  $96.68. K=48, no gate change.

## Episode step asymmetry (cycle 119, 2026-12-26)
- candidate_funnel ships joint_episode_step_asymmetry
  {episodes, multi_row_episodes, singleton_episodes,
  median_improvement_movement_atr,
  median_worsening_movement_atr,
  median_largest_single_worsening_atr,
  improvement_dominant_episodes, worsening_dominant_episodes,
  balanced_episodes} per regime in JSON/AR over measured rows
  only, same 4h chain as cycles 102-118; improvement/worsening
  movement = sum of joint-distance drops/rises between
  consecutive measured rows (their sum = cycle 118 gross).
  Measured 1671: BEAR_TREND improvement 0.522 vs worsening
  1.612 ATR, largest single worsening 1.586, worsening-dominant
  2/2 — one reversal erases ~3x the accumulated gain, bear
  closeness is fragile; BULL_TREND 0.564 vs 0.284,
  improvement-dominant 3/3 — wall is starting distance, not
  reversal fragility; SIDEWAYS_RANGE 0.585 vs 0.000,
  improvement-dominant 3/4. Selftest 210/210, pre-existing
  fields identical on frozen 1671 rows, suite 14/14 ALL_GREEN
  alerts=0 (188.74s), equity $96.68. K=48, no gate change.

## Episode step concentration (cycle 120, 2026-12-26)
- candidate_funnel ships joint_episode_step_concentration
  {episodes, multi_row_episodes, singleton_episodes,
  improvement_episodes, worsening_episodes,
  median_largest_improvement_share,
  median_largest_worsening_share,
  single_jump_improvement_episodes,
  single_jump_worsening_episodes} per regime in JSON/AR over
  measured rows only, same 4h chain as cycles 102-119; share =
  largest single step / that side's total movement, single-jump
  = share >= 0.5. Measured 1687: SIDEWAYS_RANGE improvement
  share median 1.000, single-jump 4/4 — sideways closeness
  arrives in one jump; BULL_TREND 0.701 (single-jump 2/3),
  worsening share 0.785 (2/2); BEAR_TREND 0.640 / worsening
  0.982, single-jump 2/2 both sides — trend movement is mostly
  one jump each way, not a gradual approach a 15m process can
  ride. Selftest 214/214, pre-existing fields identical on
  frozen 1687 rows, suite 14/14 ALL_GREEN alerts=0 (185.94s),
  equity $96.68. K=48, no gate change.

## Jump timing (cycle 121, 2026-12-26)
- candidate_funnel ships joint_episode_jump_timing per regime in
  JSON/AR over measured rows only (placeholder excluded), position
  frac = step index of largest drop/rise / (rows-1), first tie,
  early <=0.5; early reconciles under side episodes under multi.
  Measured 1703: SIDEWAYS_RANGE largest-drop frac median 1.000
  early 0/4 (jump on last step, no row after to react);
  BULL_TREND drop 0.750 early 1/3 vs rise 0.375 early 2/2
  (worsening early, improvement late); BEAR_TREND drop 0.542,
  rise 0.833 early 0/2. Selftest 218/218, pre-existing fields
  identical on frozen 1703 rows, suite 14/14 ALL_GREEN alerts=0
  (199.25s), equity $96.68. K=48, no gate change.

## Post-jump follow-through (cycle 122, 2026-12-26)
- candidate_funnel ships joint_episode_post_jump per regime in
  JSON/AR over measured rows only (placeholder excluded), follow
  = largest drop/rise not on last step, giveback share =
  (end jd - drop-landing jd)/largest_drop, recovery share =
  (rise-landing jd - end jd)/largest_rise, raw medians over
  follow episodes; held/recovered reconcile under follow.
  Measured 1719: BEAR_TREND giveback median 4.536 held 0/2 (bear
  closeness jump gives back ~4.5x itself — a print, not supply);
  BULL_TREND giveback -0.029 held 1/2, rise recovery 1.172
  recovered 2/2 (bull jumps hold, worsening fully recovers);
  SIDEWAYS_RANGE drop-follow 0/4 (jump always last step).
  Selftest 222/222, pre-existing fields identical on frozen 1719
  rows, suite 14/14 ALL_GREEN alerts=0 (227.53s), equity $96.68.
  K=48, no gate change.

## Dwell near episode best (cycle 123, 2026-12-27)
- candidate_funnel ships joint_episode_dwell per regime in
  JSON/AR over measured rows only (placeholder excluded), dwell
  row = jd <= episode best + 0.25 ATR, share = dwell/rows,
  longest consecutive dwell run, medians over multi-row
  episodes; single_print + dwell_ge2 = multi reconciles.
  Measured 1735: BULL_TREND median dwell 2 rows share 0.400,
  dwell>=2 2/3 (bull closeness has a ~2-row actionable window);
  BEAR_TREND single-print 2/2 share 0.225 (best on one print
  only, confirms cycle 122); SIDEWAYS_RANGE dwell 1.5 share
  0.500. Selftest 226/226, pre-existing fields identical on
  frozen 1735 rows, suite 14/14 ALL_GREEN alerts=0 (219.11s),
  equity $96.68. K=48, no gate change.

## Dwell window position (cycle 124, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_window per regime
  in JSON/AR over measured rows only (placeholder excluded),
  dwell row = jd <= episode best + 0.25 ATR (cycle 123),
  position frac = dwell index/(rows-1), span share =
  (last-first+1)/rows, fragmented = span>dwell rows;
  fragmented+contiguous=multi reconciles. Measured 1751:
  BULL_TREND first 0.750, last 1.000, at-end 2/3, contiguous
  3/3 (late single still-open window, little reaction row
  after it); BEAR_TREND first=last 0.542, at-end 0/2 (single
  mid-episode print, gone by end); SIDEWAYS_RANGE first
  0.500, last 1.000, at-start 2/4, at-end 3/4, contiguous
  4/4; no fragmented window anywhere. Selftest 230/230,
  pre-existing fields identical on frozen 1751 rows, suite
  14/14 ALL_GREEN alerts=0 (232.45s), equity $96.68. K=48,
  no gate change.

## Dwell reaction budget (cycle 125, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_reaction per regime
  in JSON/AR over measured rows only (placeholder excluded),
  dwell row = jd <= episode best + 0.25 ATR (cycle 123),
  lead = first dwell idx, reaction = rows-1-last dwell idx,
  exit decay = jd[first post-window row]-best (excluded when
  window closes at end); zero_reaction+reaction_ge1=multi
  reconciles. Measured 1767: BULL_TREND lead 1, reaction 0,
  zero-reaction 2/3 (window closes on last row — no 15m bar
  left inside episode to act); SIDEWAYS_RANGE lead 0.5,
  reaction 0.0, zero 3/4, decay 0.670 ATR; BEAR_TREND lead 2.0,
  reaction 1.5, >=1 in 2/2, decay 1.586 ATR (closeness
  collapses on exit). Selftest 234/234, pre-existing fields
  identical on frozen 1767 rows, suite 14/14 ALL_GREEN
  alerts=0 (228.67s), equity $96.68. K=48, no gate change.

## Dwell depth (cycle 126, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_depth per regime
  in JSON/AR over measured rows only (placeholder excluded),
  dwell row = jd <= episode best + 0.25 ATR (cycle 123),
  excess = jd-best over dwell rows, deep = median excess
  <=0.05 ATR, near-best share = dwell rows excess<=0.05;
  deep+shallow=multi reconciles. Measured 1783: BULL_TREND
  median excess 0.071 ATR, shallow 2/3, near-best 0.5 (window
  marginal, not at best); SIDEWAYS_RANGE 0.049, deep 2/4,
  near-best 0.75; BEAR_TREND 0.0 deep 2/2 but single-print
  dwell — depth trivially perfect, read with length only.
  Selftest 238/238, pre-existing fields identical on frozen
  1783 rows, suite 14/14 ALL_GREEN alerts=0 (273.83s),
  equity $96.68. K=48, no gate change.

## Dwell trajectory (cycle 127, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_trajectory per regime
  in JSON/AR over measured rows only (placeholder excluded),
  dwell row = jd <= episode best + 0.25 ATR (cycle 123),
  delta = last dwell excess - first dwell excess, tightening
  delta < -0.05, loosening > +0.05, flat otherwise (single-dwell
  flat, counted separately); tightening+loosening+flat=multi
  reconciles. Measured 1799: SIDEWAYS_RANGE first 0.099 -> last
  0.0, delta -0.099, tightening 2/4 loosening 0/4 (every
  multi-dwell sideways window tightens onto its best); BULL_TREND
  delta 0.0 split 1/1/1 (no consistent direction inside the
  marginal window); BEAR_TREND flat 2/2 both single-dwell.
  Selftest 242/242, pre-existing fields identical on frozen 1799
  rows, suite 14/14 ALL_GREEN alerts=0 (218.15s), equity $96.68.
  K=48, no gate change.

## Dwell path efficiency (cycle 128, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_path per regime
  in JSON/AR over measured rows only (placeholder excluded),
  total variation = sum |delta dwell excess|, efficiency =
  |net delta|/TV (TV=0 => 1.0), monotonic >=0.9 / mixed
  0.5-0.9 / choppy <0.5; monotonic+mixed+choppy=multi
  reconciles. Measured 1815: efficiency median 1.0 every
  regime, monotonic 3/3 BULL_TREND, 4/4 SIDEWAYS_RANGE, 2/2
  BEAR_TREND (both single-dwell), choppy 0 — no dwell window
  ever round-tripped, cycle 127 signs are real-time paths;
  median TV BULL 0.143 vs SIDEWAYS 0.099 ATR. Selftest
  246/246, pre-existing fields identical on frozen 1815
  rows, suite 14/14 ALL_GREEN alerts=0 (194.46s), equity
  $96.68. K=48, no gate change.

## Dwell persistence (cycle 129, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_persistence per
  regime in JSON/AR over measured rows only (placeholder
  excluded), dwell flag jd <= episode best + 0.25 ATR (cycle
  123), transitions pooled over consecutive row pairs in
  multi-row episodes; persistence = dwell->dwell/(dwell->dwell+
  dwell->exit), entry = non->dwell/(non->dwell+non->non);
  four counts sum to transitions reconciles. Measured 1831:
  persistence BULL_TREND 0.667 (2/3), SIDEWAYS_RANGE 0.667
  (2/3), BEAR_TREND 0.0 (0/2 — single-print dwell always exits
  next row); entry SIDEWAYS 0.667 vs BULL 0.375, BEAR 0.4
  (sideways windows reopen in-episode, bull mostly do not).
  Selftest 250/250, pre-existing fields identical on frozen
  1831 rows, suite 14/14 ALL_GREEN alerts=0 (245.29s), equity
  $96.68. K=48, no gate change.

## Dwell runs (cycle 130, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_runs per regime in
  JSON/AR over measured rows only (placeholder excluded), dwell
  flag jd <= episode best + 0.25 ATR (cycle 123), run = maximal
  consecutive dwell rows, lengths pooled per regime;
  single_run+multi_run <= multi reconciles. Measured 1849:
  median run length BULL_TREND 2 (runs>=2 2/3), SIDEWAYS_RANGE
  1.5 (2/4), BEAR_TREND 1.0 (0/2 — bear window never survives a
  second row); exactly one run per multi-row episode in every
  regime (multi_run 0) — windows never reopen as a second run.
  Crasher fix: FAILURE rows without candle_close_utc crashed
  journal_integrity + supply_pacing; both skip close metrics
  for them now. Selftest 254/254, pre-existing fields identical
  on frozen 1849 rows, suite 14/14 ALL_GREEN alerts=0
  (194.73s), equity $96.68. K=48, no gate change.

## Dwell hazard (cycle 131, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_hazard per regime in
  JSON/AR over measured rows only (placeholder excluded), dwell
  flag jd <= episode best + 0.25 ATR (cycle 123), censored iff run
  reaches episode last row; per age at_risk/exits/censored/hazard.
  Measured 1865: BULL_TREND censored 2/3, hazard age1 0.0 (0/3),
  age2 0.5 (1/2); SIDEWAYS_RANGE censored 3/4, age1 0.0 (0/4),
  age2 0.5 (1/2); BEAR_TREND censored 0/2, age1 hazard 1.0 (2/2).
  Most bull/sideways windows never observably close in-episode —
  pooled run lengths (cycle 130) understate open duration.
  Selftest 258/258, pre-existing fields identical on frozen 1865
  rows, suite 14/14 ALL_GREEN alerts=0 (245.46s), equity $96.68.
  K=48, no gate change.

## Dwell survival (cycle 132, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_survival per regime
  in JSON/AR over measured rows only (placeholder excluded),
  dwell flag jd <= episode best + 0.25 ATR (cycle 123),
  Kaplan-Meier S(a)=prod(1-hazard_i), median survival age,
  restricted mean sum_{a<tau} S(a), tau=max run length.
  Measured 1883: BULL_TREND S(1)=1.0 S(2)=0.5 restricted mean
  2.0 rows (censored 2/3), SIDEWAYS_RANGE same (censored 3/4),
  BEAR_TREND S(1)=0.0 restricted mean 1.0 (censored 0/2).
  Bull/sideways windows always reach a second row in-sample and
  are still 50% open after it; bear is single-print. Selftest
  262/262, pre-existing fields identical on frozen 1883 rows,
  suite 14/14 ALL_GREEN alerts=0 (215.5s), equity $96.68.
  K46 blocked closed 11/200 E=-0.1193R (moved). K=48, no gate
  change.

## Dwell survival CI (cycle 133, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_survival_ci per
  regime in JSON/AR: Greenwood SE per age + normal 95% CI
  clamped [0,1] + max_ci95_width, same ages/censoring as cycle
  132; absorbed S=0 SE 0.0 is degenerate, not certainty.
  Measured 1901: BULL_TREND S(2)=0.5 SE 0.354 CI95 [0,1] width
  1.0 (3 runs); SIDEWAYS_RANGE identical (4 runs); BEAR_TREND
  S(1)=0 CI [0,0] degenerate. The cycle 132 "50% open after
  row 2" carries zero statistical information at current n —
  no reaction budget may be sized from it until runs accrue.
  Selftest 266/266, pre-existing fields identical on frozen
  1901 rows, suite 14/14 ALL_GREEN alerts=0 (244.15s), equity
  $96.68. K=48, no gate change.

## Dwell survival precision (cycle 134, 2026-12-27)
- candidate_funnel ships joint_episode_dwell_survival_precision
  per regime in JSON/AR: target max CI95 width 0.5 (declared,
  not a gate), required runs = ceil(n*(unclamped_width/0.5)^2)
  with SE ~1/sqrt(runs) at fixed hazard/censoring mix;
  degenerate width 0 => met/required None, never claimed met.
  Measured 1917: unclamped width 1.388 BULL_TREND (3 runs,
  required 24, additional 21) and SIDEWAYS_RANGE (4 runs,
  required 31, additional 27); BEAR_TREND degenerate None.
  Dwell survival cannot size a reaction budget until ~8x bull
  runs accrue. Selftest 270/270, pre-existing fields identical
  on frozen 1917 rows, suite 14/14 ALL_GREEN alerts=0
  (235.44s), equity $96.68. K=48, no gate change.

## Dwell precision ETA (cycle 135, 2026-12-28)
- candidate_funnel ships joint_episode_dwell_precision_eta per
  regime in JSON/AR: cycle 134 additional runs converted at the
  observed accrual rate (runs per 1000 regime verdicts and per
  day over span = journal anchor minus first multi-row episode
  start); additional None => ETA None, never 0; basis labels
  same-regime-mix, not a forecast. Measured 1933: BULL_TREND
  5.545/1000, 0.341 runs/day, +21 runs => est. 3,787 regime
  verdicts, ETA 61.6d; SIDEWAYS_RANGE 5.839/1000, 0.481/day,
  +27 => 4,624 verdicts, ETA 56.1d; BEAR_TREND ETA None
  (degenerate). Dwell survival cannot size a reaction budget
  for ~2 months at current supply. Selftest 274/274,
  pre-existing fields identical on frozen 1933 rows, suite
  14/14 ALL_GREEN alerts=0 (259.32s), equity $96.68. K=48, no
  gate change.

## Dwell ETA CI (cycle 136, 2026-12-28)
- candidate_funnel ships joint_episode_dwell_precision_eta_ci per
  regime in JSON/AR: Garwood exact Poisson 95% CI on the cycle
  135 dwell-run accrual rate (chi-square quantile by
  incomplete-gamma bisection, no scipy), ETA CI = additional /
  rate CI inverted; rate lo 0 => ETA upper None, additional
  None => ETA CI None, additional 0 => [0,0]. Measured 1949:
  BULL_TREND rate 0.338/day CI [0.070, 0.987], ETA 62.2d CI95
  [21.3, 301.6]d; SIDEWAYS_RANGE 0.476/day [0.130, 1.220], ETA
  56.7d [22.1, 208.0]d; BEAR None. Point ETA is ~14x uncertain
  at 3-4 runs — plan on the interval. Selftest 278/278,
  pre-existing fields identical on frozen 1949 rows, suite
  14/14 ALL_GREEN alerts=0 (216.49s), equity $96.68. K=48, no
  gate change.

## K46 accrual clock (cycle 137, 2026-12-28)
- k46_pivot_shadow ships gate.accrual_clock in JSON/AR/stdout:
  blocked episode-first CLOSED per day over epoch-to-last-journal-
  close span, ETA to remaining 200-closed, Garwood exact Poisson
  95% CI reused via candidate_funnel poisson_rate_eta_ci (cycle
  136 machinery, no duplicated gamma code). Closed 0 => ETA None,
  remaining 0 => [0,0]; basis labels same-mix not-a-forecast and
  closure-lag undercount. Measured 1965: 11 closed / 7.573d =
  1.453/day CI95 [0.725, 2.599], remaining 189 => ETA 130.1d
  CI95 [72.7, 260.7]d. K46 verdict unreadable before ~mid-Mar
  2027 even at CI upper rate — gate distance is a clock, not
  just a count. Selftest k46 12/12, funnel 278/278, suite 14/14
  ALL_GREEN alerts=0 (248.36s), equity $96.68. K=48, no gate
  change.

## K40 accrual clock (cycle 138, 2026-12-28)
- k40_bull_cell ships gate.accrual_clock + bull_forward_
  candidates/blocked in JSON/AR/stdout: bull episode-first
  CLOSED per day over epoch-to-last-journal-close span, ETA to
  remaining 200, Garwood exact Poisson 95% CI reused via
  candidate_funnel poisson_rate_eta_ci (same shape as K46 cycle
  137). Closed 0 => ETA point None but eta_ci95 lower bound =
  fastest plausible arrival at CI upper rate. Measured: 0 closed
  / 7.823d = 0.0/day CI95 [0.0, 0.472], remaining 200 => ETA
  None, CI95 [424.1, None] days. K40 verdict unreachable in any
  planning horizon at same mix; binding constraint is candidate
  supply (0 bull forward candidates, 13 blocked) — only
  supply-changing owner decisions (universe expansion / real
  derivatives, each resetting epoch) move the clock. Selftest
  k40 11/11, suite 14/14 ALL_GREEN alerts=0 (289.45s), equity
  $96.68. K=48, no gate change.

## K48 accrual clocks (cycle 139, 2026-12-28)
- k48_bias_shadow ships review_clock (unlocked episodes -> 20) and
  k49_supply_clock (unlocked BULL LONG -> 5) in JSON/AR/stdout,
  Garwood exact Poisson 95% CI via candidate_funnel
  poisson_rate_eta_ci (same shape as K40/K46 cycles 137-138).
  Measured 2013: unlocked 1/20 at 0.132/day over 7.573d span =>
  ETA 143.9d CI95 [25.8, 5683.2]d — the 14-day review trigger
  fires long before 20 episodes; K49 supply 1/5 => ETA 30.3d
  CI95 [5.4, 1196.5]d. n=1 point ETAs are near-uninformative;
  plan on intervals, schedule no K49 decision from them.
  Selftest k48 17/17, pre-existing fields identical, suite 14/14
  ALL_GREEN alerts=0 (234.01s), equity $96.68. K=48, no gate change.

## MaFin Stage B accrual clock (cycle 140, 2026-12-28)
- equity_tracker ships stage_b_clock in equity_100.json/AR/stdout:
  MaFin-original closed GO trades toward the headline 200 gate per
  day over first-to-last journal candle_close span, ETA to
  remaining, Garwood exact Poisson 95% CI via candidate_funnel
  poisson_rate_eta_ci (same shape as K40/K46/K48 cycles 137-139),
  plus last_closed_exit_utc + days_since_last_close. Measured
  2029: 3/200 in 10.688d = 0.281/day CI95 [0.058, 0.820],
  remaining 197 => ETA 701.8d CI95 [240.1, 3403.2]d; last close
  2026-12-21, drought 7.185d. Even CI-upper rate puts the gate
  ~8 months out — GO supply is the binding constraint, only
  supply-changing owner decisions (universe/derivatives, epoch
  reset) move it. Selftest 9/9, pre-existing fields identical,
  suite 14/14 ALL_GREEN alerts=0 (262.33s), equity $96.68. K=48,
  no gate change.

## FAILURE event summary (cycle 141, 2026-12-28)
- journal_integrity ships failure_summary in JSON/AR: FAILURE rows
  grouped into events (gap <=120s; incidents double-log as
  same-second pairs), last_failure_utc + hours since (anchor =
  max journal ts_utc), rows/events in last 24h, error-class split
  all-history + 24h. Diagnostic only, no new alert. Measured
  2047: 10 rows = 5 events, last 2026-12-28T11:15:31Z (1.52h
  before anchor; 11:15Z slots backfilled 11:32Z lag 17.4m), 24h
  3 events/6 rows, error classes HTTPError 6 / RuntimeError 2 /
  RemoteDisconnected 2 (24h HTTPError 5/6 rows — recurring OKX
  403 cluster was invisible behind 100% backfilled coverage).
  Selftest PASS, pre-existing fields identical on frozen 2047
  rows, suite 14/14 ALL_GREEN alerts=0 (306.95s), equity $96.68.
  K=48, no gate change.

## FAILURE recovery cost (cycle 142, 2026-12-28)
- journal_integrity ships failure_recovery in JSON/AR: per FAILURE
  event (<=120s grouping, cycle 141), recovery_min = event start to
  later of first non-FAILURE BTCUSDT/ETHUSDT rows after event end;
  backfill_lag_min = missed slot floor15(event start) to later of
  earliest post-event non-FAILURE rows for that slot (both symbols;
  pre-existing slot rows excluded). Diagnostic only, no new alert.
  Measured 2065: 6/6 events recovered, recovery median 15.91m /
  max 23.72m / last 15.76m; 6/6 slots backfilled, lag median
  17.13m / max 39.98m / last 16.87m. Recent OKX 403 events cost
  ~one 15m slot each, but 4 events/24h puts ~4 slots/day at risk
  at current cadence — coverage alone hid both numbers. Selftest
  PASS, pre-existing fields identical on frozen 2065 rows, suite
  14/14 ALL_GREEN alerts=0 (363.99s), equity $96.68. K=48, no gate
  change.

## Data-caveats summary (cycle 143, 2026-12-28)
- journal_integrity ships caveats_summary in JSON/AR: rows with
  data_caveats, distinct strings, token flags (funding_present /
  derivatives_empty / taker_neutral / basis_synthetic_zero /
  binance_geo_blocked) with shares, actionable (WAIT/GO) degraded
  count/share, 24h degraded share, first/last degraded ts.
  Diagnostic only, no alert/gate change.
- Measured 2083: 2083/2083 rows carry the SAME caveat string —
  derivatives empty, taker neutral 0.5, basis synthetic zero on
  100% of rows, including 48/48 actionable (45 WAIT + 3 TACTICAL
  GO) and 202/202 in last 24h, since 2026-12-17T18:37Z. The entire
  MaFin-original forward sample was judged on degraded derivatives;
  funding is the only live derivatives input. Wiring real feeds
  (available per cycle 52 audit) changes candidate population =
  new K + epoch reset, owner decision, not taken. Selftest PASS,
  pre-existing fields identical on frozen 2083, suite 14/14
  ALL_GREEN alerts=0 (245.96s), equity $96.68. K=48, no gate change.

## STAND ASIDE reason summary (cycle 144, 2026-12-28)
- journal_integrity ships reason_summary in JSON/AR: fixed blocker
  tokens substring-counted in key_reason (row may carry >1), share
  of STAND ASIDE, WAIT counts, 24h, per-regime top blocker.
  Diagnostic only, no alert/gate change.
- Measured 2099: STAND ASIDE 2037 (97.05%), 0 unknown blocker;
  NO_ELIGIBLE_CANDIDATES_OR_BUDGET 1630 (80.02%, 187/191 last
  24h), BELOW_MIN_NET_LCB 407 (19.98%), CRITIC_VETO 316 (15.51%),
  GEMINI_HAZARD_VETO 26; WAIT = TIMING_PIVOT_FAIL 43/45 +
  DEGRADED_ENGINE_TIMEOUT 2. NO_ELIGIBLE is top in every regime
  but only 359/704 in SIDEWAYS_RANGE vs 504/523 BULL, 390/399
  BEAR — candidate generation/budget is the first supply
  bottleneck, LCB second. Threshold change = new K/epoch, owner
  decision, not taken. Selftest PASS, pre-existing fields
  identical on frozen 2099, prefix md5 invariant; suite 10/14
  alerts=0, 4 steps OKX 403/RemoteDisconnected (retried, external),
  equity $96.68. K=48, no gate change.

## Optimizer agreement summary (cycle 145, 2026-12-28)
- journal_integrity ships agreement_summary in JSON/AR: regex
  "N% Agreement" from key_reason, by verdict/regime/symbol, 24h,
  >=70% / <40% shares. Diagnostic only, no alert/gate change.
- Measured 2115: Agreement on 2053/2115 rows, ALL STAND ASIDE
  (2053/2053), actionable WAIT/GO 0/48 — consensus for acting vs
  standing aside is not comparable from the journal (blind spot).
  SA median 58%, mean 56.51%, >=70% 16.71%, <40% 12.86%, 24h
  median 66% (n=193). Regime medians: BULL_TREND 44% (n=523) vs
  BEAR_TREND 68% (n=399), CHOP 61%, SIDEWAYS 59% — least
  consensual standing aside in BULL, the K40 cell (hypothesis).
  Selftest PASS, pre-existing fields identical on frozen 2115,
  prefix md5 bf5b1ed8... invariant, suite 14/14 ALL_GREEN
  alerts=0 (285.38s), equity $96.68. K=48, no gate change.

## Actionable recency (cycle 146, 2026-12-29)
- journal_integrity.py ships actionable_recency (WAIT/TACTICAL
  GO/GO with candle_close, anchor = max close): overall/WAIT/GO +
  per-symbol/per-regime count, last close, hours_since; historical
  gap median/max; drought share of max gap. Diagnostic only.
- First reading (2131 verdicts): actionable 49 last 1.75h, GO
  drought 187.75h, BULL actionable 37.25h stale, gaps median
  0.5h max 45.25h. Selftest PASS, suite 14/14 ALL_GREEN
  alerts=0, equity $96.68. K=48, no gate change.

## Actionable direction mix (cycle 147, 2026-12-29)
- journal_integrity.py ships direction_summary (actionable
  LONG/SHORT/None overall + by verdict/regime/symbol, 24h mix,
  LONG/SHORT recency, anchor max candle_close). Diagnostic only.
- First reading (2147 verdicts): actionable SHORT 30/LONG 18;
  direction regime-locked (BULL=LONG 18/18, else SHORT 30/30);
  all 3 GO SHORT, all stopped; BTC never LONG actionable; LONG
  39.25h stale. K40 LONG supply = drought behind GO drought.
  Selftest PASS, suite 14/14 ALL_GREEN alerts=0, equity $96.68.
  K=48, no gate change.

## Actionable session mix (cycle 148, 2026-12-29)
- journal_integrity.py ships session_summary (per UTC hour + 6h
  buckets rows/actionable/rate/share, top-2 hours, zero hours,
  GO hours, LONG per bucket). Diagnostic only.
- First reading (2163 verdicts): 10-11 UTC = 16/50 actionable
  (32%, rate 9.20%); 18-23 UTC = 3/50 (6%, rate 0.53%, LONG 0)
  despite most rows; 06-11 holds 11/18 LONG. MINED pattern
  (24 bins, n=50) = hypothesis only; session gate = new K +
  forward test, owner decision, not taken. Selftest PASS,
  suite 14/14 ALL_GREEN alerts=0 (275.47s), equity $96.68.
  K=48, no gate change.

## WAIT pivot-clearance distribution (cycle 149, 2026-12-29)
- journal_integrity.py ships clearance_summary (WAIT bands/near
  share/median by regime+symbol, GO clearances, 24h).
  Diagnostic only.
- First reading (2179 verdicts): WAIT median -1.2694 ATR,
  near-miss (>-0.5) 8/45 = 17.78%; SIDEWAYS 0/16 near (median
  -2.1543), BTC 0/7 near, BULL 5/18, BEAR 3/10. Timing gate not
  binding for most WAIT supply; distance/quality is. Gate change
  = new K + forward test, owner decision, not taken. Selftest
  PASS, suite 14/14 ALL_GREEN alerts=0 (292.44s), equity $96.68.
  K=48, no gate change.

## Volatility ATR% summary (cycle 150, 2026-12-29)
- journal_integrity.py ships volatility_summary (atr14_15m/price
  *100: overall/by symbol/by regime/actionable vs STAND ASIDE,
  bands, latest per symbol vs own median, 24h). Diagnostic only.
- First reading (2195 verdicts, ATR% on 2054): overall median
  0.4201%; BTC 0.3898% vs ETH 0.4555%; actionable 0.4896% vs
  STAND ASIDE 0.4193%; SIDEWAYS 0.3474% lowest vs trend/chop
  0.47-0.50%; latest both symbols ~0.67x median (low-vol pocket).
  K40 BULL cell = high-volatility cell (hypothesis). Vol gate =
  new K + forward test, owner decision, not taken. Selftest PASS,
  suite 14/14 ALL_GREEN alerts=0 (263.78s), equity $96.68.
  K=48, no gate change.

## Planned-risk summary (cycle 151, 2026-12-29)
- journal_integrity.py ships planned_risk_summary (actionable
  WAIT/GO with entry/stop: stop% of entry, TP1/TP2 R medians,
  implied notional at 1% risk vs 3x cap, cost drag R at
  0.07%/side and 1.5x friction, funding/gap excluded; overall/
  by verdict/by regime/by symbol + stop% bands). Diagnostic only.
- First reading (2211 verdicts, 48/50 plans): stop median
  1.1077% (0.6721-2.3021), TP1 0.8037R / TP2 1.75R, notional
  median 0.9027x, cap binds 0/48; cost drag median 0.1264R,
  0.1896R at 1.5x. BULL_TREND stop 0.8233% / drag 0.2551R at
  1.5x vs BEAR 0.1614R — K40 cell pays highest friction share
  (hypothesis, n=18). SIDEWAYS/BTC stop% template-tight ~1.107%.
  Sizing/cost change = new K + forward test, owner decision,
  not taken. Selftest PASS, pre-existing identical on frozen
  2211, suite 14/14 ALL_GREEN alerts=0 (315.8s), equity $96.68.
  K=48, no gate change.

## Entry-distance summary (cycle 152, 2026-12-29)
- journal_integrity.py ships entry_distance_summary (actionable
  WAIT/GO with entry/price/ATR: dist % signed/abs + ATR medians,
  pullback/chase/at_price sides, ATR bands; overall/by verdict/
  by regime/by symbol/by direction). Diagnostic only.
- First reading (2227 verdicts, 46/50): bimodal — bands <0.5 ATR
  29, 0.5-1 zero, 1-2 12, >=2 5. BULL 18/18 pullback median
  0.2394 ATR (0.2133-0.2767 template), BEAR at/near price max
  0.1081, SIDEWAYS 16/16 chase median 1.5718 ATR, BTC 7/7 chase
  median 2.0466. Chase supply = sideways/short supply
  (hypothesis). Entry change = new K + forward test, owner
  decision, not taken. Selftest PASS, pre-existing identical on
  frozen 2227, suite 14/14 ALL_GREEN alerts=0 (309.63s), equity
  $96.68. K=48, no gate change.

## Target-distance summary (cycle 153, 2026-12-29)
- journal_integrity.py ships target_distance_summary (actionable
  WAIT/GO with entry/ATR/target: TP1/TP2 distance ATR+% medians,
  TP1 share of TP2, signal-price->TP2 travel, TP2 ATR bands;
  overall/by verdict/by regime/by symbol/by direction).
  Diagnostic only.
- First reading (2243 verdicts, 46/50): TP2 median 4.8914 ATR
  (2.4939-7.2937, none <2), TP1 2.2459 ATR, TP1 share 0.47
  template (BULL 0.498). TP2 % template-flat ~1.88% but ATR
  travel regime-split: BULL 3.3225 vs SIDEWAYS 5.7791 ATR;
  total travel LONG 3.0976 vs SHORT 6.7368 ATR, BTC 7.7151 vs
  ETH 4.6036. Target change = new K + forward test, owner
  decision, not taken. Selftest PASS, pre-existing identical on
  frozen 2243, suite 14/14 ALL_GREEN alerts=0 (348.88s), equity
  $96.68. K=48, no gate change.

## Entry-zone summary (cycle 154, 2026-12-29)
- journal_integrity.py ships entry_zone_summary (actionable
  WAIT/GO with entry/ATR/parseable zone: width ATR/%/R medians,
  entry_pos, midpoint offset, fill_cost_r vs journalled entry,
  width bands; overall/by verdict/by regime/by symbol/by
  direction). Diagnostic only.
- First reading (2259 verdicts, 46/50): width median 0.2264 ATR
  (0.1626-0.3244), entry on low edge 46/46 (entry_pos 0.0,
  never the midpoint paper fills use). Midpoint fill cost LONG
  +0.0722R vs SHORT -0.0273R — convention taxes K40 LONG cell
  ~2.6x the SHORT subsidy (BULL width_r 0.1444 vs SIDEWAYS
  0.0545). Fill/zone change = new K + forward test, owner
  decision, not taken. Selftest PASS, pre-existing identical on
  frozen 2259, suite 14/14 ALL_GREEN alerts=0 (290.25s), equity
  $96.68. K=48, no gate change.

## Plan-geometry summary (cycle 155, 2026-12-29)
- journal_integrity.py ships plan_geometry_summary (actionable
  WAIT/GO with direction + numeric entry/stop/tp1/tp2: stop/TP
  side checks, TP order, entry-in-zone, rr_tp2 vs entry-based
  recomputation; overall/by verdict/by regime/by symbol/by
  direction). Diagnostic only.
- First reading (2275 verdicts, 48/50): geometry perfect 48/48
  (sides/order/zone), but rr_match 0/48 vs entry-based RR
  (diff median +0.0754, BULL/LONG -0.1966, BEAR +0.1942).
  Post-hoc: rr_tp2 is zone-midpoint based (48/48 within 0.01)
  — planned RR already prices midpoint fill. Next: freeze
  rr_match_midpoint into the summary. Selftest PASS,
  pre-existing identical on frozen 2275, suite 14/14 ALL_GREEN
  alerts=0 (327.62s), equity $96.68. K=48, no gate change.

## RR midpoint convention monitor (cycle 156, 2026-12-29)
- journal_integrity.py plan_geometry_summary ships
  rr_match_midpoint + rr_diff_midpoint median/min/max per group
  and rr_convention {midpoint_only, entry_only, both, neither,
  measurable_rows} overall. Diagnostic only.
- First reading (2291 verdicts, 48 measurable): midpoint_only
  48/48, diff median -0.0001 (-0.0047..+0.0047); entry-based
  rr_match 0/48. rr_tp2 basis is zone midpoint — planned RR
  prices the midpoint paper fill; a convention change now
  surfaces as a count shift. Plan/fill change = new K + forward
  test, owner decision, not taken. Selftest PASS, pre-existing
  identical on frozen 2291, suite 13/14 alerts=0 (funnel step
  timeout under VM load 23; standalone PASS), equity $96.68.
  K=48, no gate change.

## TP1 template monitor (cycle 157, 2026-12-29)
- journal_integrity.py plan_geometry_summary ships tp1_rr_entry +
  tp1_rr_midpoint median/min/max per group, tp1_rr_midpoint_n and
  tp1_template_clusters (round(tp1_rr_midpoint,2) counts) overall.
  No rr_tp1 is journalled; TP1 banks 50% + breakeven stop in the
  paper tracker. Diagnostic only.
- First reading (2307 verdicts, 48 measurable): clusters 0.80x19 /
  0.85x19 (really 0.8465..0.8470) / 0.95x7 / 0.81x1 / 0.93x2;
  medians BULL_TREND 0.8000, SIDEWAYS_RANGE 0.8467 template-exact,
  BEAR_TREND 0.9497. TP1 is a regime template, not a market level;
  entry-based median 0.8037R hid it (BULL entry 0.9301 vs
  midpoint 0.8000). Template/plan change = new K + forward test,
  owner decision, not taken. Selftest PASS, pre-existing identical
  on frozen 2307, suite 14/14 ALL_GREEN alerts=0 (274.45s),
  equity $96.68. K=48, no gate change.

## OKX feed block (cycle 158, 2026-12-31)
- Journal stale since 2026-12-29T22:15Z is a feed block, not a
  runner bug: OKX public API returns HTTP 403 from this VM on
  every endpoint/header variant (aws.okx.com remote-closed);
  v17 fetch_errors 12/12, engine build_bundle FAILURE, equity/
  k40 fetches fail the same way. FAILURE rows keep staleness
  alerts quiet but measurement is NOT resumed — judge by verdict
  mix, not last-row age. Probes 2026-12-31: Binance 451, Bybit
  403, Kraken 200, Coinbase 200. Feed switch = candidate-
  population change = new K + K40/K46/K48 epoch reset, owner
  decision only; never silently swap candle source.

## Journal revived, Coinbase POC gap (cycle 160, 2026-12-31)
- OKX throttling lifted 2026-12-31 evening: runner (venv python
  ~/workspace/ai-forecast-audit/venv/bin/python — system python3
  lacks httpx and dies at orchestrator import before journalling)
  wrote 8 STAND ASIDE verdicts, journal alive on original feed,
  no K49 switch needed. Dec 29 22:15Z -> Dec 31 18:15Z hole is
  permanent (catchup cap 4 slots/symbol); never backfill it.
- journal/feed_coinbase.py POC (not wired): 31d fetch 2968 bars/
  symbol, schema == OKX row, but real 105-min Coinbase hole
  2026-12-19T16:15-18:00Z both symbols failed the frozen 0-gap
  gate. Any future K49 must declare gap handling up front.

## Gap ledger (cycle 161, 2026-12-31)
- journal/gap_ledger.py (read-only, non-K): per-symbol missing 15m
  slots interior+tail, gap episodes, lost-candidate upper bound =
  missing x observed (WAIT+GO) rate (bound, not evidence). First
  reading: 389 slots missing, largest 175/symbol (Dec29 22:30Z ->
  Dec31 18:00Z), bound 8.37. The 15m loop runs only when a PDCA
  cycle runs it; inter-cycle hours lose slots beyond cap-4 catch-up.
  Cap widening rejected for now: bundle funding/basis are
  current-time fields, wider backfill widens contamination.

## Gap ledger in CHECK suite (cycle 162, 2027-01-01)
- check_runner.py STEPS = 15, gap_ledger last (after journal_integrity):
  permanent 15m slot loss refreshed + visible every CHECK cycle, not
  only on manual run. Selftest asserts last/15 steps. Live 15/15
  GREEN_WITH_ALERTS (gap residue only), signals md5 invariant. K=48.

## Closed-candle disk cache (cycle 164, 2027-01-01)
- equity_tracker.fetch_1m persists CLOSED 1m rows to
  journal/candle_cache_1m.json (forming never cached, atomic replace,
  corrupt = plain fetch, PDCA_NO_DISK_CACHE=1 opt-out); partial cover
  fetches head/tail gaps only. Separate CHECK processes (wait_cf/k40/
  k46) stop re-paging identical immutable history: live cold 12.07s ->
  warm 0.04s, identical rows. Selftest 14/14. Verify step-time
  collapse in next suite. K=48, no gate change.

## Candle cache hole heal (cycle 168, 2027-01-01)
- equity_tracker._fetch_1m_raw pages after=end_ms+1 (OKX after is
  exclusive; aligned end candle was dropped). fetch_1m disk branch
  heals interior missing-minute runs + aligned-hi endpoint hole by
  fetching exactly those ranges. Live BTC hole 2027-01-01
  02:02+02:03Z healed (20168->20170 rows, gaps 0); selftest 18/18;
  no metric moved. Genuinely absent OKX minutes re-probe once per
  process. K=48, no gate change.

## Atomic equity state (cycle 170, 2027-01-01)
- equity_tracker writes STATE/REPORT via _atomic_write (tmp+replace);
  _load_prev_state tolerates missing/corrupt/non-dict ({} + declared
  print, rebuild from signals.jsonl, closed alerts may re-fire once).
  A mid-write kill no longer truncates equity_100.json into a permanent
  load crash. Selftest 23/23, live $96.68 unchanged, suite 15/15. K=48.

## Corrupt-line tolerant journal readers (cycle 172, 2027-01-01)
- candidate_funnel.py + gap_ledger.py parse signals.jsonl via
  parse_signals() -> (rows, unparsable_count): a truncated tail line
  (kill mid-append) is a counted, alerted skip (unparsable_lines in
  JSON), never a CHECK crash and never silent. check_status already
  alerts on unparsable lines. K=48, no gate change.

## Suite-wide corrupt-line tolerance (cycle 173, 2027-01-01)
- journal_integrity, k48_bias_shadow, payoff_template_audit,
  supply_pacing, pivot_margin_audit join candidate_funnel/gap_ledger:
  parse_signals() -> (rows, unparsable_count), unparsable_lines in
  output JSON + ALERT when >0. No CHECK reader crashes on, or silently
  drops, a truncated signals.jsonl line. K=48, no gate change.

## No silent journal skips anywhere in CHECK (cycle 174, 2027-01-02)
- k40_bull_cell, k46_pivot_shadow, wait_counterfactual were the last
  CHECK readers skipping unparsable signals.jsonl lines silently
  (try/except: continue). Now parse_signals() -> (rows, bad) with
  unparsable_lines in output JSON + ALERT when >0, same law as cycles
  172-173. Selftests 12/12, 13/13, 9/9; suite 15/15 ALL_GREEN. K=48.

## Equity ledger counted skip (cycle 175, 2027-01-02)
- equity_tracker.main() was the last silent-skip signals.jsonl reader
  (15m DO run, not a CHECK suite step): unparsable lines vanished via
  try/except: continue, so a truncated GO line would shrink the $100
  paper balance untraced; non-dict JSON crashed d.get(). Now
  parse_signals() -> (rows, bad), ALERT when >0, unparsable_lines in
  equity_100.json. Selftest 24/24, live bad=0 $96.68, suite 15/15. K=48.

## Dedup guard counted skip (cycle 176, 2027-01-02)
- run_pdca_15m.already() was the last silent-skip signals reader (DO
  path, not CHECK suite): unparsable lines vanished, so a truncated
  slot verdict silently re-journalled as duplicate; non-dict JSON
  crashed the DO run. _signals_rows() -> (rows, bad), ALERT once per
  process when bad>0. Selftest PASS, live bad=0, suite 15/15. K=48.

## Non-dict line counted skip (cycle 177, 2027-01-02)
- Every signals.jsonl reader (10 parse_signals + check_status inline,
  joining equity_tracker c175 + run_pdca_15m c176) counts non-dict JSON
  as bad with the existing ALERT; a 42/"x"/[1] line can no longer crash
  CHECK on r.get(). Selftests PASS, suite 15/15 ALL_GREEN, md5 invariant.
  K=48, no gate change.

## Proximity history counted skip (cycle 178, 2027-01-02)
- v17_proximity parse_history() -> (rows, bad): unparsable/non-dict/
  key-missing v17_proximity_history.jsonl lines counted + ALERT +
  unparsable_lines in V17_PROXIMITY.json; bare json.loads list-comp
  crashed the CHECK step on a truncated tail. Selftest 7/7, suite
  15/15 ALL_GREEN. K=48, no gate change.

## Pivot upstream JSON counted skip (cycle 179, 2027-01-02)
- pivot_margin_audit load_waits() -> (valid, malformed, error):
  missing/truncated/non-dict WAIT_COUNTERFACTUAL.json degrades to
  ALERT + empty waits + NO_DATA verdict; malformed wait rows and
  signals rows missing ts_utc counted in PIVOT_MARGIN_AUDIT.json.
  Bare json.load/cf["waits"]/s["ts_utc"] crashed the CHECK step.
  Selftest 14/14, live audit identical, suite 15/15 ALL_GREEN. K=48.

## Timing upstream equity counted skip (cycle 180, 2027-01-02)
- timing_outcomes load_closed() -> (valid, malformed, error):
  missing/truncated/non-dict equity_100.json degrades to ALERT +
  empty closed + NO_DATA verdict; malformed trade rows counted in
  TIMING_OUTCOMES.json. Bare json.loads/t["status"] crashed the CHECK
  step (6 probe crash modes). Selftest 12/12 (new), live timing
  identical, suite 15/15 ALL_GREEN. K=48.

## Stage B pacing state guard (cycle 181, 2027-01-02)
- stage_b_pacing load_state(): truncated/non-dict/malformed v17 state
  degrades to ALERT + NO_DATA + upstream_state_error, never crashes
  the CHECK step. Selftest 7/7, live identical, suite 15/15 ALL_GREEN.
  Every CHECK upstream reader now counted+alerted. K=48.

## Alert surface corrupt-upstream guard (cycle 182, 2027-01-02)
- check_status load_json() dict-or-None; equity unreadable alerts
  (was silent {}); malformed trades/runner counters/integrity fields
  degrade counted, parse_ts non-str -> None. 11 probe crash modes
  closed; selftest 19/19, live identical. Post-patch suite hit OKX
  403 on 3 unrelated steps (external). K=48, no gate change.

## Suite runner spawn-error guard (cycle 183, 2027-01-02)
- check_runner run_steps(): OSError/UnicodeDecodeError recorded as
  failed step (SPAWN_ERROR + ALERT), suite continues and writes fresh
  STEP_FAILURE instead of crashing over a stale ALL_GREEN
  CHECK_SUITE.json; check_status alerts forwarded only when a list
  (string char-split / dict keys closed). Selftest 16/16, suite
  15/15 ALL_GREEN alerts 0. K=48, no gate change.
