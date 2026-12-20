# PDCA Cycle 44 Preflight — frozen BEFORE testing (2026-12-20 10:54 EET)
Skills: btc-trading-masters + quant-strategy-audit + thinking-project-pipeline.
Non-K bookkeeping/tooling. K stays 39. Paper only, Stage B v17 0/200.

## CHECK evidence (this cycle, v17 ran first, order cycle 43)
- v17 primary: new closed 4H bar 2026-12-20T04:00Z, 0 signals, 0 open,
  0 closed, cum pod-R 0.0. Stage B 0/200, edge NOT proven.
- 471 verdicts (459 STAND ASIDE / 2 TACTICAL GO / 10 WAIT), equity $97.78
  (-$2.22, 2 closed, 0 open), check_status alerts [].
- WAIT cf: 7 closed/7 wins, +2.168R per-signal / +0.632R per-episode,
  3 episodes NOT evidence; cf_stale_open=2 (ages 30.4/30.2h, provisional
  -$0.33/-$0.43); episode-2 open +$0.49 provisional.
- Integrity post-fix: coverage 100%/100% (79/79), lag median 1.96m /
  p95 3.74m / max 7.71m; legacy rows 32, clears after 12:45Z.
  Proximity: none NEAR, LTC LONG nearest 1.671 ATR (was 1.774);
  history rows=24 bars=2 near=0.
- Something better? YES — gate distance is reported only as "0/200".
  STAGE_B_V17.md states Stage A rate 87 fills/746d = 42.6/yr and
  "200 in ~4.7 years" as static prose, but nothing measures live pacing:
  elapsed since adoption, expected fills by now under the Stage A rate,
  whether 0-so-far is normal or behind, or projected milestone dates
  (30/50/100/200). Without that, every cycle repeats 0/200 with no way
  to judge silence, and the owner cannot price the wait (or a parallel
  POC) against a date. Proximity history (cycle 42) gives the NEAR
  denominator; pacing gives the calendar denominator.

## PLAN (one step, frozen)
1. New read-only `journal/stage_b_pacing.py`: reads turtle_v17_state.json
   (adopted_primary_utc, closed_trades, open/shadow counts), no network,
   no state/journal writes. Writes STAGE_B_PACING.json + _AR.md.
2. Frozen constants from STAGE_B_V17.md: Stage A 87 fills / 746 days
   (rate 0.1166/day, 42.6/yr), gate 200 closed. Labelled Stage-A-derived,
   NOT a promise; backtest-positive != edge-proven.
3. Outputs: elapsed_days since adoption; expected_fills_lambda =
   rate x elapsed; Poisson P(observed fills <= actual) with fills =
   closed+open (shadow excluded, cap-skipped are not fills);
   projected dates for 30/50/100/200 closed at Stage A rate from
   adoption, and remaining-days/date to 200 from now at that rate;
   observed rate only when elapsed >=30d AND closed >0, else null
   ("not estimable yet" — never divide 0 into an infinite ETA).
4. Frozen verdict (display only, NO alert): lambda <5 =>
   TOO_EARLY_TO_JUDGE; else Poisson p<=0.05 => BEHIND_STAGE_A_PACE,
   p>=0.95 => AHEAD, else ON_PACE. No threshold/gate change.
5. Wire into PDCA_LOOP CHECK order after v17_proximity.

## Acceptance (frozen)
- `--selftest` synthetic exact cases: lambda/Poisson/projection dates
  for known inputs; TOO_EARLY/BEHIND/ON_PACE branches; observed-rate
  null rule; shadow excluded from fills.
- Live run matches hand arithmetic from state file; signals/equity/
  v17-state/v17-journal md5 identical before/after; re-run idempotent
  except generated_utc.
