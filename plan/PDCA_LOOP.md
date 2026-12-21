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
