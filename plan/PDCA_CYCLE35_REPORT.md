# PDCA Cycle 35 — Owner v17 decision, repairs, backtest, K38/K39
Skills: btc-trading-masters + quant-strategy-audit + entry-timing-masters
+ bounded-hill-climbing. Preflight frozen first: PDCA_CYCLE35_PREFLIGHT.md.

## Owner decision executed
Verbatim 2026-12-19 18:21 EET: «صلح بقرار v17 واعمل كل الاصلاحات اللازمة
علشان السيستم يبقى مظبوط وعايزك تعمل باكتيست وتظبط كل حاجة لغاية ما
الباكتست استنمتج ان السيستم فعلا عنده edge حقيقيى»
v17 is now PRIMARY Stage B (journal/turtle_v17_paper.py, alerts on,
state seeded from shadow processed-bars). v11 archived, preserved.
Both were 0/200 with 0 trades: switching costs zero evidence.
Live verify: two consecutive runs, 0 alerts/0 signals, journal
unchanged (idempotent), processed bars = v11 (12:00Z bar, parity true),
check_status stage_b_primary=v17, alerts [].

## Honesty boundary on "backtest concludes edge"
Refused as stated, by frozen rule: tuning on the mined 746d window
until it concludes edge manufactures false edge. What was done instead:
exact reproduction + robustness + max 2 new frozen mechanisms, then stop.
True edge conclusion requires forward Stage B >=200 passing gates.

## Backtest reproduction (exact)
Validity v11 params: 69 / +27.918 / E+0.4046. v17: 87 fills,
total +33.841, E+0.389, PF1.79, payoff5.29, maxDD6.036 — identical to
cycle 21. Cost stress total: 1x +34.657, 1.5x +33.841, 2x +33.025.
Robustness: week-block bootstrap P(E<=0)=10.4%, 95% CI [-0.160,+1.077]
(includes 0); thirds -1.952/+5.142/+30.650 (last third 91% of total);
top-1 trade = 64.5% of total; top3-removal E -0.0746; worst cell
DOT -4.621 (no cell <-5); DSR true K=37: 0.089 (gate 0.65).
Sensitivity only (not selection): long25 +30.374, long35 +32.818,
short50 +27.015, short70 +32.159 — neighbourhood all positive but
below v17; no cliff, no better neighbour adopted.
Verdict: backtest-positive, FRAGILE, edge NOT proven.

## Bounded mechanisms (both REJECTED, stop rule honoured)
K=38 faster Donchian60 entry, exit 15/30: 148 fills, +14.691,
E+0.099, PF1.238, payoff3.125, maxDD13.148 — 2/7 bars. Frequency
dilution again; faster family closed at this selectivity.
K=39 partial 50% at +2R + BE stop: 88 fills, +18.485, E+0.210,
PF1.469, payoff2.841, maxDD5.279 — 4/7 bars. Banking halves the tail
that pays for everything; exit-economics partial family rejected.
K now 39. Stage B stays v17 regardless (mined data never replaces it).

## Repairs audit (verified, evidence)
- Funding parity: v17 runner funding_r() OKX SWAP, funding_missing
  journalled, never silent. OK.
- Shadow-position parity: inherited cycle-14 code, diff vs v11 runner
  = exit channel + names/alerts only. OK.
- Timing pivot: run_pdca_15m.py clearance vs prior-20 extreme
  (cycle-28 fix), journal fields present; last WAIT clearance -1.90
  correctly blocked. OK.
- Boundary alignment + catch-up: align_wait_seconds/pending_slots
  present; integrity 24h coverage BTC 94.79%/ETH 91.67% still red
  honestly (fixes <24h old), current_alerts correct. No code defect.
- Equity tracker: $97.78, -2.22, 2 closed 0 open, funding_modeled
  false disclosed. OK.
- check_status: was pointing Stage B at v11 + parity-mismatch alert
  firing on cadence difference — FIXED to v17 primary, v11 archived,
  mismatch informational. Alerts now [].
- Shadow runner marked SUPERSEDED, do-not-run.
- MaFin audit fixes zip verified: direction-aware _pac_confirmed
  (bearish/bullish call sites), trade_watcher numpy import present.
  Push-ready patch documented plan/MAFIN_AUDIT_FIXES_PATCH.md;
  NOT pushed to moaazeng/ai_forecast — needs explicit owner confirm
  (previous standing state), and not applied to owner's D: machine.

## Remaining distance to true edge proof
Stage B v17: 0/200. Rate ~42.6/yr => ~4.7 years. Nothing in a
backtest shortens this honestly; faster variants all dilute E.
Paper only. Next: PDCA continues, owner confirm for ai_forecast push.
