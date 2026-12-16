# Bull Pod v1 — Frozen Preflight (prepared 2026-12-16, awaiting owner go)

## Why this exists
The sell-for-$1M plan and the trading plan share one first step: prove (or kill)
the only positive cell found so far. This sheet freezes the test BEFORE it runs,
so the result cannot be tuned into a pass.

## Honesty constraint (critical)
The existing 746d × 12-symbol OKX 15m dataset was already mined in Phase 2
(optimizer cell = bull-trend +6.08R / 37 trades, t≈0.4, DSR 0). Any retest on
the same window is **validation, not pure out-of-sample proof**, no matter how
frozen the rules are. Therefore:
- Stage A (this backtest): can KILL the idea or earn a forward test. It cannot
  by itself authorize live money or selling signals.
- Stage B (forward paper, untouched future data, ≥200 trades): the actual
  proof gate. Only Stage B passing unlocks micro-live and product claims.

## Frozen rules (no changes after first run; any change = new K trial, logged)
- Permission: Gemini regime = BULL_TREND only. All other regimes: flat.
- Entry: Jayce HTF POI + direction-aware PAC (patched version only).
- Payoff gate: planned payoff ≥4× or no trade. No fixed tight TP that caps tails;
  trail after +2R.
- Loss compression: hard stop risk = R_pod ≡ 0.25% of equity (definition fixed);
  scratch/invalidation exit target ≈0.25–0.40 R_pod (wallet median loss 0.088%
  of account is the benchmark, not a promise).
- Time stop: 24h. Tiered pressing only on winners, never averaging losers.
- Universe first: BTC/ETH (HYPE only if data quality verified); alts are a
  separate later trial, not mixed in to inflate trade count.
- Step: 4h evaluation (12h starved the sample: 84 trades/2y in Phase 2).
- Costs in-sim from trade #1: 1.5× friction + historical funding + gap-through-stop.
  Friction check: Cost_R = round-trip friction % / stop width %; a 0.25%
  friction on a 1% stop = 0.25R and kills a 0.20R edge — wide-enough stops only.
- Correlation cap: max aggregate open risk 1.0% across concurrent positions.
- Pod stops: −5R from pod high-water = halve risk; −7.5R = disable + audit.
  (At payoff 6.7× an 8-loss streak is expected every ~17 trades, so R_pod
  definition + scratching are what keep the pod from killing itself.)

## Trial accounting
- Log K = every variant ever tested (Phase 1 + Phase 2 + this). DSR uses true K.
- One frozen run first. No parameter grid. A failed run may spawn ONE redesigned
  hypothesis with a written mechanism, counted as a new trial.

## Pass / kill criteria (Stage A)
Pass to forward paper only if ALL hold:
1. ≥200 trades (if the frozen rules produce fewer, that is a result, not a
   reason to loosen rules mid-test).
2. Net E[R] ≥ +0.15R at payoff ≈4× (≥ +0.20R if realized payoff ≈6.7×),
   after costs + funding + gaps. (E>0 alone is NOT a pass — at N=200 it
   cannot clear DSR≥0.65 honestly.)
3. DSR ≥ 0.65 with true K; PF ≥ 1.3; realized payoff ≥4×.
4. No single regime/symbol cell bleeding worse than −5R; removing top-3
   winners still leaves E[R] > 0 (tail-fragility check; top-5 = 81% of
   profit in the calibration wallet).
5. Max single-trade realized loss ≤1.0% of equity at 0.25% planned risk.
Kill/pivot: two frozen failures (Stage A or B) → sell tools/education
(regime dashboard, risk engine, masters library), never signals.

## Deliverable of the run
Report in repo: trades, win%, E[R], PF, maxDD, by-symbol/by-regime cells,
DSR with K stated, friction sensitivity (1×/1.5×/2×), top-winner removal,
and a plain verdict: PASS-TO-FORWARD / KILL / INCONCLUSIVE-SAMPLE.
Numbers published win or lose (public track record starts here — that record
is itself the core asset in the sell-for-$1M plan).
