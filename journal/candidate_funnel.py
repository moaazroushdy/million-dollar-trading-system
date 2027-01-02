#!/usr/bin/env python3
"""Candidate funnel ledger (cycle 47, non-K diagnostic, read-only).

Per-regime supply funnel for MaFin-original: how many verdicts reach the
optimizer with candidates, which sources/sides generate, what binds.
Serves K40 (bull cell) / K46 supply diagnosis. Changes no gate, alert,
equity or strategy. Paper only, edge NOT proven.
"""
import collections, json, math, os, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

J = Path(__file__).resolve().parent

def _run_scan(rows):
    # Shared gap-aware run scan (cycles 85-87, 89): per row, (regime,
    # symbol, position-in-run, run-origin, preceding-gap bucket).
    # Consecutive same-symbol same-regime rows in journal order; a
    # candle_close gap != 15m (both parseable) breaks the run
    # (missing slot). Origin (cycle 87) = previous same-symbol regime
    # at run start, "START" when none; same-regime origin means the
    # run restarted after a gap, not a regime transition. Gap bucket
    # (cycle 89) is fixed at run start from the minutes since the
    # previous same-symbol close: START / contiguous15 / gap30 /
    # gap45_60 / gap_gt60 / gap_unknown (unparseable or non-slot
    # spacing); inherited by every bar of the run.
    last = {}  # symbol -> (regime, close_dt or None, position, origin, gap)
    out = []
    for r in rows:
        reg = r.get("regime") or "UNKNOWN"
        sym = str(r.get("symbol") or "UNKNOWN_SYMBOL")
        try:
            close = datetime.strptime(str(r["candle_close_utc"]),
                                      "%Y-%m-%dT%H:%M:%SZ").replace(
                                          tzinfo=timezone.utc)
        except Exception:
            close = None
        prev = last.get(sym)
        contiguous = bool(prev and prev[0] == reg and (
            prev[1] is None or close is None or
            (close - prev[1]).total_seconds() == 900))
        pos = prev[2] + 1 if contiguous else 1
        origin = prev[3] if contiguous else (prev[0] if prev else "START")
        if contiguous:
            gap = prev[4]
        elif not prev:
            gap = "START"
        elif prev[1] is None or close is None:
            gap = "gap_unknown"
        else:
            mins = (close - prev[1]).total_seconds() / 60.0
            gap = ("contiguous15" if mins == 15 else
                   "gap30" if mins == 30 else
                   "gap45_60" if 30 < mins <= 60 else
                   "gap_gt60" if mins > 60 else "gap_unknown")
        out.append((reg, sym, pos, origin, gap))
        last[sym] = (reg, close, pos, origin, gap)
    return out

def regime_runs(rows):
    # Cycle 85: regime persistence. Measured 2026-12-23 (1127): ETH
    # BULL_TREND 22 runs median 4 bars vs SIDEWAYS median 9-10 — the
    # K40 cell flickers in ~1h bursts while the squeeze-rich cell
    # persists ~2.5x longer; pooled verdict counts hid how few
    # consecutive bars trend sources get to fire.
    runs = {}  # (regime, symbol) -> [run lengths]
    for reg, sym, pos, _origin, _gap in _run_scan(rows):
        lengths = runs.setdefault((reg, sym), [])
        if pos > 1:
            lengths[-1] += 1
        else:
            lengths.append(1)
    out = {}
    for (reg, sym), lengths in runs.items():
        out.setdefault(reg, {})[sym] = {
            "runs": len(lengths),
            "median_bars": statistics.median(lengths),
            "max_bars": max(lengths), "bars": sum(lengths)}
    return out

def _dwell(seq):
    # Cycle 123: (dwell_rows, longest consecutive dwell run),
    # dwell = jd <= episode best + 0.25 ATR.
    cap = min(seq) + 0.25
    rows = longest = run = 0
    for x in seq:
        if x <= cap:
            rows += 1
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return rows, longest

def _dwell_window(seq):
    # Cycle 124: (first_dwell_idx, last_dwell_idx, dwell_rows),
    # same dwell cap as cycle 123 (jd <= episode best + 0.25 ATR).
    cap = min(seq) + 0.25
    idx = [i for i, x in enumerate(seq) if x <= cap]
    return idx[0], idx[-1], len(idx)

def _dwell_reaction(seq):
    # Cycle 125: (lead_rows, reaction_rows, exit_decay_atr|None),
    # same dwell cap as cycle 123. Lead = rows before first dwell
    # row; reaction = rows after last dwell row (15m bars a process
    # still has to act); exit decay = jd on first post-window row
    # minus episode best, None when window closes at episode end.
    first, last, _rows = _dwell_window(seq)
    decay = seq[last + 1] - min(seq) if last + 1 < len(seq) else None
    return first, len(seq) - 1 - last, decay

def _dwell_depth(seq):
    # Cycle 126: (median_excess, max_excess, near_best_share) over
    # dwell rows, excess = jd - episode best (dwell cap +0.25 ATR,
    # cycle 123). Near-best = excess <= 0.05 ATR. Depth separates
    # windows sitting at the best from windows hugging the cap.
    best = min(seq)
    exc = [x - best for x in seq if x <= best + 0.25]
    return (statistics.median(exc), max(exc),
            sum(1 for e in exc if e <= 0.05) / len(exc))

def _dwell_trajectory(seq):
    # Cycle 127: (first_excess, last_excess, delta, dwell_rows)
    # over dwell rows in row order, excess = jd - episode best
    # (dwell cap +0.25 ATR, cycle 123). Delta < 0 tightens toward
    # the best across the window; delta > 0 loosens away from it.
    best = min(seq)
    exc = [x - best for x in seq if x <= best + 0.25]
    return exc[0], exc[-1], exc[-1] - exc[0], len(exc)

def _dwell_path(seq):
    # Cycle 128: (total_variation, efficiency, dwell_rows) over
    # dwell rows in row order, excess = jd - episode best (dwell
    # cap +0.25 ATR, cycle 123). Efficiency = |net delta| / total
    # variation: 1 = monotonic (actionable in real time), near 0 =
    # round trip that net delta (cycle 127) cannot distinguish.
    best = min(seq)
    exc = [x - best for x in seq if x <= best + 0.25]
    tv = sum(abs(b - a) for a, b in zip(exc, exc[1:]))
    eff = abs(exc[-1] - exc[0]) / tv if tv > 0 else 1.0
    return tv, eff, len(exc)

def _dwell_transitions(seq):
    # Cycle 129: (dwell->dwell, dwell->exit, non->dwell,
    # non->non) over consecutive rows, dwell flag = jd <= episode
    # best + 0.25 ATR (cycle 123). Persistence = P(window stays
    # open next row | dwell now) — the real-time planning number
    # retrospective reaction budget (cycle 125) cannot give.
    cap = min(seq) + 0.25
    flags = [x <= cap for x in seq]
    dd = de = nd = nn = 0
    for a, b in zip(flags, flags[1:]):
        if a and b:
            dd += 1
        elif a:
            de += 1
        elif b:
            nd += 1
        else:
            nn += 1
    return dd, de, nd, nn

def _dwell_runs(seq):
    # Cycle 130: list of dwell run lengths (maximal consecutive
    # dwell rows), dwell flag = jd <= episode best + 0.25 ATR
    # (cycle 123). Realised counterpart of cycle 129 one-step
    # persistence: how long windows actually stay open.
    cap = min(seq) + 0.25
    runs, run = [], 0
    for x in seq:
        if x <= cap:
            run += 1
        elif run:
            runs.append(run); run = 0
    if run:
        runs.append(run)
    return runs

def _dwell_run_ages(seq):
    # Cycle 131: list of (run_length, censored) for dwell runs,
    # dwell flag = jd <= episode best + 0.25 ATR (cycle 123).
    # Censored iff the run reaches the episode's last row (exit
    # unobserved); cycle 130 pooled lengths mix censored with
    # observed exits, biasing age-specific hazard.
    cap = min(seq) + 0.25
    runs, run = [], 0
    for x in seq:
        if x <= cap:
            run += 1
        elif run:
            runs.append((run, False)); run = 0
    if run:
        runs.append((run, True))
    return runs


def _dwell_survival(ages):
    # Cycle 132: Kaplan-Meier survival over dwell runs (ages =
    # (run_length, censored) from cycle 131). S(a) = prod_{i<=a}
    # (1 - exits_i/at_risk_i) = P(window still open after a rows);
    # restricted mean = sum_{a=0}^{tau-1} S(a), tau = max run
    # length — censoring-aware expected open duration that pooled
    # run lengths (cycle 130) and per-age hazard (131) cannot give.
    if not ages:
        return {}, None, None
    tau = max(n for n, _c in ages)
    surv, raw, s = {}, {}, 1.0
    for a in range(1, tau + 1):
        at_risk = sum(1 for n, _c in ages if n >= a)
        exits = sum(1 for n, c in ages if n == a and not c)
        s *= 1.0 - exits / at_risk
        raw[a] = s
        surv[str(a)] = round(s, 3)
    median = next((a for a in range(1, tau + 1)
                   if raw[a] <= 0.5), None)
    rmst = 1.0 + sum(raw[a] for a in range(1, tau))
    return surv, median, round(rmst, 3)

def _dwell_survival_ci(ages):
    # Cycle 133: Greenwood SE + normal 95% CI for cycle 132
    # Kaplan-Meier S(a). var(S(a)) = S(a)^2 * sum_{i<=a}
    # exits_i/(at_risk_i*(at_risk_i-exits_i)); term skipped when
    # at_risk_i == exits_i (S absorbed at 0, SE 0.0 there is
    # degenerate, not certainty). S(2)=0.5 from 3 runs must not
    # be read as a reaction budget without its uncertainty.
    if not ages:
        return {}, {}, None
    tau = max(n for n, _c in ages)
    se, ci, s, accum, widths = {}, {}, 1.0, 0.0, []
    for a in range(1, tau + 1):
        at_risk = sum(1 for n, _c in ages if n >= a)
        exits = sum(1 for n, c in ages if n == a and not c)
        if exits and at_risk > exits:
            accum += exits / (at_risk * (at_risk - exits))
        s *= 1.0 - exits / at_risk
        e = s * accum ** 0.5
        lo, hi = max(0.0, s - 1.96 * e), min(1.0, s + 1.96 * e)
        se[str(a)] = round(e, 3)
        ci[str(a)] = [round(lo, 3), round(hi, 3)]
        widths.append(hi - lo)
    return se, ci, round(max(widths), 3)

def _dwell_survival_precision(ages, target=0.5):
    # Cycle 134: accrual target for cycle 133 CI. Greenwood SE
    # scales ~1/sqrt(runs) at fixed hazard/censoring mix, so runs
    # needed for max CI95 width <= target =
    # ceil(n*(unclamped_width/target)^2), unclamped width =
    # max_a 2*1.96*SE(a) (clamping at [0,1] understates need).
    # Width 0 = absorbed S=0 degenerate, never precision-met.
    # Returns (clamped_width, unclamped_width, met, required,
    # additional); all None when no runs or degenerate.
    if not ages:
        return None, None, None, None, None
    se, _ci, clamped = _dwell_survival_ci(ages)
    unclamped = round(max(2 * 1.96 * e for e in se.values()), 3)
    if unclamped == 0.0:
        return clamped, unclamped, None, None, None
    n = len(ages)
    if unclamped <= target:
        return clamped, unclamped, True, n, 0
    required = math.ceil(n * (unclamped / target) ** 2)
    return clamped, unclamped, False, required, required - n

def _dwell_precision_eta(runs, additional, verdicts, span_days):
    # Cycle 135: clock for cycle 134 accrual target. Observed
    # accrual two ways: per 1000 regime verdicts and per day
    # over the observation span (journal anchor minus first
    # multi-row episode start). Additional None (degenerate /
    # no runs) => verdicts/ETA None, never 0; additional 0 =>
    # 0. Same-regime-mix assumption, not a forecast.
    # Returns (runs_per_1000, additional_verdicts_est,
    # runs_per_day, eta_days_est).
    per_1000 = round(1000.0 * runs / verdicts, 3) if verdicts else None
    per_day = round(runs / span_days, 3) \
        if span_days and span_days > 0 else None
    if additional is None or not runs:
        return per_1000, None, per_day, None
    addl_verdicts = math.ceil(additional * verdicts / runs) \
        if verdicts else None
    eta = round(additional * span_days / runs, 1) \
        if span_days and span_days > 0 else None
    return per_1000, addl_verdicts, per_day, eta

def _gamma_p(a, x):
    # Regularized lower incomplete gamma P(a,x), Numerical
    # Recipes series / continued fraction (no scipy).
    if x <= 0:
        return 0.0
    if x < a + 1.0:
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(1000):
            ap += 1.0
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return s * math.exp(-x + a * math.log(x)
                            - math.lgamma(a))
    tiny = 1e-300
    b, c, d = x + 1.0 - a, 1.0 / tiny, 1.0 / (x + 1.0 - a)
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return 1.0 - math.exp(-x + a * math.log(x)
                          - math.lgamma(a)) * h

def _chi2_quantile(p, df):
    # Bisection on P(df/2, x/2) = p.
    lo, hi = 0.0, max(10.0, df * 4.0)
    while _gamma_p(df / 2.0, hi / 2.0) < p:
        hi *= 2.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if _gamma_p(df / 2.0, mid / 2.0) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0

def _dwell_eta_ci(runs, additional, span_days):
    # Cycle 136: Garwood exact Poisson 95% CI on the cycle 135
    # accrual rate; ETA CI inverts it. Rate lo 0 => ETA upper
    # None (unbounded), never faked. Additional None => ETA CI
    # None; additional 0 => [0, 0]. Returns (rate_ci95_per_day,
    # eta_ci95_days), each [lo, hi] or None.
    if not span_days or span_days <= 0:
        return None, None
    lo_c = 0.5 * _chi2_quantile(0.025, 2 * runs) if runs else 0.0
    hi_c = 0.5 * _chi2_quantile(0.975, 2 * runs + 2)
    rate_ci = [round(lo_c / span_days, 3),
               round(hi_c / span_days, 3)]
    if additional is None:
        return rate_ci, None
    if additional == 0:
        return rate_ci, [0.0, 0.0]
    eta_lo = round(additional * span_days / hi_c, 1)
    eta_hi = round(additional * span_days / lo_c, 1) \
        if lo_c > 0 else None
    return rate_ci, [eta_lo, eta_hi]

def poisson_rate_eta_ci(count, additional, span_days):
    # Cycle 137: public name for the cycle 136 Garwood machinery
    # so other ledgers (K46 accrual clock) reuse it instead of
    # duplicating the incomplete-gamma code. Same contract as
    # _dwell_eta_ci: (rate_ci95_per_day, eta_ci95_days).
    return _dwell_eta_ci(count, additional, span_days)

def _run_bucket(pos):
    return "1" if pos == 1 else "2-4" if pos <= 4 else "5-8" if pos <= 8 else "9+"

def funnel(rows, load_signal):
    regimes = {}
    # Cycle 106: open-episode anchor = max ts_utc over ALL rows.
    # Measured 2026-12-25 (1463): 5 new ETH BULL_TREND LONG WAITs
    # form a 3rd BULL episode (joint 2.218 -> 1.938, still far,
    # best = last row) whose last measured row is ~0.5h before
    # the journal anchor — the 4h chain can still grow, so its
    # cycle 102-105 first/best/last/timing are provisional, not
    # final. Open iff anchor - last_measured_t < 4h.
    anchor_t = None
    for r in rows:
        try:
            t_a = datetime.fromisoformat(
                str(r.get("ts_utc")).replace("Z", "+00:00")).timestamp()
        except Exception:
            continue
        if anchor_t is None or t_a > anchor_t:
            anchor_t = t_a
    positions = _run_scan(rows)
    for r, (_reg, _sym, run_pos, run_origin, run_gap) in zip(rows, positions):
        reg = r.get("regime") or "UNKNOWN"
        d = regimes.setdefault(reg, {
            "verdicts": 0, "cand_zero": 0, "cand_pos": 0, "cand_missing_telemetry": 0,
            "vetoes": collections.Counter(), "binding": collections.Counter(),
            "multi_binding_verdicts": 0, "candidates_total": 0,
            "sources": collections.Counter(), "sides": collections.Counter(),
            "jayce_bias": collections.Counter(), "gemini_mode": collections.Counter(),
            "mode_cand": {}, "mode_sources": {}, "symbols": {},
            "verdict_outcomes": collections.Counter(),
            "verdict_directions": collections.Counter(),
            "timing_gate": collections.Counter(), "ker": [],
            "last_verdict_utc": None, "last_cand_pos_utc": None,
            "last_wait_or_go_utc": None,
            "run_position_cand": {b: {"verdicts": 0, "cand_pos": 0,
                "wait_or_go": 0} for b in ("1", "2-4", "5-8", "9+")},
            "run_origin_cand": {}, "run_origin_position_cand": {},
            "run_preceding_gap_cand": {}, "run_gap_position_cand": {},
            "registration_cand": {}, "registration_binding": {},
            "registration_sources": {}, "registration_timing": {},
            "symbol_timing": {}, "stop_atr_flags": {},
            "clearance_stop_quadrants": {"measured_n": 0, "both_bad": 0,
                "clearance_only": 0, "stop_only": 0, "neither": 0},
            "clearance_margin_bands": {"measured_n": 0, "pass": 0,
                "near": 0, "mid": 0, "far": 0},
            "stop_margin_bands": {"measured_n": 0, "pass": 0,
                "near": 0, "mid": 0, "far": 0},
            "binding_wall": {"measured_n": 0,
                "clearance_binding": 0, "stop_binding": 0,
                "tie_or_pass": 0}, "joint_distance": [],
            "joint_episode": [], "joint_episode_last": {},
            "joint_episode_best": [], "joint_episode_end": [],
            "joint_episode_timing": [],
            "joint_episode_current": {}})
        d["verdicts"] += 1
        # Cycle 82: recency dimension. Measured 2026-12-23: funnel is
        # all-history, so staleness was invisible — BULL last cand_pos
        # 2026-12-20T06:47Z (~3.2d stale), last WAIT/GO 2026-12-19,
        # while SIDEWAYS cand_pos was live same hour. K40 starvation
        # is a recency fact too. Max ts_utc only; no ts => no stamp.
        ts = str(r["ts_utc"]) if r.get("ts_utc") else None
        if ts and (d["last_verdict_utc"] is None or ts > d["last_verdict_utc"]):
            d["last_verdict_utc"] = ts
        if ts and r.get("verdict") in ("WAIT", "TACTICAL GO") and (
                d["last_wait_or_go_utc"] is None or ts > d["last_wait_or_go_utc"]):
            d["last_wait_or_go_utc"] = ts
        # Cycle 81: outcome dimension. Measured 2026-12-23: funnel counted
        # verdicts/regime but not STAND ASIDE/WAIT/GO, so 3 new SIDEWAYS
        # WAITs (original TACTICAL GO, TIMING_PIVOT_FAIL) were invisible
        # and cand_pos -> WAIT/GO conversion unmeasurable. BULL 196/5/0.
        d["verdict_outcomes"][str(r.get("verdict") or "UNKNOWN_VERDICT")] += 1
        # Cycle 86: run-position dimension. Measured 2026-12-23 (1143):
        # BULL_TREND cand_pos only in run bars 1-4 (5/33, 5/71), ZERO
        # at bar 5+ (0/104) — bull supply decays inside a run, opposite
        # of SIDEWAYS (9+ bars 135/221 cand_pos). Persistence alone
        # (cycle 85) predicted the reverse for BULL.
        rb = d["run_position_cand"][_run_bucket(run_pos)]
        rb["verdicts"] += 1
        if r.get("verdict") in ("WAIT", "TACTICAL GO"):
            rb["wait_or_go"] += 1
        # Cycle 87: run-origin dimension. Measured 2026-12-24 (1159):
        # BULL_TREND cand_pos 6/77 in gap-restarted BULL runs (origin
        # == BULL_TREND), 3/21 from BEAR, 1/61 from CHOP, 0/55 from
        # SIDEWAYS — 60% of bull supply sits in runs whose bar 1 is a
        # journal gap, so cycle 86's early burst is partly a gap
        # artifact; BULL entered from SIDEWAYS never generated.
        ob = d["run_origin_cand"].setdefault(run_origin,
            {"verdicts": 0, "cand_pos": 0, "wait_or_go": 0})
        ob["verdicts"] += 1
        if r.get("verdict") in ("WAIT", "TACTICAL GO"):
            ob["wait_or_go"] += 1
        # Cycle 88: origin x position cross. Measured 2026-12-24
        # (1175): BULL_TREND bar-1 cand_pos fires from real transitions
        # too (BEAR-origin 2/8, CHOP 1/11, gap-restart 2/9), but bars
        # 2-4 cand_pos is 4/22 gap-restart vs 1/10 BEAR-origin, 0
        # elsewhere, and all 5 BULL WAITs are gap-restart. Bar-1 supply
        # is a genuine transition effect; supply persisting past bar 1
        # is almost entirely a journal-gap artifact. The two marginals
        # (cycles 86/87) could not separate those readings.
        xb = d["run_origin_position_cand"].setdefault(run_origin, {}) \
            .setdefault(_run_bucket(run_pos),
                        {"verdicts": 0, "cand_pos": 0, "wait_or_go": 0})
        xb["verdicts"] += 1
        if r.get("verdict") in ("WAIT", "TACTICAL GO"):
            xb["wait_or_go"] += 1
        # Cycle 89: preceding-gap dimension. Measured 2026-12-24
        # (1191): BULL_TREND contiguous15 runs 136 verdicts / 4
        # cand_pos / 0 WAIT vs gap30 (exactly one missing slot) 94 /
        # 6 / 5, same-regime restart subset 77 / 6 / 5 — all 5 BULL
        # WAITs and 6/10 cand_pos sit in single-missing-slot restart
        # runs, transition-after-gap BULL (17) generated nothing, no
        # BULL run follows a >30m gap. Cycle 88 named the gap
        # artifact without sizing it; SIDEWAYS contiguous15 407/198/13
        # is the opposite control.
        gb = d["run_preceding_gap_cand"].setdefault(run_gap,
            {"verdicts": 0, "cand_pos": 0, "wait_or_go": 0})
        gb["verdicts"] += 1
        if r.get("verdict") in ("WAIT", "TACTICAL GO"):
            gb["wait_or_go"] += 1
        # Cycle 90: gap x position cross. Measured 2026-12-24
        # (1207): BULL_TREND gap30 bars 1-4 = 40 verdicts / 6
        # cand_pos / 5 WAIT vs gap30 bars 5+ = 54 / 0 / 0, and
        # contiguous15 bars 1-4 = 71 / 4 / 0. All gap30 bull supply
        # sits in the first 4 bars after the missing slot; cycle 89
        # sized the gap but not where inside the run supply lives.
        # SIDEWAYS gap30 stays live at every position (40/23).
        yb = d["run_gap_position_cand"].setdefault(run_gap, {}) \
            .setdefault(_run_bucket(run_pos),
                        {"verdicts": 0, "cand_pos": 0, "wait_or_go": 0})
        yb["verdicts"] += 1
        if r.get("verdict") in ("WAIT", "TACTICAL GO"):
            yb["wait_or_go"] += 1
        # Cycle 91: registration dimension. Measured 2026-12-24
        # (1223): BULL_TREND pre_schema (backfilled flag absent,
        # pre-cycle-32 era) 101 verdicts / 9 cand_pos / all 5 WAIT
        # vs live (flag false) 143 / 2 / 0 vs backfilled (flag true)
        # 1 / 0 / 0. Cycles 87-90's gap30 bull supply is pre-schema
        # rows, not backfilled ones; live-era BULL generation is
        # near zero while SIDEWAYS live control is 207/420 cand_pos.
        reg_bucket = ("backfilled" if r.get("backfilled") is True else
                      "live" if r.get("backfilled") is False else
                      "pre_schema")
        nb = d["registration_cand"].setdefault(reg_bucket,
            {"verdicts": 0, "cand_pos": 0, "wait_or_go": 0})
        nb["verdicts"] += 1
        if r.get("verdict") in ("WAIT", "TACTICAL GO"):
            nb["wait_or_go"] += 1
        # Cycle 83: verdict direction dimension. Measured 2026-12-23
        # (1095): BULL NEUTRAL 196/LONG 5/SHORT 0 (all BULL WAITs LONG);
        # SIDEWAYS SHORT 12, BEAR SHORT 10, CHOP SHORT 1, no LONG
        # actionable outside BULL. Candidate sides existed, verdict
        # direction did not — directional asymmetry was invisible.
        d["verdict_directions"][str(r.get("direction") or "UNKNOWN_DIRECTION")] += 1
        if r.get("timing_gate"):
            d["timing_gate"][str(r["timing_gate"])] += 1
        # Cycle 94: registration x timing/clearance. Measured
        # 2026-12-24 (1271): live BULL_TREND 7 WAIT all
        # TIMING_PIVOT_FAIL, clearance measured -1.407..-0.184 ATR
        # (median -0.803); pre_schema BULL 5 WAIT but 3/5 clearance
        # exactly 0.0 with pivot_source=None (placeholder), only 2
        # measured. Pooled BULL clearance median reads 0.0 —
        # placeholder-contaminated. Stats over measured rows only
        # (numeric clearance + pivot_source); placeholders counted.
        tb = d["registration_timing"].setdefault(reg_bucket,
            {"timing_gate": collections.Counter(), "clearance": [],
             "placeholder_n": 0})
        if r.get("timing_gate"):
            tb["timing_gate"][str(r["timing_gate"])] += 1
        if isinstance(r.get("pivot_clearance_atr"), (int, float)):
            if r.get("pivot_source"):
                tb["clearance"].append(float(r["pivot_clearance_atr"]))
            else:
                tb["placeholder_n"] += 1
        # Cycle 80: symbol dimension. Measured 2026-12-23: BULL_TREND
        # BTC 65 verdicts/0 candidates vs ETH 136/15 (all BULL supply
        # is ETH); trend sources fire only on ETH all-history. K40
        # supply is single-symbol, not only low firing rate.
        sym = str(r.get("symbol") or "UNKNOWN_SYMBOL")
        sb = d["symbols"].setdefault(sym, {"verdicts": 0, "cand_pos": 0,
            "candidates_total": 0, "sources": collections.Counter(),
            "outcomes": collections.Counter()})
        sb["verdicts"] += 1
        # Cycle 84: symbol x outcome. Measured 2026-12-23 (1111): ETH
        # 24 WAIT/2 GO vs BTC 4 WAIT/1 GO; BULL BTC 0 actionable/65,
        # BEAR BTC 0/122 — 26/31 WAIT+GO are ETH. Symbol bucket counted
        # verdicts/candidates but not outcomes, so single-symbol
        # actionable supply was invisible.
        sb["outcomes"][str(r.get("verdict") or "UNKNOWN_VERDICT")] += 1
        # Cycle 95: symbol x timing/clearance. Measured 2026-12-24
        # (1287): pivot-gate encounters in trend regimes are
        # ETH-only — BULL ETH 12 FAIL (9 measured -1.407..-0.184,
        # 3 placeholders), BTC 0; BEAR ETH 9 FAIL + 1 PASS, BTC 0.
        # BTC meets the gate only outside trend (SIDEWAYS 4 FAIL,
        # CHOP 1 FAIL). Symbols counted verdicts/candidates/
        # outcomes but not timing, so BTC trend never reaching the
        # pivot gate was invisible. Same measured/placeholder rule
        # as cycle 94.
        stb = d["symbol_timing"].setdefault(sym,
            {"timing_gate": collections.Counter(), "clearance": [],
             "placeholder_n": 0})
        if r.get("timing_gate"):
            stb["timing_gate"][str(r["timing_gate"])] += 1
        if isinstance(r.get("pivot_clearance_atr"), (int, float)):
            if r.get("pivot_source"):
                stb["clearance"].append(float(r["pivot_clearance_atr"]))
            else:
                stb["placeholder_n"] += 1
        # Cycle 96: stop_atr x timing_flags. Measured 2026-12-24
        # (1303): 22/35 WAITs carry STOP_ATR_OUTLIER (stop outside
        # 0.8-2.5 ATR) stacked on TIMING_PIVOT_FAIL, all wide stops
        # (min 2.574, none tight) — BULL outlier median 2.819 vs
        # clean 1.685, SIDEWAYS 13/13 measured WAIT stops outliers
        # median 3.317. The flag was counted nowhere in the funnel,
        # so the second timing wall was invisible. Scope: numeric
        # stop_atr rows only; multi-flag rows count per flag
        # (mentions, cycle 73 rule); no flags => CLEAN bucket.
        if isinstance(r.get("stop_atr"), (int, float)):
            for fl in (r.get("timing_flags") or ["CLEAN"]):
                fb = d["stop_atr_flags"].setdefault(str(fl),
                    {"rows": 0, "symbols": collections.Counter(),
                     "stop_atr": []})
                fb["rows"] += 1
                fb["symbols"][sym] += 1
                fb["stop_atr"].append(float(r["stop_atr"]))
        # Cycle 97: clearance x stop joint quadrants. Measured
        # 2026-12-24 (1319): 33 measured directional rows =
        # both_bad 19 / clearance_only 13 / stop_only 0 / neither
        # 1 (the single PASS); BULL 9 = both 1 + clearance_only 8,
        # SIDEWAYS 13 = both 13; clearance-stop corr -0.543. The
        # stop wall never binds alone — fixing stops unlocks 0,
        # fixing clearance leaves 19/33 wide-stop. Cycles 94-96
        # split each wall separately, never jointly. Measured
        # rows only (pivot_source set; placeholder excluded,
        # cycle 94); thresholds are the existing gate/outlier
        # values, read-only.
        if (r.get("pivot_source")
                and isinstance(r.get("pivot_clearance_atr"), (int, float))
                and isinstance(r.get("stop_atr"), (int, float))):
            q = d["clearance_stop_quadrants"]
            q["measured_n"] += 1
            clear_bad = float(r["pivot_clearance_atr"]) < 0.25
            stop_bad = not 0.8 <= float(r["stop_atr"]) <= 2.5
            q["both_bad" if clear_bad and stop_bad else
              "clearance_only" if clear_bad else
              "stop_only" if stop_bad else "neither"] += 1
        # Cycle 98: clearance margin bands (distance to pass).
        # Measured 2026-12-24 (1335): 33 measured rows, d =
        # 0.25 - clearance: pass 1 / near (d<=0.5) 3 / mid
        # (d<=1.5) 14 / far 15 — only 4/33 within 0.5 ATR of
        # passing, so the pivot wall is FAR, not near-miss; a
        # near wall (entry-timing fixable) and a far wall
        # (structural) read identically in cycle 97 pass/fail
        # quadrants. BULL 9 = 0/1/6/2, SIDEWAYS 13 = 0/0/3/10.
        # Measured rows only (placeholder excluded, cycle 94);
        # 0.25 is the existing gate threshold, read-only. No
        # threshold change proposed or implied.
        if (r.get("pivot_source")
                and isinstance(r.get("pivot_clearance_atr"), (int, float))):
            mb = d["clearance_margin_bands"]
            mb["measured_n"] += 1
            dist = 0.25 - float(r["pivot_clearance_atr"])
            mb["pass" if dist <= 0 else "near" if dist <= 0.5 else
               "mid" if dist <= 1.5 else "far"] += 1
        # Cycle 99: stop margin bands (distance to pass). Measured
        # 2026-12-25 (1351): 33 measured rows, distance to the
        # existing 0.8-2.5 ATR stop interval: pass 14 / near 7 /
        # mid 9 / far 3 pooled, but BULL 9 = 8/1/0/0 and BEAR
        # 10 = 6/4/0/0 (stop wall absent in trend) vs SIDEWAYS
        # 13 = 0/2/9/2 (far). Trend supply is clearance-blocked
        # only; sideways is double-walled far on both walls.
        # Cycle 98 measured this distance for clearance only.
        # Measured rows only (placeholder excluded, cycle 94);
        # interval is the existing outlier bound, read-only, and
        # distance counts either side so a tight stop never
        # reads as pass. No threshold change proposed.
        if (r.get("pivot_source")
                and isinstance(r.get("pivot_clearance_atr"), (int, float))
                and isinstance(r.get("stop_atr"), (int, float))):
            sb2 = d["stop_margin_bands"]
            sb2["measured_n"] += 1
            sa = float(r["stop_atr"])
            dist = 0.0 if 0.8 <= sa <= 2.5 else \
                (0.8 - sa if sa < 0.8 else sa - 2.5)
            sb2["pass" if dist <= 0 else "near" if dist <= 0.5 else
                "mid" if dist <= 1.0 else "far"] += 1
        # Cycle 100: binding wall (larger distance-to-pass).
        # Measured 2026-12-25 (1367): 33 measured rows, clearance
        # distance > stop distance in 31, stop > clearance in 1
        # (BULL), 1 passes both; SIDEWAYS 13/13 clearance-bound
        # despite cycle 99's double wall. Cycles 98/99 banded
        # each wall separately; neither named the binding one.
        # Measured rows only (placeholder excluded, cycle 94);
        # thresholds existing gate/outlier values, read-only.
        if (r.get("pivot_source")
                and isinstance(r.get("pivot_clearance_atr"), (int, float))
                and isinstance(r.get("stop_atr"), (int, float))):
            bw = d["binding_wall"]
            bw["measured_n"] += 1
            cd = max(0.0, 0.25 - float(r["pivot_clearance_atr"]))
            sa = float(r["stop_atr"])
            sd = 0.0 if 0.8 <= sa <= 2.5 else \
                (0.8 - sa if sa < 0.8 else sa - 2.5)
            bw["clearance_binding" if cd > sd else
               "stop_binding" if sd > cd else "tie_or_pass"] += 1
            # Cycle 101: joint distance to passing BOTH gates.
            # Measured 2026-12-25 (1383): 33 rows joint
            # min/med/max 0.0/1.423/5.498 ATR, 1 pass + 3 near;
            # BULL 9 min 0.451 median 1.173 (nearest bull row
            # still 0.45 ATR away), SIDEWAYS 13 min 1.393
            # median 2.153, zero near. Cycle 100 named the
            # binding wall, not how far both-pass is. Bands =
            # cycle 98 clearance bands for comparability.
            jd_val = max(cd, sd)
            d["joint_distance"].append(jd_val)
            # Cycle 102: episode-first joint distance. Measured
            # 2026-12-25 (1399): 34 measured rows are only 14
            # episodes (4h chain, same symbol+direction+regime);
            # episode-first pooled median 2.024 ATR vs row-level
            # 1.461, and BULL 9 rows = 2 episodes both far (min
            # 1.519) — the row-level BULL near row is a repeat
            # inside an episode, not near-unlock supply. K46
            # chain rule, regime replaces arm; first measured
            # row of the chain wins; missing ts = own episode.
            try:
                t_ep = datetime.fromisoformat(
                    str(r.get("ts_utc")).replace("Z", "+00:00")).timestamp()
            except Exception:
                t_ep = None
            ep_key = (sym, str(r.get("direction") or "UNKNOWN_DIRECTION"))
            # Cycle 103: episode-best joint distance. Measured
            # 2026-12-25 (1415): BULL 2 episodes best median
            # 0.812 vs first 1.588 (both improved, 0 pass); BEAR
            # best includes the 0.0 pass inside an episode whose
            # first row was 0.276; SIDEWAYS 8 episodes best
            # median 2.415 vs first 2.514, min 1.393, 0 near.
            # Trend episodes improve inside the chain, sideways
            # barely moves; first-row distance alone hid that.
            # Cycle 105: when the episode best occurs. Measured
            # 2026-12-25 (1447): BULL 2 episodes both best at
            # measured row 2 (~0.24h) vs median duration 1.87h;
            # BEAR 3 episodes median best row 2 / 0.24h vs
            # duration 1.24h; SIDEWAYS median 1.5 rows. Trend
            # closeness is early-chain; deeper = decay (104).
            # Cycle 104: episode-last joint distance + giveback
            # (last - best). Measured 2026-12-25 (1431): BEAR
            # 3 episodes best median 0.453 incl. the 0.0 pass,
            # but last median 1.500, decayed 2/3, median
            # giveback 1.417 ATR — closeness is transient and
            # episodes end mid/far; BULL last median 1.113 vs
            # best 0.812; SIDEWAYS last 2.568 vs best 2.415,
            # decayed 1/8. Best-only overstates durable supply.
            if (t_ep is None or ep_key not in d["joint_episode_last"]
                    or t_ep - d["joint_episode_last"][ep_key] > 4 * 3600):
                d["joint_episode"].append(jd_val)
                d["joint_episode_best"].append(jd_val)
                d["joint_episode_end"].append(jd_val)
                d["joint_episode_timing"].append(
                    {"rows": 1, "start": t_ep, "last": t_ep,
                     "best_row": 1, "best_t": t_ep, "symbol": sym,
                     "direction": ep_key[1],
                     # Cycle 116: approach components at first
                     # and best row (cd/sd distances).
                     "first_cd": cd, "first_sd": sd,
                     "best_cd": cd, "best_sd": sd,
                     # Cycle 117: intra-episode path steps.
                     "prev_jd": jd_val, "imp_steps": 0,
                     "wors_steps": 0, "flat_steps": 0,
                     "largest_drop": 0.0,
                     # Cycle 118: gross path movement.
                     "gross_move": 0.0,
                     # Cycle 119: step asymmetry movements.
                     "imp_move": 0.0, "wors_move": 0.0,
                     "largest_rise": 0.0,
                     # Cycle 121: step index of largest jump.
                     "largest_drop_step": None,
                     "largest_rise_step": None,
                     # Cycle 122: jd at largest-jump landing.
                     "post_drop_jd": None,
                     "post_rise_jd": None,
                     # Cycle 123: jd sequence for dwell.
                     "jd_seq": [jd_val]})
                if t_ep is not None:
                    d["joint_episode_current"][ep_key] = \
                        len(d["joint_episode_best"]) - 1
            else:
                idx = d["joint_episode_current"][ep_key]
                tm = d["joint_episode_timing"][idx]
                tm["rows"] += 1
                tm["last"] = t_ep
                # Cycle 117: path step vs previous measured row.
                # Cycle 118: gross movement magnitude.
                tm["gross_move"] += abs(jd_val - tm["prev_jd"])
                if jd_val < tm["prev_jd"]:
                    tm["imp_steps"] += 1
                    tm["imp_move"] += tm["prev_jd"] - jd_val
                    if tm["prev_jd"] - jd_val > tm["largest_drop"]:
                        tm["largest_drop"] = tm["prev_jd"] - jd_val
                        tm["largest_drop_step"] = tm["rows"] - 1
                        tm["post_drop_jd"] = jd_val
                elif jd_val > tm["prev_jd"]:
                    tm["wors_steps"] += 1
                    tm["wors_move"] += jd_val - tm["prev_jd"]
                    if jd_val - tm["prev_jd"] > tm["largest_rise"]:
                        tm["largest_rise"] = jd_val - tm["prev_jd"]
                        tm["largest_rise_step"] = tm["rows"] - 1
                        tm["post_rise_jd"] = jd_val
                else:
                    tm["flat_steps"] += 1
                tm["prev_jd"] = jd_val
                tm["jd_seq"].append(jd_val)
                if jd_val < d["joint_episode_best"][idx]:
                    d["joint_episode_best"][idx] = jd_val
                    tm["best_row"] = tm["rows"]
                    tm["best_t"] = t_ep
                    tm["best_cd"] = cd
                    tm["best_sd"] = sd
                d["joint_episode_end"][idx] = jd_val
            if t_ep is not None:
                d["joint_episode_last"][ep_key] = t_ep
        try:
            cons = (load_signal(r) or {}).get("consensus") or {}
        except Exception:
            cons = {}
        tel = cons.get("optimizer_telemetry") or {}
        k = tel.get("candidates_evaluated")
        if k is None:
            d["cand_missing_telemetry"] += 1
        elif k == 0:
            d["cand_zero"] += 1
        else:
            d["cand_pos"] += 1
            sb["cand_pos"] += 1
            rb["cand_pos"] += 1
            ob["cand_pos"] += 1
            xb["cand_pos"] += 1
            gb["cand_pos"] += 1
            yb["cand_pos"] += 1
            nb["cand_pos"] += 1
            if ts and (d["last_cand_pos_utc"] is None or ts > d["last_cand_pos_utc"]):
                d["last_cand_pos_utc"] = ts
        for v in tel.get("vetoes") or []:
            d["vetoes"][str(v).split("(")[0].strip()] += 1
        binds = tel.get("binding_constraints") or []
        # Cycle 73: binding is multi-label (122/935 verdicts carry both
        # BELOW_MIN_NET_LCB + CRITIC_VETO); mentions can exceed verdicts.
        # Counts stay as-is; denominators below label them.
        if len(set(map(str, binds))) > 1:
            d["multi_binding_verdicts"] += 1
        # Cycle 92: registration x binding cross. Measured 2026-12-24
        # (1239): live BULL_TREND NO_ELIGIBLE 150/159 verdicts (94%),
        # CRITIC/LCB 6 each, UNCONSTRAINED 3 (the first live BULL
        # WAITs, all pivot-blocked); pre_schema BULL same shape
        # 92/101. Live SIDEWAYS dies at selection instead:
        # NO_ELIGIBLE 213/420, CRITIC 151, LCB 194. Era did not
        # change the binding mix — BULL fails at generation in both
        # eras. Mentions stay multi-label (cycle 73).
        bb = d["registration_binding"].setdefault(reg_bucket,
            collections.Counter())
        # Cycle 93: registration x source cross. Measured 2026-12-24
        # (1255): live BULL_TREND sources trend_pullback 15 +
        # pro_jayce_gemini 8 + squeeze_brk 2 (25 candidates, 17
        # cand_pos/175) vs pre_schema 7 + 5 + 2 (14, 9/101). Trend
        # sources ARE firing live now; the bottleneck moved to the
        # pivot gate (all 7 live BULL WAITs TIMING_PIVOT_FAIL,
        # clearance -0.18..-1.41 ATR, zero passed). Cycles 91/92
        # split supply/binding by era, not which source generates.
        rs = d["registration_sources"].setdefault(reg_bucket,
            collections.Counter())
        for b in binds:
            d["binding"][str(b)] += 1
            bb[str(b)] += 1
        mode = str(cons.get("gemini_mode") or "UNKNOWN_MODE")
        for a in tel.get("candidate_audit") or []:
            d["candidates_total"] += 1
            d["sources"][str(a.get("source"))] += 1
            rs[str(a.get("source"))] += 1
            d["sides"][str(a.get("side"))] += 1
            # Cycle 79: source x mode. Measured 2026-12-23: WATCH squeeze
            # 77/66 verdicts, RANGE squeeze 112/203, TREND trend_pullback
            # 17 + pro_jayce_gemini 13 + squeeze 4 /369 — trend sources
            # exist but fire ~0.08/verdict; K40 supply is firing rate.
            d["mode_sources"].setdefault(mode, collections.Counter())[str(a.get("source"))] += 1
            sb["candidates_total"] += 1
            sb["sources"][str(a.get("source"))] += 1
        if cons.get("jayce_bias"):
            d["jayce_bias"][str(cons["jayce_bias"])] += 1
        if cons.get("gemini_mode"):
            d["gemini_mode"][str(cons["gemini_mode"])] += 1
        # Cycle 78: mode x candidate generation. Measured 2026-12-23:
        # WATCH 65/65 cand_pos, RANGE 99/194, TREND 21/363 (BULL+TREND
        # 10/167), NO_EDGE 10/327 — generation is mode-gated, so K40
        # starvation is trend sources not firing, not trend undetected.
        bucket = "missing" if k is None else "pos" if k else "zero"
        d["mode_cand"].setdefault(mode, {"pos": 0, "zero": 0, "missing": 0})[bucket] += 1
        if isinstance(cons.get("gemini_ker"), (int, float)):
            d["ker"].append(float(cons["gemini_ker"]))
    out = {}
    runs_by_regime = regime_runs(rows)
    for reg, d in sorted(regimes.items()):
        ker = d.pop("ker")
        out[reg] = {
            "verdicts": d["verdicts"], "cand_zero": d["cand_zero"],
            "cand_pos": d["cand_pos"],
            "cand_pos_pct": round(100.0 * d["cand_pos"] / d["verdicts"], 1) if d["verdicts"] else None,
            "cand_missing_telemetry": d["cand_missing_telemetry"],
            "vetoes": dict(d["vetoes"]), "binding": dict(d["binding"]),
            "binding_mentions_total": sum(d["binding"].values()),
            "multi_binding_verdicts": d["multi_binding_verdicts"],
            "candidates_total": d["candidates_total"],
            "sources": dict(d["sources"]), "sides": dict(d["sides"]),
            "jayce_bias": dict(d["jayce_bias"]), "gemini_mode": dict(d["gemini_mode"]),
            "gemini_mode_cand": d["mode_cand"],
            "gemini_mode_sources": {m: dict(c) for m, c in d["mode_sources"].items()},
            "symbols": {sym: {"verdicts": b["verdicts"], "cand_pos": b["cand_pos"],
                        "candidates_total": b["candidates_total"],
                        "sources": dict(b["sources"]),
                        "outcomes": dict(b["outcomes"])}
                        for sym, b in d["symbols"].items()},
            "regime_runs": runs_by_regime.get(reg, {}),
            "run_position_cand": d["run_position_cand"],
            "run_origin_cand": d["run_origin_cand"],
            "run_origin_position_cand": d["run_origin_position_cand"],
            "run_preceding_gap_cand": d["run_preceding_gap_cand"],
            "run_gap_position_cand": d["run_gap_position_cand"],
            "registration_cand": d["registration_cand"],
            "registration_binding": {b: dict(c) for b, c in
                d["registration_binding"].items()},
            "registration_sources": {b: dict(c) for b, c in
                d["registration_sources"].items()},
            "registration_timing": {b: {
                "timing_gate": dict(t["timing_gate"]),
                "clearance_measured_n": len(t["clearance"]),
                "clearance_placeholder_n": t["placeholder_n"],
                "clearance_min": round(min(t["clearance"]), 3)
                    if t["clearance"] else None,
                "clearance_median": round(statistics.median(t["clearance"]), 3)
                    if t["clearance"] else None,
                "clearance_max": round(max(t["clearance"]), 3)
                    if t["clearance"] else None}
                for b, t in d["registration_timing"].items()},
            "symbol_timing": {sym: {
                "timing_gate": dict(t["timing_gate"]),
                "clearance_measured_n": len(t["clearance"]),
                "clearance_placeholder_n": t["placeholder_n"],
                "clearance_min": round(min(t["clearance"]), 3)
                    if t["clearance"] else None,
                "clearance_median": round(statistics.median(t["clearance"]), 3)
                    if t["clearance"] else None,
                "clearance_max": round(max(t["clearance"]), 3)
                    if t["clearance"] else None}
                for sym, t in d["symbol_timing"].items()},
            "stop_atr_flags": {fl: {
                "rows": t["rows"], "symbols": dict(t["symbols"]),
                "stop_atr_min": round(min(t["stop_atr"]), 3)
                    if t["stop_atr"] else None,
                "stop_atr_median": round(statistics.median(t["stop_atr"]), 3)
                    if t["stop_atr"] else None,
                "stop_atr_max": round(max(t["stop_atr"]), 3)
                    if t["stop_atr"] else None}
                for fl, t in d["stop_atr_flags"].items()},
            "clearance_stop_quadrants": d["clearance_stop_quadrants"],
            "clearance_margin_bands": d["clearance_margin_bands"],
            "stop_margin_bands": d["stop_margin_bands"],
            "binding_wall": d["binding_wall"],
            "joint_distance": {
                "measured_n": len(d["joint_distance"]),
                "min": round(min(d["joint_distance"]), 3)
                    if d["joint_distance"] else None,
                "median": round(statistics.median(d["joint_distance"]), 3)
                    if d["joint_distance"] else None,
                "max": round(max(d["joint_distance"]), 3)
                    if d["joint_distance"] else None,
                "pass": sum(1 for x in d["joint_distance"] if x == 0),
                "near": sum(1 for x in d["joint_distance"]
                            if 0 < x <= 0.5),
                "mid": sum(1 for x in d["joint_distance"]
                           if 0.5 < x <= 1.5),
                "far": sum(1 for x in d["joint_distance"] if x > 1.5)},
            "joint_distance_episode": {
                "episodes": len(d["joint_episode"]),
                "measured_rows": len(d["joint_distance"]),
                "min": round(min(d["joint_episode"]), 3)
                    if d["joint_episode"] else None,
                "median": round(statistics.median(d["joint_episode"]), 3)
                    if d["joint_episode"] else None,
                "max": round(max(d["joint_episode"]), 3)
                    if d["joint_episode"] else None,
                "pass": sum(1 for x in d["joint_episode"] if x == 0),
                "near": sum(1 for x in d["joint_episode"]
                            if 0 < x <= 0.5),
                "mid": sum(1 for x in d["joint_episode"]
                           if 0.5 < x <= 1.5),
                "far": sum(1 for x in d["joint_episode"] if x > 1.5)},
            "joint_distance_episode_best": {
                "episodes": len(d["joint_episode_best"]),
                "measured_rows": len(d["joint_distance"]),
                "min": round(min(d["joint_episode_best"]), 3)
                    if d["joint_episode_best"] else None,
                "median": round(statistics.median(
                    d["joint_episode_best"]), 3)
                    if d["joint_episode_best"] else None,
                "max": round(max(d["joint_episode_best"]), 3)
                    if d["joint_episode_best"] else None,
                "pass": sum(1 for x in d["joint_episode_best"]
                            if x == 0),
                "near": sum(1 for x in d["joint_episode_best"]
                            if 0 < x <= 0.5),
                "mid": sum(1 for x in d["joint_episode_best"]
                           if 0.5 < x <= 1.5),
                "far": sum(1 for x in d["joint_episode_best"]
                           if x > 1.5),
                "improved_episodes": sum(
                    1 for a, b in zip(d["joint_episode"],
                                      d["joint_episode_best"])
                    if b < a),
                "median_improvement": round(statistics.median(
                    [a - b for a, b in zip(d["joint_episode"],
                                           d["joint_episode_best"])]), 3)
                    if d["joint_episode_best"] else None},
            "joint_distance_episode_last": {
                "episodes": len(d["joint_episode_end"]),
                "measured_rows": len(d["joint_distance"]),
                "min": round(min(d["joint_episode_end"]), 3)
                    if d["joint_episode_end"] else None,
                "median": round(statistics.median(
                    d["joint_episode_end"]), 3)
                    if d["joint_episode_end"] else None,
                "max": round(max(d["joint_episode_end"]), 3)
                    if d["joint_episode_end"] else None,
                "pass": sum(1 for x in d["joint_episode_end"]
                            if x == 0),
                "near": sum(1 for x in d["joint_episode_end"]
                            if 0 < x <= 0.5),
                "mid": sum(1 for x in d["joint_episode_end"]
                           if 0.5 < x <= 1.5),
                "far": sum(1 for x in d["joint_episode_end"]
                           if x > 1.5),
                "decayed_episodes": sum(
                    1 for a, b in zip(d["joint_episode_end"],
                                      d["joint_episode_best"])
                    if a > b),
                "median_giveback": round(statistics.median(
                    [a - b for a, b in zip(d["joint_episode_end"],
                                           d["joint_episode_best"])]), 3)
                    if d["joint_episode_end"] else None},
            "joint_episode_timing": {
                "episodes": len(d["joint_episode_timing"]),
                "measured_rows": len(d["joint_distance"]),
                "median_rows": round(statistics.median(
                    [t["rows"] for t in d["joint_episode_timing"]]), 3)
                    if d["joint_episode_timing"] else None,
                "median_duration_h": round(statistics.median(
                    [(t["last"] - t["start"]) / 3600
                     if t["start"] is not None else 0.0
                     for t in d["joint_episode_timing"]]), 3)
                    if d["joint_episode_timing"] else None,
                "median_best_row": round(statistics.median(
                    [t["best_row"]
                     for t in d["joint_episode_timing"]]), 3)
                    if d["joint_episode_timing"] else None,
                "median_time_to_best_h": round(statistics.median(
                    [(t["best_t"] - t["start"]) / 3600
                     if t["start"] is not None else 0.0
                     for t in d["joint_episode_timing"]]), 3)
                    if d["joint_episode_timing"] else None,
                "best_at_first": sum(
                    1 for t in d["joint_episode_timing"]
                    if t["best_row"] == 1),
                "best_at_last": sum(
                    1 for t in d["joint_episode_timing"]
                    if t["best_row"] == t["rows"])},
            "joint_episode_open": {
                "episodes": len(d["joint_episode_timing"]),
                "open_episodes": sum(
                    1 for t in d["joint_episode_timing"]
                    if t["last"] is not None and anchor_t is not None
                    and anchor_t - t["last"] < 4 * 3600),
                "closed_episodes": sum(
                    1 for t in d["joint_episode_timing"]
                    if t["last"] is not None and anchor_t is not None
                    and anchor_t - t["last"] >= 4 * 3600),
                "unknown_ts_episodes": sum(
                    1 for t in d["joint_episode_timing"]
                    if t["last"] is None or anchor_t is None),
                "open_measured_rows": sum(
                    t["rows"] for t in d["joint_episode_timing"]
                    if t["last"] is not None and anchor_t is not None
                    and anchor_t - t["last"] < 4 * 3600),
                "soonest_close_h": round(min(
                    (t["last"] + 4 * 3600 - anchor_t) / 3600
                    for t in d["joint_episode_timing"]
                    if t["last"] is not None and anchor_t is not None
                    and anchor_t - t["last"] < 4 * 3600), 3)
                    if any(t["last"] is not None
                           and anchor_t is not None
                           and anchor_t - t["last"] < 4 * 3600
                           for t in d["joint_episode_timing"])
                    else None},
            # Cycle 107: final-only episode medians; pooled
            # first/best/last (102-105) mix in open episodes
            # whose stats are provisional (cycle 106).
            "joint_episode_closed_stats": (lambda ci: {
                "closed_episodes": len(ci),
                "first_median": round(statistics.median(
                    [d["joint_episode"][i] for i in ci]), 3)
                    if ci else None,
                "best_median": round(statistics.median(
                    [d["joint_episode_best"][i] for i in ci]), 3)
                    if ci else None,
                "last_median": round(statistics.median(
                    [d["joint_episode_end"][i] for i in ci]), 3)
                    if ci else None,
                "median_giveback": round(statistics.median(
                    [d["joint_episode_end"][i]
                     - d["joint_episode_best"][i] for i in ci]), 3)
                    if ci else None,
                "best_at_first_closed": sum(
                    1 for i in ci
                    if d["joint_episode_timing"][i]["best_row"] == 1),
                "best_at_last_closed": sum(
                    1 for i in ci
                    if d["joint_episode_timing"][i]["best_row"]
                    == d["joint_episode_timing"][i]["rows"])})(
                [i for i, t in enumerate(d["joint_episode_timing"])
                 if t["last"] is not None and anchor_t is not None
                 and anchor_t - t["last"] >= 4 * 3600]),
            # Cycle 108: final-only timing medians; pooled
            # timing (105) mixes in open episodes (106).
            "joint_episode_closed_timing": (lambda ct: {
                "closed_episodes": len(ct),
                "median_rows": round(statistics.median(
                    [t["rows"] for t in ct]), 3) if ct else None,
                "median_duration_h": round(statistics.median(
                    [(t["last"] - t["start"]) / 3600
                     if t["start"] is not None else 0.0
                     for t in ct]), 3) if ct else None,
                "median_best_row": round(statistics.median(
                    [t["best_row"] for t in ct]), 3)
                    if ct else None,
                "median_time_to_best_h": round(statistics.median(
                    [(t["best_t"] - t["start"]) / 3600
                     if t["start"] is not None else 0.0
                     for t in ct]), 3) if ct else None,
                "best_at_first_closed": sum(
                    1 for t in ct if t["best_row"] == 1),
                "best_at_last_closed": sum(
                    1 for t in ct
                    if t["best_row"] == t["rows"])})(
                [t for t in d["joint_episode_timing"]
                 if t["last"] is not None and anchor_t is not None
                 and anchor_t - t["last"] >= 4 * 3600]),
            # Cycle 109: episode supply per symbol; pooled
            # episode medians (102-108) hid that trend episodes
            # are single-symbol (BULL/BEAR 3/3 ETH, BTC 0).
            "joint_episode_symbol_mix": (lambda eps, rows_by,
                    closed_by: {
                "episodes": sum(eps.values()),
                "episodes_by_symbol": dict(eps),
                "measured_rows_by_symbol": dict(rows_by),
                "closed_episodes_by_symbol": dict(closed_by),
                "top_symbol": max(eps, key=eps.get) if eps else None,
                "top_episode_share": round(
                    max(eps.values()) / len(d["joint_episode_timing"]), 3)
                    if eps else None,
                "single_symbol": len(eps) == 1})(
                collections.Counter(
                    t["symbol"] for t in d["joint_episode_timing"]),
                collections.Counter(
                    {s: sum(t["rows"]
                            for t in d["joint_episode_timing"]
                            if t["symbol"] == s)
                     for s in {t["symbol"]
                               for t in d["joint_episode_timing"]}}),
                collections.Counter(
                    t["symbol"] for t in d["joint_episode_timing"]
                    if t["last"] is not None and anchor_t is not None
                    and anchor_t - t["last"] >= 4 * 3600)),
            # Cycle 110: episode arrival gaps; counts/rates
            # (51, 102-109) hid burstiness — BULL episode
            # starts are 123.743h then 27.999h apart (median
            # 75.871h) vs SIDEWAYS median 11.749h, so a
            # mean-rate ETA to 200 hides multi-day droughts.
            "joint_episode_gap": (lambda starts, gaps: {
                "episodes": len(d["joint_episode_timing"]),
                "known_start_episodes": len(starts),
                "unknown_start_episodes":
                    len(d["joint_episode_timing"]) - len(starts),
                "gaps_n": len(gaps),
                "min_gap_h": round(min(gaps), 3) if gaps else None,
                "median_gap_h": round(statistics.median(gaps), 3)
                    if gaps else None,
                "max_gap_h": round(max(gaps), 3) if gaps else None,
                "last_gap_h": round(gaps[-1], 3) if gaps else None})(
                sorted(t["start"] for t in d["joint_episode_timing"]
                       if t["start"] is not None),
                [(b - a) / 3600 for a, b in zip(
                    sorted(t["start"]
                           for t in d["joint_episode_timing"]
                           if t["start"] is not None),
                    sorted(t["start"]
                           for t in d["joint_episode_timing"]
                           if t["start"] is not None)[1:])]),
            # Cycle 111: episode supply per direction; symbol
            # mix (109) hid that measured episodes are
            # single-direction in every regime (BULL 3/3 LONG,
            # BEAR/SIDEWAYS/CHOP all SHORT, zero counter-trend
            # episodes in 1543 verdicts).
            "joint_episode_direction_mix": (lambda eps, rows_by,
                    closed_by: {
                "episodes": sum(eps.values()),
                "episodes_by_direction": dict(eps),
                "measured_rows_by_direction": dict(rows_by),
                "closed_episodes_by_direction": dict(closed_by),
                "top_direction": max(eps, key=eps.get) if eps else None,
                "top_episode_share": round(
                    max(eps.values()) / len(d["joint_episode_timing"]), 3)
                    if eps else None,
                "single_direction": len(eps) == 1})(
                collections.Counter(
                    t["direction"] for t in d["joint_episode_timing"]),
                collections.Counter(
                    {x: sum(t["rows"]
                            for t in d["joint_episode_timing"]
                            if t["direction"] == x)
                     for x in {t["direction"]
                               for t in d["joint_episode_timing"]}}),
                collections.Counter(
                    t["direction"] for t in d["joint_episode_timing"]
                    if t["last"] is not None and anchor_t is not None
                    and anchor_t - t["last"] >= 4 * 3600)),
            # Cycle 112: row concentration inside episodes;
            # symbol/direction/gap mixes (109-111) hid that one
            # episode is half the trend row sample (BULL rows
            # 7/5/2, BEAR 5/4/1, top share 0.5 each; SIDEWAYS
            # top 0.286 over 8). Effective episodes (inverse
            # Herfindahl of row shares) < nominal counts.
            "joint_episode_row_concentration": (lambda rws: {
                "episodes": len(rws),
                "measured_rows": sum(rws),
                "rows_per_episode": sorted(rws, reverse=True),
                "top_episode_rows": max(rws) if rws else 0,
                "top_row_share": round(max(rws) / sum(rws), 3)
                    if rws else None,
                "median_rows": round(statistics.median(rws), 3)
                    if rws else None,
                "singleton_episodes": sum(1 for x in rws if x == 1),
                "singleton_share": round(
                    sum(1 for x in rws if x == 1) / len(rws), 3)
                    if rws else None,
                "effective_episodes": round(
                    1.0 / sum((x / sum(rws)) ** 2 for x in rws), 3)
                    if rws else None})(
                [t["rows"] for t in d["joint_episode_timing"]]),
            # Cycle 113: normalized best position; absolute
            # best_row (105) read row 2 as early-chain, but
            # episodes are short so row 2 is often last —
            # multi-row median position 1.0 BULL/SIDEWAYS,
            # 0.542 BEAR at 1575. Closeness peaks at the end.
            "joint_episode_best_position": (lambda multi, pos,
                    tpos: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_row_position": round(
                    statistics.median(pos), 3) if pos else None,
                "median_time_position": round(
                    statistics.median(tpos), 3) if tpos else None,
                "best_at_end_episodes": sum(
                    1 for x in pos if x == 1.0),
                "best_at_end_share": round(
                    sum(1 for x in pos if x == 1.0) / len(pos), 3)
                    if pos else None,
                "early_half_episodes": sum(
                    1 for x in pos if x <= 0.5),
                "early_half_share": round(
                    sum(1 for x in pos if x <= 0.5) / len(pos), 3)
                    if pos else None})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["start"] is not None
                 and t["last"] is not None
                 and t["last"] > t["start"]],
                [(t["best_row"] - 1) / (t["rows"] - 1)
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["start"] is not None
                 and t["last"] is not None
                 and t["last"] > t["start"]],
                [(t["best_t"] - t["start"]) / (t["last"] - t["start"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["start"] is not None
                 and t["last"] is not None
                 and t["last"] > t["start"]]),
            # Cycle 114: tail after best; normalized position
            # (113) hid the absolute decay window — multi-row
            # tails BULL 0/5/0 rows (median 0, one 3.25h tail),
            # SIDEWAYS 2/0/0/0, BEAR 2/1 (median 1.5 rows,
            # 0.751h, zero-tail 0/2) at 1591. Bear closeness
            # always decays in-episode; bull/sideways usually
            # end at their best.
            "joint_episode_tail_after_best": (lambda multi, tails,
                    tail_h: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_tail_rows": round(
                    statistics.median(tails), 3) if tails else None,
                "max_tail_rows": max(tails) if tails else None,
                "median_tail_h": round(
                    statistics.median(tail_h), 3) if tail_h else None,
                "max_tail_h": round(max(tail_h), 3)
                    if tail_h else None,
                "zero_tail_episodes": sum(
                    1 for x in tails if x == 0),
                "zero_tail_share": round(
                    sum(1 for x in tails if x == 0) / len(tails), 3)
                    if tails else None})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["best_t"] is not None
                 and t["last"] is not None],
                [t["rows"] - t["best_row"]
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["best_t"] is not None
                 and t["last"] is not None],
                [(t["last"] - t["best_t"]) / 3600
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["best_t"] is not None
                 and t["last"] is not None]),
            # Cycle 115: approach rate; first/best/last and
            # position/tail (102-114) hid the SPEED of approach
            # — improvement (first-best ATR) per hour to best.
            # Rate only where best_t > start; best_at_first
            # episodes have no approach interval.
            "joint_episode_approach_rate": (lambda multi, imp,
                    rates: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "improved_episodes": len(imp),
                "best_at_first_episodes": sum(
                    1 for t in multi if t["best_row"] == 1),
                "rate_episodes": len(rates),
                "median_improvement_atr": round(
                    statistics.median([x[0] for x in imp]), 3)
                    if imp else None,
                "median_hours_to_best": round(
                    statistics.median([x[1] for x in rates]), 3)
                    if rates else None,
                "median_rate_atr_per_h": round(
                    statistics.median([x[2] for x in rates]), 3)
                    if rates else None,
                "max_rate_atr_per_h": round(
                    max(x[2] for x in rates), 3)
                    if rates else None})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [(d["joint_episode"][i]
                  - d["joint_episode_best"][i],
                  (t["best_t"] - t["start"]) / 3600
                  if t["best_t"] is not None
                  and t["start"] is not None else None)
                 for i, t in enumerate(d["joint_episode_timing"])
                 if t["rows"] > 1
                 and d["joint_episode"][i]
                 > d["joint_episode_best"][i]],
                [(d["joint_episode"][i]
                  - d["joint_episode_best"][i],
                  (t["best_t"] - t["start"]) / 3600,
                  (d["joint_episode"][i]
                   - d["joint_episode_best"][i])
                  / ((t["best_t"] - t["start"]) / 3600))
                 for i, t in enumerate(d["joint_episode_timing"])
                 if t["rows"] > 1
                 and d["joint_episode"][i]
                 > d["joint_episode_best"][i]
                 and t["best_t"] is not None
                 and t["start"] is not None
                 and t["best_t"] > t["start"]]),
            # Cycle 116: approach components; speed (115) hid
            # WHICH wall moves — clearance closing (market to
            # pivot) vs stop shrinking (geometry) vs binding
            # switch. Driven = larger component delta among
            # improved multi-row episodes.
            "joint_episode_approach_components": (lambda multi,
                    imp, bind: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "improved_episodes": len(imp),
                "clearance_driven_episodes": sum(
                    1 for t in imp
                    if t["first_cd"] - t["best_cd"]
                    > t["first_sd"] - t["best_sd"]),
                "stop_driven_episodes": sum(
                    1 for t in imp
                    if t["first_sd"] - t["best_sd"]
                    > t["first_cd"] - t["best_cd"]),
                "equal_driven_episodes": sum(
                    1 for t in imp
                    if t["first_cd"] - t["best_cd"]
                    == t["first_sd"] - t["best_sd"]),
                "median_clearance_delta_atr": round(
                    statistics.median(
                        [t["first_cd"] - t["best_cd"]
                         for t in imp]), 3) if imp else None,
                "median_stop_delta_atr": round(
                    statistics.median(
                        [t["first_sd"] - t["best_sd"]
                         for t in imp]), 3) if imp else None,
                "binding_at_first": {
                    k: sum(1 for t in d["joint_episode_timing"]
                           if bind(t["first_cd"],
                                   t["first_sd"]) == k)
                    for k in ("clearance", "stop", "tie")},
                "binding_at_best": {
                    k: sum(1 for t in d["joint_episode_timing"]
                           if bind(t["best_cd"],
                                   t["best_sd"]) == k)
                    for k in ("clearance", "stop", "tie")},
                "binding_switch_episodes": sum(
                    1 for t in multi
                    if bind(t["first_cd"], t["first_sd"])
                    != bind(t["best_cd"], t["best_sd"]))})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [t for i, t in enumerate(d["joint_episode_timing"])
                 if t["rows"] > 1
                 and d["joint_episode"][i]
                 > d["joint_episode_best"][i]],
                lambda cd_, sd_: "clearance" if cd_ > sd_
                else "stop" if sd_ > cd_ else "tie"),
            # Cycle 117: episode path; first/best/last (102-116)
            # hid whether approach is monotonic, one jump, or
            # choppy improve/worsen interleaving.
            "joint_episode_path": (lambda multi: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_improvement_steps": round(
                    statistics.median(
                        [t["imp_steps"] for t in multi]), 3)
                    if multi else None,
                "median_worsening_steps": round(
                    statistics.median(
                        [t["wors_steps"] for t in multi]), 3)
                    if multi else None,
                "median_flat_steps": round(
                    statistics.median(
                        [t["flat_steps"] for t in multi]), 3)
                    if multi else None,
                "monotonic_episodes": sum(
                    1 for t in multi
                    if t["imp_steps"] >= 1
                    and t["wors_steps"] == 0),
                "choppy_episodes": sum(
                    1 for t in multi
                    if t["imp_steps"] >= 1
                    and t["wors_steps"] >= 1),
                "never_improved_episodes": sum(
                    1 for t in multi if t["imp_steps"] == 0),
                "median_largest_single_improvement_atr": round(
                    statistics.median(
                        [t["largest_drop"] for t in multi]), 3)
                    if multi else None})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 118: path efficiency; cycle 117 counted steps
            # but not magnitude — net (first-end) vs gross
            # (sum |steps|) separates progress from churn.
            "joint_episode_path_efficiency": (lambda multi, effs: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_gross_movement_atr": round(
                    statistics.median(
                        [t["gross_move"] for _, t in multi]), 3)
                    if multi else None,
                "median_net_improvement_atr": round(
                    statistics.median(
                        [d["joint_episode"][i]
                         - d["joint_episode_end"][i]
                         for i, _ in multi]), 3)
                    if multi else None,
                "median_efficiency": round(
                    statistics.median(effs), 3) if effs else None,
                "efficient_episodes": sum(
                    1 for e in effs if e >= 0.5),
                "churn_episodes": sum(
                    1 for e in effs if 0 <= e < 0.5),
                "net_worse_episodes": sum(
                    1 for i, _ in multi
                    if d["joint_episode"][i]
                    < d["joint_episode_end"][i])})(
                [(i, t) for i, t in
                 enumerate(d["joint_episode_timing"])
                 if t["rows"] > 1],
                [(d["joint_episode"][i]
                  - d["joint_episode_end"][i]) / t["gross_move"]
                 for i, t in enumerate(d["joint_episode_timing"])
                 if t["rows"] > 1 and t["gross_move"] > 0]),
            # Cycle 119: step asymmetry; cycle 118 pooled
            # improvement/worsening movement — split decides
            # whether churn is small gains erased by one large
            # reversal or symmetric noise.
            "joint_episode_step_asymmetry": (lambda multi: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_improvement_movement_atr": round(
                    statistics.median(
                        [t["imp_move"] for t in multi]), 3)
                    if multi else None,
                "median_worsening_movement_atr": round(
                    statistics.median(
                        [t["wors_move"] for t in multi]), 3)
                    if multi else None,
                "median_largest_single_worsening_atr": round(
                    statistics.median(
                        [t["largest_rise"] for t in multi]), 3)
                    if multi else None,
                "improvement_dominant_episodes": sum(
                    1 for t in multi
                    if t["imp_move"] > t["wors_move"]),
                "worsening_dominant_episodes": sum(
                    1 for t in multi
                    if t["wors_move"] > t["imp_move"]),
                "balanced_episodes": sum(
                    1 for t in multi
                    if t["imp_move"] == t["wors_move"])})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 120: step concentration; cycle 119 split
            # movement by side but not whether it is one jump
            # or many small steps — one-jump closeness cannot
            # be reacted to inside the approach at 15m cadence.
            "joint_episode_step_concentration": (lambda multi,
                    imp, wors: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "improvement_episodes": len(imp),
                "worsening_episodes": len(wors),
                "median_largest_improvement_share": round(
                    statistics.median(
                        [t["largest_drop"] / t["imp_move"]
                         for t in imp]), 3) if imp else None,
                "median_largest_worsening_share": round(
                    statistics.median(
                        [t["largest_rise"] / t["wors_move"]
                         for t in wors]), 3) if wors else None,
                "single_jump_improvement_episodes": sum(
                    1 for t in imp
                    if t["largest_drop"] >= 0.5 * t["imp_move"]),
                "single_jump_worsening_episodes": sum(
                    1 for t in wors
                    if t["largest_rise"] >= 0.5 * t["wors_move"])})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["imp_move"] > 0],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["wors_move"] > 0]),
            # Cycle 121: jump timing; cycle 120 showed movement
            # is mostly one jump but not when it lands — an
            # early jump leaves rows to react, a last-step jump
            # exists only on the final print before decay.
            "joint_episode_jump_timing": (lambda multi, imp,
                    wors: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "improvement_episodes": len(imp),
                "worsening_episodes": len(wors),
                "median_largest_drop_position_frac": round(
                    statistics.median(
                        [t["largest_drop_step"] / (t["rows"] - 1)
                         for t in imp]), 3) if imp else None,
                "median_largest_rise_position_frac": round(
                    statistics.median(
                        [t["largest_rise_step"] / (t["rows"] - 1)
                         for t in wors]), 3) if wors else None,
                "early_largest_drop_episodes": sum(
                    1 for t in imp
                    if t["largest_drop_step"] * 2 <= t["rows"] - 1),
                "early_largest_rise_episodes": sum(
                    1 for t in wors
                    if t["largest_rise_step"] * 2 <= t["rows"] - 1)})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["imp_move"] > 0],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["wors_move"] > 0]),
            # Cycle 122: post-jump follow-through; cycle 121
            # showed when the largest jump lands but not whether
            # closeness holds after it — a jump fully given back
            # by episode end is a print, not actionable supply.
            "joint_episode_post_jump": (lambda multi, imp, wors,
                    dfollow, rfollow: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "improvement_episodes": len(imp),
                "worsening_episodes": len(wors),
                "drop_follow_episodes": len(dfollow),
                "rise_follow_episodes": len(rfollow),
                "median_drop_giveback_share": round(
                    statistics.median(
                        [(t["prev_jd"] - t["post_drop_jd"])
                         / t["largest_drop"]
                         for t in dfollow]), 3) if dfollow else None,
                "median_rise_recovery_share": round(
                    statistics.median(
                        [(t["post_rise_jd"] - t["prev_jd"])
                         / t["largest_rise"]
                         for t in rfollow]), 3) if rfollow else None,
                "drop_held_episodes": sum(
                    1 for t in dfollow
                    if t["prev_jd"] <= t["post_drop_jd"]),
                "rise_recovered_episodes": sum(
                    1 for t in rfollow
                    if t["prev_jd"] < t["post_rise_jd"])})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["imp_move"] > 0],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["wors_move"] > 0],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["imp_move"] > 0
                 and t["largest_drop_step"] < t["rows"] - 1],
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1 and t["wors_move"] > 0
                 and t["largest_rise_step"] < t["rows"] - 1]),
            # Cycle 123: dwell near episode best; cycles 120-122
            # showed closeness is one late jump that may give
            # back — dwell rows (jd <= best+0.25) are the window
            # a 15m process actually has to act in.
            "joint_episode_dwell": (lambda multi, dwells: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_dwell_rows": round(
                    statistics.median(
                        [w[0] for w in dwells]), 3)
                    if dwells else None,
                "median_dwell_share": round(
                    statistics.median(
                        [w[0] / t["rows"]
                         for t, w in zip(multi, dwells)]), 3)
                    if dwells else None,
                "median_longest_dwell_run": round(
                    statistics.median(
                        [w[1] for w in dwells]), 3)
                    if dwells else None,
                "single_print_best_episodes": sum(
                    1 for w in dwells if w[0] == 1),
                "dwell_ge2_episodes": sum(
                    1 for w in dwells if w[0] >= 2)})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 124: dwell window position/fragmentation;
            # cycle 123 measured dwell length but not when the
            # window opens/closes or whether it is contiguous —
            # a late or fragmented window is weaker supply than
            # an early contiguous one at equal dwell rows.
            "joint_episode_dwell_window": (lambda multi, wins: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_first_dwell_position_frac": round(
                    statistics.median(
                        [w[0] / (t["rows"] - 1)
                         for t, w in zip(multi, wins)]), 3)
                    if wins else None,
                "median_last_dwell_position_frac": round(
                    statistics.median(
                        [w[1] / (t["rows"] - 1)
                         for t, w in zip(multi, wins)]), 3)
                    if wins else None,
                "median_dwell_span_share": round(
                    statistics.median(
                        [(w[1] - w[0] + 1) / t["rows"]
                         for t, w in zip(multi, wins)]), 3)
                    if wins else None,
                "dwell_at_start_episodes": sum(
                    1 for w in wins if w[0] == 0),
                "dwell_at_end_episodes": sum(
                    1 for t, w in zip(multi, wins)
                    if w[1] == t["rows"] - 1),
                "fragmented_dwell_episodes": sum(
                    1 for w in wins
                    if w[1] - w[0] + 1 > w[2]),
                "contiguous_dwell_episodes": sum(
                    1 for w in wins
                    if w[1] - w[0] + 1 == w[2])})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell_window(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 125: dwell reaction budget in rows; cycle 124
            # placed the window by fraction but not how many 15m
            # bars precede/follow it or how fast closeness decays
            # once it closes — zero reaction rows = unactionable.
            "joint_episode_dwell_reaction": (lambda multi, reacts: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_lead_rows": round(
                    statistics.median([w[0] for w in reacts]), 3)
                    if reacts else None,
                "median_reaction_rows": round(
                    statistics.median([w[1] for w in reacts]), 3)
                    if reacts else None,
                "reaction_ge1_episodes": sum(
                    1 for w in reacts if w[1] >= 1),
                "reaction_ge2_episodes": sum(
                    1 for w in reacts if w[1] >= 2),
                "zero_reaction_episodes": sum(
                    1 for w in reacts if w[1] == 0),
                "median_exit_decay_atr": round(
                    statistics.median(
                        [w[2] for w in reacts if w[2] is not None]), 3)
                    if any(w[2] is not None for w in reacts)
                    else None})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell_reaction(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 126: dwell depth; cycles 123-125 measured
            # length/position/reaction but not whether dwell rows
            # sit near the episode best or hug the +0.25 cap.
            "joint_episode_dwell_depth": (lambda multi, deps: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_dwell_median_excess_atr": round(
                    statistics.median([w[0] for w in deps]), 3)
                    if deps else None,
                "median_dwell_max_excess_atr": round(
                    statistics.median([w[1] for w in deps]), 3)
                    if deps else None,
                "deep_episodes": sum(
                    1 for w in deps if w[0] <= 0.05),
                "shallow_episodes": sum(
                    1 for w in deps if w[0] > 0.05),
                "median_near_best_share": round(
                    statistics.median([w[2] for w in deps]), 3)
                    if deps else None})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell_depth(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 127: dwell trajectory; cycle 126 depth is a
            # static median, but tightening vs loosening excess
            # across the window decides act-early vs act-late.
            "joint_episode_dwell_trajectory": (lambda multi, trs: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_first_dwell_excess_atr": round(
                    statistics.median([w[0] for w in trs]), 3)
                    if trs else None,
                "median_last_dwell_excess_atr": round(
                    statistics.median([w[1] for w in trs]), 3)
                    if trs else None,
                "median_dwell_excess_delta_atr": round(
                    statistics.median([w[2] for w in trs]), 3)
                    if trs else None,
                "tightening_episodes": sum(
                    1 for w in trs if w[2] < -0.05),
                "loosening_episodes": sum(
                    1 for w in trs if w[2] > 0.05),
                "flat_episodes": sum(
                    1 for w in trs if -0.05 <= w[2] <= 0.05),
                "single_dwell_episodes": sum(
                    1 for w in trs if w[3] == 1)})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell_trajectory(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 128: dwell path efficiency; cycle 127 net
            # delta cannot separate monotonic tightening from a
            # round trip, only the former is real-time actionable.
            "joint_episode_dwell_path": (lambda multi, ps: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "median_dwell_total_variation_atr": round(
                    statistics.median([w[0] for w in ps]), 3)
                    if ps else None,
                "median_dwell_path_efficiency": round(
                    statistics.median([w[1] for w in ps]), 3)
                    if ps else None,
                "monotonic_episodes": sum(
                    1 for w in ps if w[1] >= 0.9),
                "mixed_episodes": sum(
                    1 for w in ps if 0.5 <= w[1] < 0.9),
                "choppy_episodes": sum(
                    1 for w in ps if w[1] < 0.5),
                "single_dwell_episodes": sum(
                    1 for w in ps if w[2] == 1)})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell_path(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 129: dwell persistence transitions; cycles
            # 123-128 are retrospective window summaries, but
            # P(stay open next row | dwell now) is the real-time
            # planning number and was unmeasured.
            "joint_episode_dwell_persistence": (lambda multi, trs: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "transitions": sum(sum(w) for w in trs),
                "dwell_to_dwell": sum(w[0] for w in trs),
                "dwell_to_exit": sum(w[1] for w in trs),
                "entry_to_dwell": sum(w[2] for w in trs),
                "non_to_non": sum(w[3] for w in trs),
                "persistence_rate": round(
                    sum(w[0] for w in trs) /
                    (sum(w[0] for w in trs) + sum(w[1] for w in trs)), 3)
                    if sum(w[0] + w[1] for w in trs) else None,
                "entry_rate": round(
                    sum(w[2] for w in trs) /
                    (sum(w[2] for w in trs) + sum(w[3] for w in trs)), 3)
                    if sum(w[2] + w[3] for w in trs) else None})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell_transitions(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 130: dwell run lengths pooled; cycle 129
            # persistence is one-step probability, run lengths
            # are the realised open-window durations.
            "joint_episode_dwell_runs": (lambda multi, runlists: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "dwell_runs": sum(len(w) for w in runlists),
                "total_dwell_rows": sum(sum(w) for w in runlists),
                "median_run_length": round(
                    statistics.median(
                        [n for w in runlists for n in w]), 3)
                    if any(runlists) else None,
                "max_run_length": max(
                    (n for w in runlists for n in w), default=None),
                "runs_ge2": sum(
                    1 for w in runlists for n in w if n >= 2),
                "single_run_episodes": sum(
                    1 for w in runlists if len(w) == 1),
                "multi_run_episodes": sum(
                    1 for w in runlists if len(w) > 1)})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [_dwell_runs(t["jd_seq"])
                 for t in d["joint_episode_timing"]
                 if t["rows"] > 1]),
            # Cycle 131: dwell hazard by run age, censoring
            # separated; P(window closes next row | open a rows)
            # is the planning number pooled lengths cannot give.
            "joint_episode_dwell_hazard": (lambda multi, ages: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "dwell_runs": len(ages),
                "censored_runs": sum(1 for _n, c in ages if c),
                "uncensored_runs": sum(1 for _n, c in ages if not c),
                "hazard_by_age": {
                    str(a): {
                        "at_risk": sum(1 for n, _c in ages if n >= a),
                        "exits": sum(1 for n, c in ages
                                     if n == a and not c),
                        "censored": sum(1 for n, c in ages
                                        if n == a and c),
                        "hazard_rate": round(
                            sum(1 for n, c in ages
                                if n == a and not c) /
                            sum(1 for n, _c in ages if n >= a), 3)}
                    for a in range(
                        1, max((n for n, _c in ages), default=0) + 1)}})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [age for t in d["joint_episode_timing"]
                 if t["rows"] > 1
                 for age in _dwell_run_ages(t["jd_seq"])]),
            # Cycle 132: Kaplan-Meier dwell survival + restricted
            # mean; cumulative P(window still open) is the
            # reaction-budget number per-age hazard cannot give.
            "joint_episode_dwell_survival": (lambda multi, ages: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "dwell_runs": len(ages),
                "censored_runs": sum(1 for _n, c in ages if c),
                "uncensored_runs": sum(1 for _n, c in ages if not c),
                "survival_by_age": _dwell_survival(ages)[0],
                "median_survival_age": _dwell_survival(ages)[1],
                "restricted_mean_rows": _dwell_survival(ages)[2]})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [age for t in d["joint_episode_timing"]
                 if t["rows"] > 1
                 for age in _dwell_run_ages(t["jd_seq"])]),
            # Cycle 133: Greenwood uncertainty on cycle 132
            # survival; point S from 2-4 runs is not a budget.
            "joint_episode_dwell_survival_ci": (lambda multi, ages: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "dwell_runs": len(ages),
                "censored_runs": sum(1 for _n, c in ages if c),
                "uncensored_runs": sum(1 for _n, c in ages if not c),
                "se_by_age": _dwell_survival_ci(ages)[0],
                "ci95_by_age": _dwell_survival_ci(ages)[1],
                "max_ci95_width": _dwell_survival_ci(ages)[2]})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [age for t in d["joint_episode_timing"]
                 if t["rows"] > 1
                 for age in _dwell_run_ages(t["jd_seq"])]),
            # Cycle 134: dwell-run accrual target before cycle
            # 132/133 survival may size a reaction budget.
            "joint_episode_dwell_survival_precision":
                (lambda multi, ages, prec: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "dwell_runs": len(ages),
                "censored_runs": sum(1 for _n, c in ages if c),
                "uncensored_runs": sum(1 for _n, c in ages if not c),
                "target_max_ci95_width": 0.5,
                "current_max_ci95_width": prec[0],
                "current_max_ci95_width_unclamped": prec[1],
                "precision_met": prec[2],
                "required_dwell_runs_est": prec[3],
                "additional_dwell_runs_needed": prec[4],
                "basis": "se_scales_1_over_sqrt_runs_"
                         "same_hazard_censoring_mix"})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [age for t in d["joint_episode_timing"]
                 if t["rows"] > 1
                 for age in _dwell_run_ages(t["jd_seq"])],
                _dwell_survival_precision(
                    [age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])])),
            # Cycle 135: ETA clock for cycle 134 accrual target
            # at the observed dwell-run accrual rate.
            "joint_episode_dwell_precision_eta":
                (lambda multi, ages, prec, span, eta: {
                "episodes": len(d["joint_episode_timing"]),
                "multi_row_episodes": len(multi),
                "singleton_episodes":
                    len(d["joint_episode_timing"]) - len(multi),
                "dwell_runs": len(ages),
                "additional_dwell_runs_needed": prec[4],
                "regime_verdicts": d["verdicts"],
                "runs_per_1000_regime_verdicts": eta[0],
                "additional_regime_verdicts_est": eta[1],
                "observation_span_days": span,
                "runs_per_day": eta[2],
                "eta_days_est": eta[3],
                "basis": "observed_accrual_rate_"
                         "same_regime_mix_not_a_forecast"})(
                [t for t in d["joint_episode_timing"]
                 if t["rows"] > 1],
                [age for t in d["joint_episode_timing"]
                 if t["rows"] > 1
                 for age in _dwell_run_ages(t["jd_seq"])],
                _dwell_survival_precision(
                    [age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])]),
                (round((anchor_t - min(
                    t["start"] for t in d["joint_episode_timing"]
                    if t["rows"] > 1 and t["start"] is not None))
                    / 86400.0, 3)
                 if anchor_t is not None and any(
                    t["rows"] > 1 and t["start"] is not None
                    for t in d["joint_episode_timing"]) else None),
                _dwell_precision_eta(
                    len([age for t in d["joint_episode_timing"]
                         if t["rows"] > 1
                         for age in _dwell_run_ages(t["jd_seq"])]),
                    _dwell_survival_precision(
                        [age for t in d["joint_episode_timing"]
                         if t["rows"] > 1
                         for age in _dwell_run_ages(t["jd_seq"])])[4],
                    d["verdicts"],
                    (round((anchor_t - min(
                        t["start"]
                        for t in d["joint_episode_timing"]
                        if t["rows"] > 1
                        and t["start"] is not None)) / 86400.0, 3)
                     if anchor_t is not None and any(
                        t["rows"] > 1 and t["start"] is not None
                        for t in d["joint_episode_timing"])
                     else None))),
            # Cycle 136: Garwood Poisson CI on cycle 135 ETA.
            "joint_episode_dwell_precision_eta_ci":
                (lambda ages, prec, span, eta, ci: {
                "dwell_runs": len(ages),
                "additional_dwell_runs_needed": prec[4],
                "observation_span_days": span,
                "runs_per_day": eta[2],
                "rate_ci95_per_day": ci[0],
                "eta_days_est": eta[3],
                "eta_ci95_days": ci[1],
                "basis": "garwood_poisson_rate_ci95_"
                         "same_regime_mix_not_a_forecast"})(
                [age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])],
                _dwell_survival_precision([age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])]),
                (round((anchor_t - min(
                        t["start"]
                        for t in d["joint_episode_timing"]
                        if t["rows"] > 1
                        and t["start"] is not None)) / 86400.0, 3)
                     if anchor_t is not None and any(
                        t["rows"] > 1 and t["start"] is not None
                        for t in d["joint_episode_timing"])
                     else None),
                _dwell_precision_eta(
                    len([age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])]),
                    _dwell_survival_precision([age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])])[4],
                    d["verdicts"], (round((anchor_t - min(
                        t["start"]
                        for t in d["joint_episode_timing"]
                        if t["rows"] > 1
                        and t["start"] is not None)) / 86400.0, 3)
                     if anchor_t is not None and any(
                        t["rows"] > 1 and t["start"] is not None
                        for t in d["joint_episode_timing"])
                     else None)),
                _dwell_eta_ci(
                    len([age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])]),
                    _dwell_survival_precision([age for t in d["joint_episode_timing"]
                     if t["rows"] > 1
                     for age in _dwell_run_ages(t["jd_seq"])])[4],
                    (round((anchor_t - min(
                        t["start"]
                        for t in d["joint_episode_timing"]
                        if t["rows"] > 1
                        and t["start"] is not None)) / 86400.0, 3)
                     if anchor_t is not None and any(
                        t["rows"] > 1 and t["start"] is not None
                        for t in d["joint_episode_timing"])
                     else None))),
            "verdict_outcomes": dict(d["verdict_outcomes"]),
            "verdict_directions": dict(d["verdict_directions"]),
            "timing_gate": dict(d["timing_gate"]),
            "last_verdict_utc": d["last_verdict_utc"],
            "last_cand_pos_utc": d["last_cand_pos_utc"],
            "last_wait_or_go_utc": d["last_wait_or_go_utc"],
            "ker_median": round(statistics.median(ker), 3) if ker else None,
            "ker_ge_032": sum(1 for x in ker if x >= 0.32),
            "ker_ge_045": sum(1 for x in ker if x >= 0.45),
            "ker_n": len(ker)}
    return out

def bias_audit(records):
    # Cycle 77: why jayce_bias never flips. Vote rule replicated from
    # portfolio_optimizer (>=2 of BASE/1H/4H same side wins, else BASE).
    # Measured 2026-12-23: BASE 502 bearish/495 bullish but 1H+4H bearish
    # 997/997, so the vote is structurally locked bearish and every LONG
    # is counter-Jayce by construction. Diagnostic only; HTF bearish may
    # be genuine trend (BTC -21% over bundle month), not a proven bug.
    tf = {k: collections.Counter() for k in ("BASE", "1H", "4H")}
    votes = collections.Counter()
    n = 0
    for b in records:
        if not isinstance(b, dict) or not b:
            continue
        n += 1
        vals = {}
        for k in tf:
            vals[k] = str(b.get(k) or "neutral").lower()
            tf[k][vals[k]] += 1
        v = [vals[k] for k in ("BASE", "1H", "4H")
             if vals[k] in ("bullish", "bearish")]
        votes["bearish" if v.count("bearish") >= 2 else
              "bullish" if v.count("bullish") >= 2 else vals["BASE"]] += 1
    locked = None
    if n:
        for side in ("bearish", "bullish"):
            if tf["1H"][side] >= 0.99 * n and tf["4H"][side] >= 0.99 * n:
                locked = side
    return {"records": n,
            "by_timeframe": {k: dict(c) for k, c in tf.items()},
            "vote_outcome": dict(votes), "htf_locked_side": locked}

def format_bias_lines(a):
    return [f"- Jayce bias audit (n={a['records']} jayce files): "
            f"BASE {a['by_timeframe']['BASE']}; 1H {a['by_timeframe']['1H']}; "
            f"4H {a['by_timeframe']['4H']}; vote {a['vote_outcome']}; "
            f"htf_locked_side={a['htf_locked_side']} "
            f"(both HTF unanimous => vote locked regardless of BASE; "
            f"counter-side candidates are counter-Jayce by construction)"]

def format_regime_line(reg, d):
    # Printed buckets must reconcile: pos + zero + missing == verdicts.
    # Omitting missing telemetry made UNKNOWN read "4 verdicts, >0 in 0,
    # zero in 0" (cycle 69).
    return (f"- {reg}: {d['verdicts']} verdicts, candidates>0 in {d['cand_pos']} "
            f"({d['cand_pos_pct']}%), zero in {d['cand_zero']}, "
            f"missing telemetry in {d['cand_missing_telemetry']}; "
            f"binding mentions {d['binding_mentions_total']}/{d['verdicts']} verdicts "
            f"(multi-binding {d['multi_binding_verdicts']}, mentions can exceed verdicts) "
            f"binding {d['binding']}; "
            f"candidates {d['candidates_total']} sources {d['sources']} "
            f"sides {d['sides']}; jayce {d['jayce_bias']}; "
            f"gemini_mode_cand {d['gemini_mode_cand']}; "
            f"gemini_mode_sources {d['gemini_mode_sources']}; "
            f"symbols {d['symbols']}; regime_runs {d['regime_runs']}; "
            f"run_position_cand {d['run_position_cand']}; "
            f"run_origin_cand {d['run_origin_cand']}; "
            f"run_origin_position_cand {d['run_origin_position_cand']}; "
            f"run_preceding_gap_cand {d['run_preceding_gap_cand']}; "
            f"run_gap_position_cand {d['run_gap_position_cand']}; "
            f"registration_cand {d['registration_cand']}; "
            f"registration_binding {d['registration_binding']}; "
            f"registration_sources {d['registration_sources']}; "
            f"registration_timing {d['registration_timing']}; "
            f"symbol_timing {d['symbol_timing']}; "
            f"stop_atr_flags {d['stop_atr_flags']}; "
            f"clearance_stop_quadrants {d['clearance_stop_quadrants']}; "
            f"clearance_margin_bands {d['clearance_margin_bands']}; "
            f"stop_margin_bands {d['stop_margin_bands']}; "
            f"binding_wall {d['binding_wall']}; "
            f"joint_distance {d['joint_distance']}; "
            f"joint_distance_episode {d['joint_distance_episode']}; "
            f"joint_distance_episode_best "
            f"{d['joint_distance_episode_best']}; "
            f"joint_distance_episode_last "
            f"{d['joint_distance_episode_last']}; "
            f"joint_episode_timing {d['joint_episode_timing']}; "
            f"joint_episode_open {d['joint_episode_open']}; "
            f"joint_episode_closed_stats "
            f"{d['joint_episode_closed_stats']}; "
            f"joint_episode_closed_timing "
            f"{d['joint_episode_closed_timing']}; "
            f"joint_episode_symbol_mix "
            f"{d['joint_episode_symbol_mix']}; "
            f"joint_episode_gap {d['joint_episode_gap']}; "
            f"joint_episode_direction_mix "
            f"{d['joint_episode_direction_mix']}; "
            f"joint_episode_row_concentration "
            f"{d['joint_episode_row_concentration']}; "
            f"joint_episode_best_position "
            f"{d['joint_episode_best_position']}; "
            f"joint_episode_tail_after_best "
            f"{d['joint_episode_tail_after_best']}; "
            f"joint_episode_approach_rate "
            f"{d['joint_episode_approach_rate']}; "
            f"joint_episode_approach_components "
            f"{d['joint_episode_approach_components']}; "
            f"joint_episode_path {d['joint_episode_path']}; "
            f"joint_episode_path_efficiency "
            f"{d['joint_episode_path_efficiency']}; "
            f"joint_episode_step_asymmetry "
            f"{d['joint_episode_step_asymmetry']}; "
            f"joint_episode_step_concentration "
            f"{d['joint_episode_step_concentration']}; "
            f"joint_episode_jump_timing "
            f"{d['joint_episode_jump_timing']}; "
            f"joint_episode_post_jump "
            f"{d['joint_episode_post_jump']}; "
            f"joint_episode_dwell "
            f"{d['joint_episode_dwell']}; "
            f"joint_episode_dwell_window "
            f"{d['joint_episode_dwell_window']}; "
            f"joint_episode_dwell_reaction "
            f"{d['joint_episode_dwell_reaction']}; "
            f"joint_episode_dwell_depth "
            f"{d['joint_episode_dwell_depth']}; "
            f"joint_episode_dwell_trajectory "
            f"{d['joint_episode_dwell_trajectory']}; "
            f"joint_episode_dwell_path "
            f"{d['joint_episode_dwell_path']}; "
            f"joint_episode_dwell_persistence "
            f"{d['joint_episode_dwell_persistence']}; "
            f"joint_episode_dwell_runs "
            f"{d['joint_episode_dwell_runs']}; "
            f"joint_episode_dwell_hazard "
            f"{d['joint_episode_dwell_hazard']}; "
            f"joint_episode_dwell_survival "
            f"{d['joint_episode_dwell_survival']}; "
            f"joint_episode_dwell_survival_ci "
            f"{d['joint_episode_dwell_survival_ci']}; "
            f"joint_episode_dwell_survival_precision "
            f"{d['joint_episode_dwell_survival_precision']}; "
            f"joint_episode_dwell_precision_eta "
            f"{d['joint_episode_dwell_precision_eta']}; "
            f"joint_episode_dwell_precision_eta_ci "
            f"{d['joint_episode_dwell_precision_eta_ci']}; "
            f"outcomes {d['verdict_outcomes']} "
            f"timing_gate {d['timing_gate']} directions {d['verdict_directions']}; "
            f"last verdict {d['last_verdict_utc']} cand_pos {d['last_cand_pos_utc']} "
            f"wait/go {d['last_wait_or_go_utc']}; "
            f"KER med {d['ker_median']} (>=0.45: {d['ker_ge_045']}/{d['ker_n']})")

def selftest():
    sig = {
        "a": {"consensus": {"jayce_bias": "bearish", "gemini_mode": "TREND", "gemini_ker": 0.5,
              "optimizer_telemetry": {"candidates_evaluated": 0, "vetoes": [],
              "binding_constraints": ["NO_ELIGIBLE_CANDIDATES_OR_BUDGET"], "candidate_audit": []}}},
        "b": {"consensus": {"jayce_bias": "bearish", "gemini_mode": "WATCH", "gemini_ker": 0.1,
              "optimizer_telemetry": {"candidates_evaluated": 2, "vetoes": ["X(1)"],
              "binding_constraints": ["BELOW_MIN_NET_LCB", "CRITIC_VETO"],
              "candidate_audit": [{"source": "squeeze_brk", "side": "SHORT"}]}}},
        "c": {"consensus": {}}}
    rows = [{"regime": "BULL_TREND", "signal_file": "a", "symbol": "BTCUSDT",
             "verdict": "STAND ASIDE", "direction": "NEUTRAL",
             "ts_utc": "2026-12-20T06:47:21Z"},
            {"regime": "SIDEWAYS_RANGE", "signal_file": "b", "symbol": "ETHUSDT",
             "verdict": "WAIT", "direction": "SHORT",
             "timing_gate": "TIMING_PIVOT_FAIL",
             "ts_utc": "2026-12-23T11:46:12Z"},
            {"regime": "BULL_TREND", "signal_file": "c", "symbol": "BTCUSDT",
             "verdict": "WAIT", "direction": "LONG",
             "timing_gate": "TIMING_PIVOT_FAIL",
             "ts_utc": "2026-12-19T03:45:39Z"}]
    f = funnel(rows, lambda r: sig[r["signal_file"]])
    assert f["BULL_TREND"]["verdicts"] == 2 and f["BULL_TREND"]["cand_zero"] == 1
    assert f["BULL_TREND"]["cand_missing_telemetry"] == 1
    assert f["BULL_TREND"]["ker_ge_045"] == 1 and f["BULL_TREND"]["jayce_bias"] == {"bearish": 1}
    assert f["SIDEWAYS_RANGE"]["cand_pos"] == 1 and f["SIDEWAYS_RANGE"]["cand_pos_pct"] == 100.0
    assert f["SIDEWAYS_RANGE"]["sources"] == {"squeeze_brk": 1}
    assert f["SIDEWAYS_RANGE"]["vetoes"] == {"X": 1}
    for reg, d in f.items():
        assert d["cand_pos"] + d["cand_zero"] + d["cand_missing_telemetry"] == d["verdicts"], reg
    assert f["SIDEWAYS_RANGE"]["binding_mentions_total"] == 2
    assert f["SIDEWAYS_RANGE"]["multi_binding_verdicts"] == 1
    assert f["SIDEWAYS_RANGE"]["candidates_total"] == 1
    # Cycle 75: sides printed beside sources; direction mix is the supply
    # question (BULL 3/15 candidates SHORT, SIDEWAYS 161 SHORT / 25 LONG
    # were JSON-only). Sides must reconcile with candidates_total.
    assert f["SIDEWAYS_RANGE"]["sides"] == {"SHORT": 1}
    for reg, d in f.items():
        assert sum(d["sides"].values()) == d["candidates_total"], reg
    line = format_regime_line("SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    assert "binding mentions 2/1 verdicts" in line and "multi-binding 1" in line
    assert "sides {'SHORT': 1}" in line
    # Cycle 76: binding constraint names/counts printed, not totals only;
    # the names are the supply diagnosis (BULL NO_ELIGIBLE 175/185 vs
    # CRITIC_VETO 5 was JSON-only). Binding must reconcile with mentions.
    for reg, d in f.items():
        assert sum(d["binding"].values()) == d["binding_mentions_total"], reg
    assert "binding {'BELOW_MIN_NET_LCB': 1, 'CRITIC_VETO': 1}" in line
    line = format_regime_line("BULL_TREND", f["BULL_TREND"])
    assert "missing telemetry in 1" in line and "zero in 1" in line
    assert "binding {'NO_ELIGIBLE_CANDIDATES_OR_BUDGET': 1}" in line
    # Cycle 77: HTF lock audit. BASE flips but 1H+4H unanimous bearish
    # locks the vote bearish; mixed HTF must report no lock.
    recs = [{"BASE": "bullish", "1H": "bearish", "4H": "bearish"}] * 60 + \
           [{"BASE": "bearish", "1H": "bearish", "4H": "bearish"}] * 40
    a = bias_audit(recs)
    assert a["records"] == 100 and a["vote_outcome"] == {"bearish": 100}
    assert a["htf_locked_side"] == "bearish"
    assert a["by_timeframe"]["BASE"] == {"bullish": 60, "bearish": 40}
    a2 = bias_audit([{"BASE": "bullish", "1H": "bullish", "4H": "bearish"},
                     {"BASE": "bearish", "1H": "bearish", "4H": "bullish"}])
    assert a2["htf_locked_side"] is None
    assert a2["vote_outcome"] == {"bullish": 1, "bearish": 1}
    assert "htf_locked_side=bearish" in format_bias_lines(a)[0]
    assert bias_audit([])["records"] == 0
    # Cycle 78: mode x candidate cross-tab reconciles to verdicts.
    assert f["BULL_TREND"]["gemini_mode_cand"] == {
        "TREND": {"pos": 0, "zero": 1, "missing": 0},
        "UNKNOWN_MODE": {"pos": 0, "zero": 0, "missing": 1}}
    assert f["SIDEWAYS_RANGE"]["gemini_mode_cand"] == {
        "WATCH": {"pos": 1, "zero": 0, "missing": 0}}
    for reg, d in f.items():
        assert sum(sum(b.values()) for b in d["gemini_mode_cand"].values()) == d["verdicts"], reg
        assert sum(b["pos"] for b in d["gemini_mode_cand"].values()) == d["cand_pos"], reg
    assert "gemini_mode_cand {'WATCH': {'pos': 1" in format_regime_line(
        "SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 79: source x mode reconciles to candidates_total + sources.
    assert f["SIDEWAYS_RANGE"]["gemini_mode_sources"] == {"WATCH": {"squeeze_brk": 1}}
    assert f["BULL_TREND"]["gemini_mode_sources"] == {}
    for reg, d in f.items():
        assert sum(sum(c.values()) for c in d["gemini_mode_sources"].values()) == d["candidates_total"], reg
        agg = collections.Counter()
        for c in d["gemini_mode_sources"].values(): agg.update(c)
        assert dict(agg) == d["sources"], reg
    assert "gemini_mode_sources {'WATCH': {'squeeze_brk': 1}}" in format_regime_line(
        "SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 80: symbol cross-tab reconciles to verdicts/cand_pos/
    # candidates_total/sources per regime.
    assert f["BULL_TREND"]["symbols"] == {"BTCUSDT": {"verdicts": 2, "cand_pos": 0,
        "candidates_total": 0, "sources": {},
        "outcomes": {"STAND ASIDE": 1, "WAIT": 1}}}
    assert f["SIDEWAYS_RANGE"]["symbols"] == {"ETHUSDT": {"verdicts": 1, "cand_pos": 1,
        "candidates_total": 1, "sources": {"squeeze_brk": 1},
        "outcomes": {"WAIT": 1}}}
    for reg, d in f.items():
        assert sum(b["verdicts"] for b in d["symbols"].values()) == d["verdicts"], reg
        assert sum(b["cand_pos"] for b in d["symbols"].values()) == d["cand_pos"], reg
        assert sum(b["candidates_total"] for b in d["symbols"].values()) == d["candidates_total"], reg
        agg = collections.Counter()
        for b in d["symbols"].values(): agg.update(b["sources"])
        assert dict(agg) == d["sources"], reg
    assert "symbols {'ETHUSDT'" in format_regime_line(
        "SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 81: outcome + timing_gate reconcile; outcomes sum to verdicts.
    assert f["BULL_TREND"]["verdict_outcomes"] == {"STAND ASIDE": 1, "WAIT": 1}
    assert f["SIDEWAYS_RANGE"]["verdict_outcomes"] == {"WAIT": 1}
    assert f["BULL_TREND"]["timing_gate"] == {"TIMING_PIVOT_FAIL": 1}
    assert f["SIDEWAYS_RANGE"]["timing_gate"] == {"TIMING_PIVOT_FAIL": 1}
    for reg, d in f.items():
        assert sum(d["verdict_outcomes"].values()) == d["verdicts"], reg
    assert "outcomes {'WAIT': 1} timing_gate {'TIMING_PIVOT_FAIL': 1}" in \
        format_regime_line("SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 82: recency maxima; cand_pos stamp only from cand_pos rows,
    # wait/go only from WAIT/GO, never-cand_pos regime stays None.
    assert f["BULL_TREND"]["last_verdict_utc"] == "2026-12-20T06:47:21Z"
    assert f["BULL_TREND"]["last_cand_pos_utc"] is None
    assert f["BULL_TREND"]["last_wait_or_go_utc"] == "2026-12-19T03:45:39Z"
    assert f["SIDEWAYS_RANGE"]["last_cand_pos_utc"] == "2026-12-23T11:46:12Z"
    assert "last verdict 2026-12-23T11:46:12Z cand_pos 2026-12-23T11:46:12Z" in \
        format_regime_line("SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 83: verdict directions reconcile to verdicts; missing
    # direction counts as UNKNOWN_DIRECTION, never dropped.
    assert f["BULL_TREND"]["verdict_directions"] == {"NEUTRAL": 1, "LONG": 1}
    assert f["SIDEWAYS_RANGE"]["verdict_directions"] == {"SHORT": 1}
    for reg, d in f.items():
        assert sum(d["verdict_directions"].values()) == d["verdicts"], reg
    f3 = funnel([{"regime": "UNKNOWN", "signal_file": "c"}],
                lambda r: sig[r["signal_file"]])
    assert f3["UNKNOWN"]["verdict_directions"] == {"UNKNOWN_DIRECTION": 1}
    assert "directions {'SHORT': 1}" in format_regime_line(
        "SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 84: symbol outcomes reconcile to symbol verdicts and
    # aggregate to regime verdict_outcomes; AR symbols dict shows them.
    for reg, d in f.items():
        agg = collections.Counter()
        for b in d["symbols"].values():
            assert sum(b["outcomes"].values()) == b["verdicts"], reg
            agg.update(b["outcomes"])
        assert dict(agg) == d["verdict_outcomes"], reg
    assert f3["UNKNOWN"]["symbols"]["UNKNOWN_SYMBOL"]["outcomes"] == {
        "UNKNOWN_VERDICT": 1}
    assert "'outcomes': {'WAIT': 1}" in format_regime_line(
        "SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 85: regime persistence runs. BTC BULL rows are consecutive
    # in the BTC subsequence (no candle_close => contiguous) = 1 run of
    # 2; a 30m candle_close gap breaks a run; bars reconcile to symbol
    # verdicts per regime; AR line prints regime_runs.
    assert f["BULL_TREND"]["regime_runs"] == {"BTCUSDT": {
        "runs": 1, "median_bars": 2, "max_bars": 2, "bars": 2}}
    assert f["SIDEWAYS_RANGE"]["regime_runs"]["ETHUSDT"]["bars"] == 1
    for reg, d in f.items():
        for sym, b in d["symbols"].items():
            assert d["regime_runs"][sym]["bars"] == b["verdicts"], reg
    gap_rows = [{"regime": "BULL_TREND", "symbol": "ETHUSDT",
                 "candle_close_utc": t} for t in (
                     "2026-12-23T17:00:00Z", "2026-12-23T17:15:00Z",
                     "2026-12-23T17:45:00Z", "2026-12-23T18:00:00Z",
                     "2026-12-23T18:15:00Z")]
    gr = regime_runs(gap_rows)["BULL_TREND"]["ETHUSDT"]
    assert gr == {"runs": 2, "median_bars": 2.5, "max_bars": 3,
                  "bars": 5}, gr
    assert "regime_runs {'BTCUSDT'" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    # Cycle 86: run-position buckets. Fixture rows: BTC BULL pos1
    # (cand_zero) + pos2 (missing telemetry, WAIT); ETH SIDEWAYS pos1
    # cand_pos WAIT. Gap resets position to 1. Buckets reconcile to
    # verdicts/cand_pos/WAIT+GO per regime; AR prints the dimension.
    assert f["BULL_TREND"]["run_position_cand"] == {
        "1": {"verdicts": 1, "cand_pos": 0, "wait_or_go": 0},
        "2-4": {"verdicts": 1, "cand_pos": 0, "wait_or_go": 1},
        "5-8": {"verdicts": 0, "cand_pos": 0, "wait_or_go": 0},
        "9+": {"verdicts": 0, "cand_pos": 0, "wait_or_go": 0}}
    assert f["SIDEWAYS_RANGE"]["run_position_cand"]["1"] == {
        "verdicts": 1, "cand_pos": 1, "wait_or_go": 1}
    for reg, d in f.items():
        rpc = d["run_position_cand"]
        assert sum(b["verdicts"] for b in rpc.values()) == d["verdicts"], reg
        assert sum(b["cand_pos"] for b in rpc.values()) == d["cand_pos"], reg
        assert sum(b["wait_or_go"] for b in rpc.values()) == \
            d["verdict_outcomes"].get("WAIT", 0) + \
            d["verdict_outcomes"].get("TACTICAL GO", 0), reg
    assert [pos for _r, _s, pos, _o, _g in _run_scan(gap_rows)] == [1, 2, 1, 2, 3]
    # Cycle 87: run origin. Fixture BTC BULL run starts the journal
    # (START); ETH SIDEWAYS likewise; gap_rows restart after a 30m
    # gap keeps origin BULL_TREND (gap-restart, not a transition);
    # a regime change carries the previous regime as origin.
    # Origins reconcile to verdicts/cand_pos/WAIT+GO; AR prints them.
    assert f["BULL_TREND"]["run_origin_cand"] == {"START": {
        "verdicts": 2, "cand_pos": 0, "wait_or_go": 1}}
    assert f["SIDEWAYS_RANGE"]["run_origin_cand"] == {"START": {
        "verdicts": 1, "cand_pos": 1, "wait_or_go": 1}}
    assert [o for _r, _s, _p, o, _g in _run_scan(gap_rows)] == \
        ["START", "START", "BULL_TREND", "BULL_TREND", "BULL_TREND"]
    trans_rows = [{"regime": r, "symbol": "ETHUSDT"} for r in
                  ("SIDEWAYS_RANGE", "BULL_TREND", "BULL_TREND")]
    assert [o for _r, _s, _p, o, _g in _run_scan(trans_rows)] == \
        ["START", "SIDEWAYS_RANGE", "SIDEWAYS_RANGE"]
    for reg, d in f.items():
        roc = d["run_origin_cand"]
        assert sum(b["verdicts"] for b in roc.values()) == d["verdicts"], reg
        assert sum(b["cand_pos"] for b in roc.values()) == d["cand_pos"], reg
        assert sum(b["wait_or_go"] for b in roc.values()) == \
            d["verdict_outcomes"].get("WAIT", 0) + \
            d["verdict_outcomes"].get("TACTICAL GO", 0), reg
    assert "run_origin_cand {'START':" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    assert [_run_bucket(n) for n in (1, 2, 4, 5, 8, 9)] == \
        ["1", "2-4", "2-4", "5-8", "5-8", "9+"]
    assert "run_position_cand {'1':" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    # Cycle 88: origin x position cross reconciles to BOTH marginals
    # (run_origin_cand and run_position_cand) on every counter; the
    # marginals alone could not show bar-1 transition supply vs
    # gap-restart persistence. AR prints the cross.
    assert f["BULL_TREND"]["run_origin_position_cand"] == {"START": {
        "1": {"verdicts": 1, "cand_pos": 0, "wait_or_go": 0},
        "2-4": {"verdicts": 1, "cand_pos": 0, "wait_or_go": 1}}}
    assert f["SIDEWAYS_RANGE"]["run_origin_position_cand"] == {"START": {
        "1": {"verdicts": 1, "cand_pos": 1, "wait_or_go": 1}}}
    for reg, d in f.items():
        for origin, buckets in d["run_origin_position_cand"].items():
            for key in ("verdicts", "cand_pos", "wait_or_go"):
                assert sum(b[key] for b in buckets.values()) == \
                    d["run_origin_cand"][origin][key], (reg, origin, key)
    for reg, d in f.items():
        for bucket, cell in d["run_position_cand"].items():
            for key in ("verdicts", "cand_pos", "wait_or_go"):
                assert sum(b.get(bucket, {}).get(key, 0) for b in
                           d["run_origin_position_cand"].values()) == \
                    cell[key], (reg, bucket, key)
    assert "run_origin_position_cand {'START':" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    # Cycle 89: preceding-gap buckets. Fixture rows carry no
    # candle_close: journal-start runs stay START (contiguous bars
    # inherit), a transition with unparseable closes is gap_unknown,
    # gap_rows restart is gap30 inherited by the whole run. Buckets
    # reconcile to verdicts/cand_pos/WAIT+GO, and the same-regime
    # restart cell (run_origin_cand[regime]) is covered by the
    # non-contiguous buckets; AR prints the dimension.
    assert f["BULL_TREND"]["run_preceding_gap_cand"] == {"START": {
        "verdicts": 2, "cand_pos": 0, "wait_or_go": 1}}
    assert f["SIDEWAYS_RANGE"]["run_preceding_gap_cand"] == {"START": {
        "verdicts": 1, "cand_pos": 1, "wait_or_go": 1}}
    assert [g for _r, _s, _p, _o, g in _run_scan(gap_rows)] == \
        ["START", "START", "gap30", "gap30", "gap30"]
    assert [g for _r, _s, _p, _o, g in _run_scan(trans_rows)] == \
        ["START", "gap_unknown", "gap_unknown"]
    for reg, d in f.items():
        pgc = d["run_preceding_gap_cand"]
        assert sum(b["verdicts"] for b in pgc.values()) == d["verdicts"], reg
        assert sum(b["cand_pos"] for b in pgc.values()) == d["cand_pos"], reg
        assert sum(b["wait_or_go"] for b in pgc.values()) == \
            d["verdict_outcomes"].get("WAIT", 0) + \
            d["verdict_outcomes"].get("TACTICAL GO", 0), reg
        restart = d["run_origin_cand"].get(reg, {})
        assert all(sum(b[key] for name, b in pgc.items()
                       if name not in ("START", "contiguous15"))
                   >= restart.get(key, 0)
                   for key in ("verdicts", "cand_pos", "wait_or_go")), reg
    assert "run_preceding_gap_cand {'START':" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    # Cycle 90: gap x position cross reconciles to BOTH marginals
    # (run_preceding_gap_cand and run_position_cand) on every
    # counter; cycle 89 sized the gap, this locates supply inside
    # the gap30 run. AR prints the cross.
    assert f["BULL_TREND"]["run_gap_position_cand"] == {"START": {
        "1": {"verdicts": 1, "cand_pos": 0, "wait_or_go": 0},
        "2-4": {"verdicts": 1, "cand_pos": 0, "wait_or_go": 1}}}
    assert f["SIDEWAYS_RANGE"]["run_gap_position_cand"] == {"START": {
        "1": {"verdicts": 1, "cand_pos": 1, "wait_or_go": 1}}}
    for reg, d in f.items():
        for gap, buckets in d["run_gap_position_cand"].items():
            for key in ("verdicts", "cand_pos", "wait_or_go"):
                assert sum(b[key] for b in buckets.values()) == \
                    d["run_preceding_gap_cand"][gap][key], (reg, gap, key)
    for reg, d in f.items():
        for bucket, cell in d["run_position_cand"].items():
            for key in ("verdicts", "cand_pos", "wait_or_go"):
                assert sum(b.get(bucket, {}).get(key, 0) for b in
                           d["run_gap_position_cand"].values()) == \
                    cell[key], (reg, bucket, key)
    assert "run_gap_position_cand {'START':" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    # Cycle 91: registration buckets from the backfilled flag.
    # Fixture rows carry no flag => pre_schema; explicit True/False
    # rows land in backfilled/live. Buckets reconcile to verdicts/
    # cand_pos/WAIT+GO; AR prints the dimension.
    assert f["BULL_TREND"]["registration_cand"] == {"pre_schema": {
        "verdicts": 2, "cand_pos": 0, "wait_or_go": 1}}
    assert f["SIDEWAYS_RANGE"]["registration_cand"] == {"pre_schema": {
        "verdicts": 1, "cand_pos": 1, "wait_or_go": 1}}
    reg_rows = [{"regime": "BULL_TREND", "signal_file": "b",
                 "symbol": "ETHUSDT", "verdict": "WAIT",
                 "backfilled": False},
                {"regime": "BULL_TREND", "signal_file": "a",
                 "symbol": "ETHUSDT", "verdict": "STAND ASIDE",
                 "backfilled": True},
                {"regime": "BULL_TREND", "signal_file": "b",
                 "symbol": "ETHUSDT", "verdict": "TACTICAL GO"}]
    fr = funnel(reg_rows, lambda r: sig[r["signal_file"]])
    assert fr["BULL_TREND"]["registration_cand"] == {
        "live": {"verdicts": 1, "cand_pos": 1, "wait_or_go": 1},
        "backfilled": {"verdicts": 1, "cand_pos": 0, "wait_or_go": 0},
        "pre_schema": {"verdicts": 1, "cand_pos": 1, "wait_or_go": 1}}
    for reg, d in list(f.items()) + list(fr.items()):
        rc = d["registration_cand"]
        assert sum(b["verdicts"] for b in rc.values()) == d["verdicts"], reg
        assert sum(b["cand_pos"] for b in rc.values()) == d["cand_pos"], reg
        assert sum(b["wait_or_go"] for b in rc.values()) == \
            d["verdict_outcomes"].get("WAIT", 0) + \
            d["verdict_outcomes"].get("TACTICAL GO", 0), reg
    assert "registration_cand {'pre_schema':" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    # Cycle 92: registration x binding; fixture rows carry no
    # backfilled flag, so all mentions land in pre_schema, and bucket
    # mentions reconcile to the regime binding dict (multi-label).
    assert f["BULL_TREND"]["registration_binding"] == {
        "pre_schema": {"NO_ELIGIBLE_CANDIDATES_OR_BUDGET": 1}}
    assert f["SIDEWAYS_RANGE"]["registration_binding"] == {
        "pre_schema": {"BELOW_MIN_NET_LCB": 1, "CRITIC_VETO": 1}}
    for reg, d in f.items():
        agg = collections.Counter()
        for c in d["registration_binding"].values(): agg.update(c)
        assert dict(agg) == d["binding"], reg
    assert "registration_binding {'pre_schema':" in format_regime_line(
        "BULL_TREND", f["BULL_TREND"])
    # Cycle 93: registration x source; reg fixture live/pre_schema
    # rows both carry sig b (squeeze_brk), backfilled sig a none.
    assert fr["BULL_TREND"]["registration_sources"] == {
        "live": {"squeeze_brk": 1}, "backfilled": {},
        "pre_schema": {"squeeze_brk": 1}}
    assert f["BULL_TREND"]["registration_sources"] == {"pre_schema": {}}
    assert f["SIDEWAYS_RANGE"]["registration_sources"] == {
        "pre_schema": {"squeeze_brk": 1}}
    for reg, d in list(f.items()) + list(fr.items()):
        agg = collections.Counter()
        for c in d["registration_sources"].values(): agg.update(c)
        assert dict(agg) == d["sources"], reg
    assert "registration_sources {'pre_schema':" in format_regime_line(
        "SIDEWAYS_RANGE", f["SIDEWAYS_RANGE"])
    # Cycle 94: registration x timing/clearance; placeholder row
    # (clearance 0.0, no pivot_source) counted, excluded from stats.
    tim_rows = [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "backfilled": False,
         "timing_gate": "TIMING_PIVOT_FAIL", "pivot_clearance_atr": -0.8,
         "pivot_source": "prior20_excl_signal"},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "TACTICAL GO", "backfilled": False,
         "timing_gate": "PASS", "pivot_clearance_atr": 0.4,
         "pivot_source": "prior20_excl_signal"},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "timing_gate": "TIMING_PIVOT_FAIL",
         "pivot_clearance_atr": 0.0, "pivot_source": None},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "timing_gate": "TIMING_PIVOT_FAIL",
         "pivot_clearance_atr": -1.2,
         "pivot_source": "prior20_excl_signal"}]
    ft = funnel(tim_rows, lambda r: sig[r["signal_file"]])
    assert ft["BULL_TREND"]["registration_timing"] == {
        "live": {"timing_gate": {"TIMING_PIVOT_FAIL": 1, "PASS": 1},
                 "clearance_measured_n": 2, "clearance_placeholder_n": 0,
                 "clearance_min": -0.8, "clearance_median": -0.2,
                 "clearance_max": 0.4},
        "pre_schema": {"timing_gate": {"TIMING_PIVOT_FAIL": 2},
                 "clearance_measured_n": 1, "clearance_placeholder_n": 1,
                 "clearance_min": -1.2, "clearance_median": -1.2,
                 "clearance_max": -1.2}}
    for reg, d in list(f.items()) + list(fr.items()) + list(ft.items()):
        agg = collections.Counter()
        for t in d["registration_timing"].values():
            agg.update(t["timing_gate"])
        assert dict(agg) == d["timing_gate"], reg
    assert f["BULL_TREND"]["registration_timing"]["pre_schema"][
        "clearance_measured_n"] == 0
    assert "registration_timing {'live':" in format_regime_line(
        "BULL_TREND", ft["BULL_TREND"])
    # Cycle 95: symbol x timing/clearance; tim_rows are all ETH,
    # add a BTC PASS row to prove symbols stay separate.
    sym_rows = tim_rows + [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "BTCUSDT",
         "verdict": "TACTICAL GO", "backfilled": False,
         "timing_gate": "PASS", "pivot_clearance_atr": 0.9,
         "pivot_source": "prior20_excl_signal"}]
    fs = funnel(sym_rows, lambda r: sig[r["signal_file"]])
    assert fs["BULL_TREND"]["symbol_timing"] == {
        "ETHUSDT": {"timing_gate": {"TIMING_PIVOT_FAIL": 3, "PASS": 1},
                 "clearance_measured_n": 3, "clearance_placeholder_n": 1,
                 "clearance_min": -1.2, "clearance_median": -0.8,
                 "clearance_max": 0.4},
        "BTCUSDT": {"timing_gate": {"PASS": 1},
                 "clearance_measured_n": 1, "clearance_placeholder_n": 0,
                 "clearance_min": 0.9, "clearance_median": 0.9,
                 "clearance_max": 0.9}}
    for reg, d in list(f.items()) + list(fr.items()) + list(ft.items()) + list(fs.items()):
        agg = collections.Counter()
        for t in d["symbol_timing"].values():
            agg.update(t["timing_gate"])
        assert dict(agg) == d["timing_gate"], reg
    assert "symbol_timing {'ETHUSDT':" in format_regime_line(
        "BULL_TREND", fs["BULL_TREND"])
    # Cycle 96: stop_atr x timing_flags; outlier/clean buckets,
    # symbols separate, rows reconcile to numeric-stop_atr rows.
    flag_rows = [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "timing_flags": ["STOP_ATR_OUTLIER"],
         "stop_atr": 2.9},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "timing_flags": [], "stop_atr": 1.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "BTCUSDT",
         "verdict": "WAIT", "timing_flags": ["STOP_ATR_OUTLIER"],
         "stop_atr": 3.1},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "BTCUSDT",
         "verdict": "STAND ASIDE", "timing_flags": [], "stop_atr": None}]
    ff = funnel(flag_rows, lambda r: sig[r["signal_file"]])
    assert ff["BULL_TREND"]["stop_atr_flags"] == {
        "STOP_ATR_OUTLIER": {"rows": 2,
            "symbols": {"ETHUSDT": 1, "BTCUSDT": 1},
            "stop_atr_min": 2.9, "stop_atr_median": 3.0,
            "stop_atr_max": 3.1},
        "CLEAN": {"rows": 1, "symbols": {"ETHUSDT": 1},
            "stop_atr_min": 1.5, "stop_atr_median": 1.5,
            "stop_atr_max": 1.5}}
    for reg, d in list(f.items()) + list(ff.items()):
        assert sum(t["rows"] for t in d["stop_atr_flags"].values()) == \
            sum(1 for r in (rows if d in f.values() else flag_rows)
                if (r.get("regime") or "UNKNOWN") == reg
                and isinstance(r.get("stop_atr"), (int, float))), reg
    assert f["BULL_TREND"]["stop_atr_flags"] == {}
    assert "stop_atr_flags {'STOP_ATR_OUTLIER':" in format_regime_line(
        "BULL_TREND", ff["BULL_TREND"])
    # Cycle 97: clearance x stop quadrants; all four cells,
    # placeholder (pivot_source None) excluded, sums reconcile.
    quad_rows = [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.8, "stop_atr": 2.9},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.5, "stop_atr": 1.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": 0.4, "stop_atr": 0.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "TACTICAL GO", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": 0.4, "stop_atr": 1.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": None,
         "pivot_clearance_atr": 0.0, "stop_atr": 2.9}]
    fq = funnel(quad_rows, lambda r: sig[r["signal_file"]])
    assert fq["BULL_TREND"]["clearance_stop_quadrants"] == {
        "measured_n": 4, "both_bad": 1, "clearance_only": 1,
        "stop_only": 1, "neither": 1}
    for reg, d in list(f.items()) + list(fq.items()):
        q = d["clearance_stop_quadrants"]
        assert q["both_bad"] + q["clearance_only"] + q["stop_only"] \
            + q["neither"] == q["measured_n"], reg
    assert f["BULL_TREND"]["clearance_stop_quadrants"]["measured_n"] == 0
    assert "clearance_stop_quadrants {'measured_n': 4" in \
        format_regime_line("BULL_TREND", fq["BULL_TREND"])
    # Cycle 98: clearance margin bands; boundaries d=0/0.5/1.5,
    # placeholder excluded, bands reconcile to measured_n.
    band_rows = [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "TACTICAL GO", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": 0.25},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.25},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -1.25},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -1.26},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": None,
         "pivot_clearance_atr": 0.0}]
    fb = funnel(band_rows, lambda r: sig[r["signal_file"]])
    assert fb["BULL_TREND"]["clearance_margin_bands"] == {
        "measured_n": 4, "pass": 1, "near": 1, "mid": 1, "far": 1}
    for reg, d in list(f.items()) + list(fb.items()):
        mb = d["clearance_margin_bands"]
        assert mb["pass"] + mb["near"] + mb["mid"] + mb["far"] \
            == mb["measured_n"], reg
    assert f["BULL_TREND"]["clearance_margin_bands"]["measured_n"] == 0
    assert "clearance_margin_bands {'measured_n': 4" in \
        format_regime_line("BULL_TREND", fb["BULL_TREND"])
    # Cycle 99: stop margin bands; boundaries d=0/0.5/1.0, tight
    # stop counted by distance (never pass), placeholder excluded.
    stop_rows = [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.5, "stop_atr": 2.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.5, "stop_atr": 3.0},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.5, "stop_atr": 3.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.5, "stop_atr": 0.1},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.5, "stop_atr": 4.0},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": None,
         "pivot_clearance_atr": 0.0, "stop_atr": 3.0}]
    fs = funnel(stop_rows, lambda r: sig[r["signal_file"]])
    assert fs["BULL_TREND"]["stop_margin_bands"] == {
        "measured_n": 5, "pass": 1, "near": 1, "mid": 2, "far": 1}
    for reg, d in list(f.items()) + list(fs.items()):
        sb2 = d["stop_margin_bands"]
        assert sb2["pass"] + sb2["near"] + sb2["mid"] + sb2["far"] \
            == sb2["measured_n"], reg
        assert sb2["measured_n"] == \
            d["clearance_stop_quadrants"]["measured_n"], reg
    assert f["BULL_TREND"]["stop_margin_bands"]["measured_n"] == 0
    assert "stop_margin_bands {'measured_n': 5" in \
        format_regime_line("BULL_TREND", fs["BULL_TREND"])
    # Cycle 100: binding wall; clearance/stop/tie/both-pass,
    # placeholder excluded, buckets reconcile to measured_n.
    bw_rows = [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.5, "stop_atr": 2.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": 0.0, "stop_atr": 3.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.25, "stop_atr": 3.0},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "TACTICAL GO", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": 0.5, "stop_atr": 1.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": None,
         "pivot_clearance_atr": 0.0, "stop_atr": 3.0}]
    fw = funnel(bw_rows, lambda r: sig[r["signal_file"]])
    assert fw["BULL_TREND"]["binding_wall"] == {
        "measured_n": 4, "clearance_binding": 1,
        "stop_binding": 1, "tie_or_pass": 2}
    for reg, d in list(f.items()) + list(fw.items()):
        bw = d["binding_wall"]
        assert bw["clearance_binding"] + bw["stop_binding"] \
            + bw["tie_or_pass"] == bw["measured_n"] == \
            d["clearance_stop_quadrants"]["measured_n"], reg
    assert f["BULL_TREND"]["binding_wall"]["measured_n"] == 0
    assert "binding_wall {'measured_n': 4" in \
        format_regime_line("BULL_TREND", fw["BULL_TREND"])
    # Cycle 101: joint distance; both-pass/near/mid/far
    # boundaries, stop-side max, placeholder excluded.
    jd_rows = [
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "TACTICAL GO", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": 0.5, "stop_atr": 1.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -0.25, "stop_atr": 2.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": 0.0, "stop_atr": 4.0},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": "prior20_excl_signal",
         "pivot_clearance_atr": -1.26, "stop_atr": 1.5},
        {"regime": "BULL_TREND", "signal_file": "b", "symbol": "ETHUSDT",
         "verdict": "WAIT", "pivot_source": None,
         "pivot_clearance_atr": 0.0, "stop_atr": 3.0}]
    fj = funnel(jd_rows, lambda r: sig[r["signal_file"]])
    assert fj["BULL_TREND"]["joint_distance"] == {
        "measured_n": 4, "min": 0.0, "median": 1.0, "max": 1.51,
        "pass": 1, "near": 1, "mid": 1, "far": 1}
    for reg, d in list(f.items()) + list(fj.items()):
        jd = d["joint_distance"]
        assert jd["pass"] + jd["near"] + jd["mid"] + jd["far"] \
            == jd["measured_n"] == \
            d["binding_wall"]["measured_n"], reg
    assert f["BULL_TREND"]["joint_distance"]["measured_n"] == 0
    assert f["BULL_TREND"]["joint_distance"]["median"] is None
    assert "joint_distance {'measured_n': 4" in \
        format_regime_line("BULL_TREND", fj["BULL_TREND"])
    # Cycle 102: episode-first joint distance; 4h chain counted
    # once (first row wins), >4h / new symbol / new direction /
    # missing ts = new episode, placeholder excluded.
    def _ep(ts, sym, direction, clearance, stop, source="prior20_excl_signal"):
        r = {"regime": "BULL_TREND", "signal_file": "b", "symbol": sym,
             "verdict": "WAIT", "direction": direction,
             "pivot_source": source, "pivot_clearance_atr": clearance,
             "stop_atr": stop}
        if ts:
            r["ts_utc"] = ts
        return r
    fe = funnel([
        _ep("2026-12-25T00:00:00Z", "ETHUSDT", "LONG", -0.25, 2.5),
        _ep("2026-12-25T01:00:00Z", "ETHUSDT", "LONG", 0.5, 1.5),
        _ep("2026-12-25T01:30:00Z", "ETHUSDT", "LONG", -0.75, 1.5),
        _ep("2026-12-25T06:00:00Z", "ETHUSDT", "LONG", -1.26, 1.5),
        _ep("2026-12-25T06:00:00Z", "BTCUSDT", "LONG", 0.5, 1.5),
        _ep("2026-12-25T06:00:00Z", "ETHUSDT", "SHORT", -0.75, 1.5),
        _ep("2026-12-25T06:00:00Z", "ETHUSDT", "LONG", 0.0, 3.0, None),
        _ep(None, "ETHUSDT", "LONG", -0.25, 2.5)],
        lambda r: sig[r["signal_file"]])
    assert fe["BULL_TREND"]["joint_distance_episode"] == {
        "episodes": 5, "measured_rows": 7, "min": 0.0,
        "median": 0.5, "max": 1.51, "pass": 1, "near": 2,
        "mid": 1, "far": 1}
    for reg, d in list(f.items()) + list(fe.items()):
        je = d["joint_distance_episode"]
        assert je["pass"] + je["near"] + je["mid"] + je["far"] \
            == je["episodes"] <= je["measured_rows"] == \
            d["joint_distance"]["measured_n"], reg
    assert f["BULL_TREND"]["joint_distance_episode"]["episodes"] == 0
    assert f["BULL_TREND"]["joint_distance_episode"]["median"] is None
    assert "joint_distance_episode {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 103: episode-best; chained row improves episode 1
    # from 0.5 to 0.0, others unimproved.
    assert fe["BULL_TREND"]["joint_distance_episode_best"] == {
        "episodes": 5, "measured_rows": 7, "min": 0.0,
        "median": 0.5, "max": 1.51, "pass": 2, "near": 1,
        "mid": 1, "far": 1, "improved_episodes": 1,
        "median_improvement": 0.0}
    for reg, d in list(f.items()) + list(fe.items()):
        jb = d["joint_distance_episode_best"]
        assert jb["pass"] + jb["near"] + jb["mid"] + jb["far"] \
            == jb["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert jb["improved_episodes"] <= jb["episodes"], reg
    assert f["BULL_TREND"]["joint_distance_episode_best"]["median"] is None
    assert f["BULL_TREND"]["joint_distance_episode_best"]["median_improvement"] is None
    assert "joint_distance_episode_best {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 104: episode-last; episode 1 improves 0.5 -> 0.0
    # then decays to 1.0 by its final chained row.
    assert fe["BULL_TREND"]["joint_distance_episode_last"] == {
        "episodes": 5, "measured_rows": 7, "min": 0.0,
        "median": 1.0, "max": 1.51, "pass": 1, "near": 1,
        "mid": 2, "far": 1, "decayed_episodes": 1,
        "median_giveback": 0.0}
    for reg, d in list(f.items()) + list(fe.items()):
        jl = d["joint_distance_episode_last"]
        assert jl["pass"] + jl["near"] + jl["mid"] + jl["far"] \
            == jl["episodes"] == \
            d["joint_distance_episode"]["episodes"] == \
            d["joint_distance_episode_best"]["episodes"], reg
        assert jl["decayed_episodes"] <= jl["episodes"], reg
    assert f["BULL_TREND"]["joint_distance_episode_last"]["median"] is None
    assert f["BULL_TREND"]["joint_distance_episode_last"]["median_giveback"] is None
    assert "joint_distance_episode_last {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 105: episode timing; episode 1 best at row 2 of 3
    # after 1.0h, other 4 episodes singletons (best first+last).
    assert fe["BULL_TREND"]["joint_episode_timing"] == {
        "episodes": 5, "measured_rows": 7, "median_rows": 1,
        "median_duration_h": 0.0, "median_best_row": 1,
        "median_time_to_best_h": 0.0, "best_at_first": 4,
        "best_at_last": 4}
    for reg, d in list(f.items()) + list(fe.items()):
        jt = d["joint_episode_timing"]
        assert jt["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert jt["best_at_first"] <= jt["episodes"], reg
        assert jt["best_at_last"] <= jt["episodes"], reg
        assert jt["measured_rows"] == \
            d["joint_distance"]["measured_n"], reg
    assert f["BULL_TREND"]["joint_episode_timing"]["median_rows"] is None
    assert f["BULL_TREND"]["joint_episode_timing"]["median_time_to_best_h"] is None
    assert "joint_episode_timing {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 106: open episodes; anchor = max ts 06:00Z, episode 1
    # ended 01:30 (closed, 4.5h), 3 singletons end at anchor
    # (open), missing-ts episode unknown.
    assert fe["BULL_TREND"]["joint_episode_open"] == {
        "episodes": 5, "open_episodes": 3, "closed_episodes": 1,
        "unknown_ts_episodes": 1, "open_measured_rows": 3,
        "soonest_close_h": 4.0}
    for reg, d in list(f.items()) + list(fe.items()):
        jo = d["joint_episode_open"]
        assert jo["open_episodes"] + jo["closed_episodes"] \
            + jo["unknown_ts_episodes"] == jo["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert jo["open_measured_rows"] <= \
            d["joint_distance"]["measured_n"], reg
    assert f["BULL_TREND"]["joint_episode_open"][
        "soonest_close_h"] is None
    assert "joint_episode_open {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 107: closed-only stats; fixture's 1 closed episode
    # first 0.5 / best 0.0 / last 1.0, best at neither end.
    assert fe["BULL_TREND"]["joint_episode_closed_stats"] == {
        "closed_episodes": 1, "first_median": 0.5,
        "best_median": 0.0, "last_median": 1.0,
        "median_giveback": 1.0, "best_at_first_closed": 0,
        "best_at_last_closed": 0}
    for reg, d in list(f.items()) + list(fe.items()):
        cs = d["joint_episode_closed_stats"]
        assert cs["closed_episodes"] == \
            d["joint_episode_open"]["closed_episodes"], reg
        assert cs["best_at_first_closed"] <= \
            cs["closed_episodes"], reg
        assert cs["best_at_last_closed"] <= \
            cs["closed_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_closed_stats"][
        "best_median"] is None
    assert "joint_episode_closed_stats {'closed_episodes': 1" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 108: closed-only timing; fixture's 1 closed episode
    # 3 rows / 1.5h, best row 2 after 1.0h, neither end.
    assert fe["BULL_TREND"]["joint_episode_closed_timing"] == {
        "closed_episodes": 1, "median_rows": 3,
        "median_duration_h": 1.5, "median_best_row": 2,
        "median_time_to_best_h": 1.0, "best_at_first_closed": 0,
        "best_at_last_closed": 0}
    for reg, d in list(f.items()) + list(fe.items()):
        ct = d["joint_episode_closed_timing"]
        assert ct["closed_episodes"] == \
            d["joint_episode_open"]["closed_episodes"] == \
            d["joint_episode_closed_stats"]["closed_episodes"], reg
        assert ct["best_at_first_closed"] <= \
            ct["closed_episodes"], reg
        assert ct["best_at_last_closed"] <= \
            ct["closed_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_closed_timing"][
        "median_rows"] is None
    assert "joint_episode_closed_timing {'closed_episodes': 1" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 109: symbol mix; fixture 5 episodes ETH 4 / BTC 1,
    # rows ETH 6 / BTC 1, closed ETH 1, top share 0.8.
    assert fe["BULL_TREND"]["joint_episode_symbol_mix"] == {
        "episodes": 5,
        "episodes_by_symbol": {"ETHUSDT": 4, "BTCUSDT": 1},
        "measured_rows_by_symbol": {"ETHUSDT": 6, "BTCUSDT": 1},
        "closed_episodes_by_symbol": {"ETHUSDT": 1},
        "top_symbol": "ETHUSDT", "top_episode_share": 0.8,
        "single_symbol": False}
    for reg, d in list(f.items()) + list(fe.items()):
        sm = d["joint_episode_symbol_mix"]
        assert sum(sm["episodes_by_symbol"].values()) == \
            sm["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert sum(sm["measured_rows_by_symbol"].values()) == \
            d["joint_distance"]["measured_n"], reg
        assert sum(sm["closed_episodes_by_symbol"].values()) == \
            d["joint_episode_open"]["closed_episodes"], reg
        assert sm["single_symbol"] == \
            (len(sm["episodes_by_symbol"]) == 1), reg
    assert f["BULL_TREND"]["joint_episode_symbol_mix"][
        "top_symbol"] is None
    assert "joint_episode_symbol_mix {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 110: episode gaps; fixture starts 00:00 + 3x 06:00
    # + 1 missing => gaps [6, 0, 0] in sorted-start order.
    assert fe["BULL_TREND"]["joint_episode_gap"] == {
        "episodes": 5, "known_start_episodes": 4,
        "unknown_start_episodes": 1, "gaps_n": 3,
        "min_gap_h": 0.0, "median_gap_h": 0.0,
        "max_gap_h": 6.0, "last_gap_h": 0.0}
    for reg, d in list(f.items()) + list(fe.items()):
        jg = d["joint_episode_gap"]
        assert jg["known_start_episodes"] \
            + jg["unknown_start_episodes"] == jg["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert jg["gaps_n"] == \
            max(jg["known_start_episodes"] - 1, 0), reg
    assert f["BULL_TREND"]["joint_episode_gap"][
        "median_gap_h"] is None
    assert "joint_episode_gap {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 111: direction mix; fixture 5 episodes LONG 4 /
    # SHORT 1, rows LONG 6 / SHORT 1, closed LONG 1, share 0.8.
    assert fe["BULL_TREND"]["joint_episode_direction_mix"] == {
        "episodes": 5,
        "episodes_by_direction": {"LONG": 4, "SHORT": 1},
        "measured_rows_by_direction": {"LONG": 6, "SHORT": 1},
        "closed_episodes_by_direction": {"LONG": 1},
        "top_direction": "LONG", "top_episode_share": 0.8,
        "single_direction": False}
    for reg, d in list(f.items()) + list(fe.items()):
        dm = d["joint_episode_direction_mix"]
        assert sum(dm["episodes_by_direction"].values()) == \
            dm["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert sum(dm["measured_rows_by_direction"].values()) == \
            d["joint_distance"]["measured_n"], reg
        assert sum(dm["closed_episodes_by_direction"].values()) == \
            d["joint_episode_open"]["closed_episodes"], reg
        assert dm["single_direction"] == \
            (len(dm["episodes_by_direction"]) == 1), reg
    assert f["BULL_TREND"]["joint_episode_direction_mix"][
        "top_direction"] is None
    assert "joint_episode_direction_mix {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 112: row concentration; fixture rows 3/1/1/1/1,
    # top share 3/7=0.429, singletons 4/5, effective 49/13.
    assert fe["BULL_TREND"]["joint_episode_row_concentration"] == {
        "episodes": 5, "measured_rows": 7,
        "rows_per_episode": [3, 1, 1, 1, 1],
        "top_episode_rows": 3, "top_row_share": 0.429,
        "median_rows": 1, "singleton_episodes": 4,
        "singleton_share": 0.8, "effective_episodes": 3.769}
    for reg, d in list(f.items()) + list(fe.items()):
        rc = d["joint_episode_row_concentration"]
        assert len(rc["rows_per_episode"]) == rc["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert sum(rc["rows_per_episode"]) == \
            rc["measured_rows"] == \
            d["joint_distance"]["measured_n"], reg
        assert rc["rows_per_episode"] == \
            sorted(rc["rows_per_episode"], reverse=True), reg
        if rc["episodes"]:
            assert 1 <= rc["effective_episodes"] <= \
                rc["episodes"], reg
            assert rc["singleton_episodes"] <= rc["episodes"], reg
    assert f["BULL_TREND"]["joint_episode_row_concentration"][
        "effective_episodes"] is None
    assert "joint_episode_row_concentration {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 113: normalized best position; fixture 1 multi
    # episode rows 3 best row 2 at 1.0h of 1.5h, 4 singletons.
    assert fe["BULL_TREND"]["joint_episode_best_position"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "median_row_position": 0.5,
        "median_time_position": 0.667, "best_at_end_episodes": 0,
        "best_at_end_share": 0.0, "early_half_episodes": 1,
        "early_half_share": 1.0}
    for reg, d in list(f.items()) + list(fe.items()):
        bp = d["joint_episode_best_position"]
        assert bp["multi_row_episodes"] + \
            bp["singleton_episodes"] == bp["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert bp["best_at_end_episodes"] <= \
            bp["multi_row_episodes"], reg
        assert bp["early_half_episodes"] <= \
            bp["multi_row_episodes"], reg
        if bp["multi_row_episodes"]:
            assert 0 <= bp["median_row_position"] <= 1, reg
            assert 0 <= bp["median_time_position"] <= 1, reg
    assert f["BULL_TREND"]["joint_episode_best_position"][
        "median_row_position"] is None
    assert "joint_episode_best_position {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 114: tail after best; fixture multi episode rows 3
    # best row 2 at 1.0h of 1.5h -> tail 1 row / 0.5h.
    assert fe["BULL_TREND"]["joint_episode_tail_after_best"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "median_tail_rows": 1,
        "max_tail_rows": 1, "median_tail_h": 0.5,
        "max_tail_h": 0.5, "zero_tail_episodes": 0,
        "zero_tail_share": 0.0}
    for reg, d in list(f.items()) + list(fe.items()):
        tb = d["joint_episode_tail_after_best"]
        assert tb["multi_row_episodes"] + \
            tb["singleton_episodes"] == tb["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert tb["zero_tail_episodes"] <= \
            tb["multi_row_episodes"], reg
        if tb["multi_row_episodes"]:
            assert tb["median_tail_rows"] <= \
                tb["max_tail_rows"], reg
            assert tb["median_tail_h"] <= tb["max_tail_h"], reg
    assert f["BULL_TREND"]["joint_episode_tail_after_best"][
        "median_tail_rows"] is None
    assert "joint_episode_tail_after_best {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 115: approach rate; fixture multi episode first
    # 0.5 -> best 0.0 in 1.0h = 0.5 ATR/h.
    assert fe["BULL_TREND"]["joint_episode_approach_rate"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "improved_episodes": 1,
        "best_at_first_episodes": 0, "rate_episodes": 1,
        "median_improvement_atr": 0.5,
        "median_hours_to_best": 1.0,
        "median_rate_atr_per_h": 0.5,
        "max_rate_atr_per_h": 0.5}
    for reg, d in list(f.items()) + list(fe.items()):
        ar = d["joint_episode_approach_rate"]
        assert ar["multi_row_episodes"] + \
            ar["singleton_episodes"] == ar["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert ar["improved_episodes"] + \
            ar["best_at_first_episodes"] <= \
            ar["multi_row_episodes"], reg
        assert ar["rate_episodes"] <= \
            ar["improved_episodes"], reg
        if ar["rate_episodes"]:
            assert ar["median_rate_atr_per_h"] <= \
                ar["max_rate_atr_per_h"], reg
    assert f["BULL_TREND"]["joint_episode_approach_rate"][
        "median_rate_atr_per_h"] is None
    assert "joint_episode_approach_rate {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 116: approach components; fixture multi episode
    # cd 0.5->0.0, sd 0->0 = clearance-driven, binding
    # clearance->tie switch.
    assert fe["BULL_TREND"]["joint_episode_approach_components"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "improved_episodes": 1,
        "clearance_driven_episodes": 1,
        "stop_driven_episodes": 0, "equal_driven_episodes": 0,
        "median_clearance_delta_atr": 0.5,
        "median_stop_delta_atr": 0.0,
        "binding_at_first": {"clearance": 4, "stop": 0, "tie": 1},
        "binding_at_best": {"clearance": 3, "stop": 0, "tie": 2},
        "binding_switch_episodes": 1}
    for reg, d in list(f.items()) + list(fe.items()):
        ac = d["joint_episode_approach_components"]
        assert ac["multi_row_episodes"] + \
            ac["singleton_episodes"] == ac["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert ac["clearance_driven_episodes"] + \
            ac["stop_driven_episodes"] + \
            ac["equal_driven_episodes"] == \
            ac["improved_episodes"] <= \
            ac["multi_row_episodes"], reg
        assert sum(ac["binding_at_first"].values()) == \
            ac["episodes"], reg
        assert sum(ac["binding_at_best"].values()) == \
            ac["episodes"], reg
        assert ac["binding_switch_episodes"] <= \
            ac["multi_row_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_approach_components"][
        "median_clearance_delta_atr"] is None
    assert "joint_episode_approach_components {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 117: episode path; fixture multi episode joint
    # 0.5 -> 0.0 -> 1.0 = 1 improvement + 1 worsening step,
    # choppy, largest single drop 0.5.
    assert fe["BULL_TREND"]["joint_episode_path"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "median_improvement_steps": 1,
        "median_worsening_steps": 1, "median_flat_steps": 0,
        "monotonic_episodes": 0, "choppy_episodes": 1,
        "never_improved_episodes": 0,
        "median_largest_single_improvement_atr": 0.5}
    for reg, d in list(f.items()) + list(fe.items()):
        jp = d["joint_episode_path"]
        assert jp["multi_row_episodes"] + \
            jp["singleton_episodes"] == jp["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert jp["monotonic_episodes"] + \
            jp["choppy_episodes"] + \
            jp["never_improved_episodes"] == \
            jp["multi_row_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_path"][
        "median_improvement_steps"] is None
    assert "joint_episode_path {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 118: path efficiency; fixture multi episode joint
    # 0.5 -> 0.0 -> 1.0 = gross 1.5, net -0.5, efficiency -1/3,
    # net_worse (movement was churn, ended farther than start).
    assert fe["BULL_TREND"]["joint_episode_path_efficiency"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_gross_movement_atr": 1.5,
        "median_net_improvement_atr": -0.5,
        "median_efficiency": -0.333,
        "efficient_episodes": 0, "churn_episodes": 0,
        "net_worse_episodes": 1}
    for reg, d in list(f.items()) + list(fe.items()):
        pe = d["joint_episode_path_efficiency"]
        assert pe["multi_row_episodes"] + \
            pe["singleton_episodes"] == pe["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert pe["efficient_episodes"] + pe["churn_episodes"] + \
            pe["net_worse_episodes"] <= \
            pe["multi_row_episodes"], reg
        if pe["median_efficiency"] is not None:
            assert -1.0 <= pe["median_efficiency"] <= 1.0, reg
    assert f["BULL_TREND"]["joint_episode_path_efficiency"][
        "median_efficiency"] is None
    assert "joint_episode_path_efficiency {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 119: step asymmetry; fixture multi episode joint
    # 0.5 -> 0.0 -> 1.0 = improvement movement 0.5, worsening
    # movement 1.0, largest single worsening 1.0,
    # worsening-dominant (one reversal erased the gain twice).
    assert fe["BULL_TREND"]["joint_episode_step_asymmetry"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_improvement_movement_atr": 0.5,
        "median_worsening_movement_atr": 1.0,
        "median_largest_single_worsening_atr": 1.0,
        "improvement_dominant_episodes": 0,
        "worsening_dominant_episodes": 1,
        "balanced_episodes": 0}
    for reg, d in list(f.items()) + list(fe.items()):
        sa = d["joint_episode_step_asymmetry"]
        assert sa["multi_row_episodes"] + \
            sa["singleton_episodes"] == sa["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert sa["improvement_dominant_episodes"] + \
            sa["worsening_dominant_episodes"] + \
            sa["balanced_episodes"] == \
            sa["multi_row_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_step_asymmetry"][
        "median_improvement_movement_atr"] is None
    assert "joint_episode_step_asymmetry {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 120: step concentration; same fixture episode:
    # improvement 0.5 in one drop (share 1.0), worsening 1.0
    # in one rise (share 1.0), both single-jump.
    assert fe["BULL_TREND"][
        "joint_episode_step_concentration"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "improvement_episodes": 1, "worsening_episodes": 1,
        "median_largest_improvement_share": 1.0,
        "median_largest_worsening_share": 1.0,
        "single_jump_improvement_episodes": 1,
        "single_jump_worsening_episodes": 1}
    for reg, d in list(f.items()) + list(fe.items()):
        sc = d["joint_episode_step_concentration"]
        assert sc["multi_row_episodes"] + \
            sc["singleton_episodes"] == sc["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert sc["single_jump_improvement_episodes"] <= \
            sc["improvement_episodes"] <= \
            sc["multi_row_episodes"], reg
        assert sc["single_jump_worsening_episodes"] <= \
            sc["worsening_episodes"] <= \
            sc["multi_row_episodes"], reg
        for k in ("median_largest_improvement_share",
                  "median_largest_worsening_share"):
            if sc[k] is not None:
                assert 0.0 <= sc[k] <= 1.0, reg
    assert f["BULL_TREND"]["joint_episode_step_concentration"][
        "median_largest_improvement_share"] is None
    assert "joint_episode_step_concentration {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 121: jump timing; fixture episode jd 0.5->0.0->1.0,
    # largest drop step 1/2 (frac 0.5, early), largest rise
    # step 2/2 (frac 1.0, not early).
    assert fe["BULL_TREND"]["joint_episode_jump_timing"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "improvement_episodes": 1, "worsening_episodes": 1,
        "median_largest_drop_position_frac": 0.5,
        "median_largest_rise_position_frac": 1.0,
        "early_largest_drop_episodes": 1,
        "early_largest_rise_episodes": 0}
    for reg, d in list(f.items()) + list(fe.items()):
        jt2 = d["joint_episode_jump_timing"]
        assert jt2["multi_row_episodes"] + \
            jt2["singleton_episodes"] == jt2["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert jt2["early_largest_drop_episodes"] <= \
            jt2["improvement_episodes"] <= \
            jt2["multi_row_episodes"], reg
        assert jt2["early_largest_rise_episodes"] <= \
            jt2["worsening_episodes"] <= \
            jt2["multi_row_episodes"], reg
        for k in ("median_largest_drop_position_frac",
                  "median_largest_rise_position_frac"):
            if jt2[k] is not None:
                assert 0.0 < jt2[k] <= 1.0, reg
    assert f["BULL_TREND"]["joint_episode_jump_timing"][
        "median_largest_drop_position_frac"] is None
    assert "joint_episode_jump_timing {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 122: post-jump; fixture jd 0.5->0.0->1.0, largest
    # drop 0.5 lands jd 0.0 with a row after, end jd 1.0 =>
    # giveback share 2.0, not held; largest rise is last step
    # => no rise-follow episode, recovery median None.
    assert fe["BULL_TREND"]["joint_episode_post_jump"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "improvement_episodes": 1, "worsening_episodes": 1,
        "drop_follow_episodes": 1, "rise_follow_episodes": 0,
        "median_drop_giveback_share": 2.0,
        "median_rise_recovery_share": None,
        "drop_held_episodes": 0, "rise_recovered_episodes": 0}
    for reg, d in list(f.items()) + list(fe.items()):
        pj = d["joint_episode_post_jump"]
        assert pj["multi_row_episodes"] + \
            pj["singleton_episodes"] == pj["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert pj["drop_held_episodes"] <= \
            pj["drop_follow_episodes"] <= \
            pj["improvement_episodes"] <= \
            pj["multi_row_episodes"], reg
        assert pj["rise_recovered_episodes"] <= \
            pj["rise_follow_episodes"] <= \
            pj["worsening_episodes"] <= \
            pj["multi_row_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_post_jump"][
        "median_drop_giveback_share"] is None
    assert "joint_episode_post_jump {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 123: dwell; fixture jd 0.5->0.0->1.0, best 0.0,
    # dwell cap 0.25 => 1 dwell row of 3, longest run 1,
    # single-print best, no dwell>=2 episode.
    assert fe["BULL_TREND"]["joint_episode_dwell"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_dwell_rows": 1, "median_dwell_share": 0.333,
        "median_longest_dwell_run": 1,
        "single_print_best_episodes": 1,
        "dwell_ge2_episodes": 0}
    for reg, d in list(f.items()) + list(fe.items()):
        dw = d["joint_episode_dwell"]
        assert dw["multi_row_episodes"] + \
            dw["singleton_episodes"] == dw["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dw["single_print_best_episodes"] + \
            dw["dwell_ge2_episodes"] == \
            dw["multi_row_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_dwell"][
        "median_dwell_rows"] is None
    assert "joint_episode_dwell {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 124: dwell window; fixture jd 0.5->0.0->1.0, dwell
    # index [1] of 3 rows => first/last frac 0.5, span share
    # 1/3, not at start/end, contiguous (span == dwell rows).
    assert fe["BULL_TREND"]["joint_episode_dwell_window"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_first_dwell_position_frac": 0.5,
        "median_last_dwell_position_frac": 0.5,
        "median_dwell_span_share": 0.333,
        "dwell_at_start_episodes": 0,
        "dwell_at_end_episodes": 0,
        "fragmented_dwell_episodes": 0,
        "contiguous_dwell_episodes": 1}
    for reg, d in list(f.items()) + list(fe.items()):
        dw2 = d["joint_episode_dwell_window"]
        assert dw2["multi_row_episodes"] + \
            dw2["singleton_episodes"] == dw2["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dw2["fragmented_dwell_episodes"] + \
            dw2["contiguous_dwell_episodes"] == \
            dw2["multi_row_episodes"], reg
        assert dw2["dwell_at_start_episodes"] <= \
            dw2["multi_row_episodes"], reg
        assert dw2["dwell_at_end_episodes"] <= \
            dw2["multi_row_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_dwell_window"][
        "median_first_dwell_position_frac"] is None
    assert "joint_episode_dwell_window {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 125: dwell reaction; fixture jd 0.5->0.0->1.0, dwell
    # index [1] of 3 => lead 1, reaction 1, exit decay 1.0-0.0.
    assert fe["BULL_TREND"]["joint_episode_dwell_reaction"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_lead_rows": 1, "median_reaction_rows": 1,
        "reaction_ge1_episodes": 1, "reaction_ge2_episodes": 0,
        "zero_reaction_episodes": 0,
        "median_exit_decay_atr": 1.0}
    for reg, d in list(f.items()) + list(fe.items()):
        dr = d["joint_episode_dwell_reaction"]
        assert dr["multi_row_episodes"] + \
            dr["singleton_episodes"] == dr["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dr["zero_reaction_episodes"] + \
            dr["reaction_ge1_episodes"] == \
            dr["multi_row_episodes"], reg
        assert dr["reaction_ge2_episodes"] <= \
            dr["reaction_ge1_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_dwell_reaction"][
        "median_reaction_rows"] is None
    assert "joint_episode_dwell_reaction {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 126: dwell depth; fixture dwell row is the best
    # itself (excess 0) => deep, near-best share 1.
    assert fe["BULL_TREND"]["joint_episode_dwell_depth"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_dwell_median_excess_atr": 0.0,
        "median_dwell_max_excess_atr": 0.0,
        "deep_episodes": 1, "shallow_episodes": 0,
        "median_near_best_share": 1.0}
    for reg, d in list(f.items()) + list(fe.items()):
        dd = d["joint_episode_dwell_depth"]
        assert dd["multi_row_episodes"] + \
            dd["singleton_episodes"] == dd["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dd["deep_episodes"] + \
            dd["shallow_episodes"] == \
            dd["multi_row_episodes"], reg
        assert dd["median_dwell_max_excess_atr"] is None or \
            dd["median_dwell_max_excess_atr"] <= 0.25, reg
    assert f["BULL_TREND"]["joint_episode_dwell_depth"][
        "median_dwell_median_excess_atr"] is None
    assert "joint_episode_dwell_depth {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 127: dwell trajectory; fixture single dwell row
    # (the best itself) => first=last=delta=0, flat, single.
    assert fe["BULL_TREND"]["joint_episode_dwell_trajectory"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_first_dwell_excess_atr": 0.0,
        "median_last_dwell_excess_atr": 0.0,
        "median_dwell_excess_delta_atr": 0.0,
        "tightening_episodes": 0, "loosening_episodes": 0,
        "flat_episodes": 1, "single_dwell_episodes": 1}
    for reg, d in list(f.items()) + list(fe.items()):
        dt = d["joint_episode_dwell_trajectory"]
        assert dt["multi_row_episodes"] + \
            dt["singleton_episodes"] == dt["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dt["tightening_episodes"] + \
            dt["loosening_episodes"] + dt["flat_episodes"] == \
            dt["multi_row_episodes"], reg
        assert dt["single_dwell_episodes"] <= \
            dt["multi_row_episodes"], reg
    assert f["BULL_TREND"]["joint_episode_dwell_trajectory"][
        "median_dwell_excess_delta_atr"] is None
    assert "joint_episode_dwell_trajectory {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 128: dwell path; fixture single dwell row (the best
    # itself) => TV 0, efficiency 1.0, monotonic, single.
    assert fe["BULL_TREND"]["joint_episode_dwell_path"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4,
        "median_dwell_total_variation_atr": 0.0,
        "median_dwell_path_efficiency": 1.0,
        "monotonic_episodes": 1, "mixed_episodes": 0,
        "choppy_episodes": 0, "single_dwell_episodes": 1}
    for reg, d in list(f.items()) + list(fe.items()):
        dp = d["joint_episode_dwell_path"]
        assert dp["multi_row_episodes"] + \
            dp["singleton_episodes"] == dp["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dp["monotonic_episodes"] + dp["mixed_episodes"] + \
            dp["choppy_episodes"] == \
            dp["multi_row_episodes"], reg
        assert dp["single_dwell_episodes"] <= \
            dp["multi_row_episodes"], reg
        assert dp["median_dwell_path_efficiency"] is None or \
            0.0 <= dp["median_dwell_path_efficiency"] <= 1.0, reg
    assert f["BULL_TREND"]["joint_episode_dwell_path"][
        "median_dwell_path_efficiency"] is None
    assert "joint_episode_dwell_path {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 129: dwell persistence; fixture flags F->T->F =>
    # entry 1, exit 1, persist 0, non-non 0; persistence 0/1,
    # entry rate 1/1.
    assert fe["BULL_TREND"]["joint_episode_dwell_persistence"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "transitions": 2,
        "dwell_to_dwell": 0, "dwell_to_exit": 1,
        "entry_to_dwell": 1, "non_to_non": 0,
        "persistence_rate": 0.0, "entry_rate": 1.0}
    for reg, d in list(f.items()) + list(fe.items()):
        dp2 = d["joint_episode_dwell_persistence"]
        assert dp2["multi_row_episodes"] + \
            dp2["singleton_episodes"] == dp2["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dp2["dwell_to_dwell"] + dp2["dwell_to_exit"] + \
            dp2["entry_to_dwell"] + dp2["non_to_non"] == \
            dp2["transitions"], reg
        assert dp2["persistence_rate"] is None or \
            0.0 <= dp2["persistence_rate"] <= 1.0, reg
        assert dp2["entry_rate"] is None or \
            0.0 <= dp2["entry_rate"] <= 1.0, reg
    assert f["BULL_TREND"]["joint_episode_dwell_persistence"][
        "persistence_rate"] is None
    assert "joint_episode_dwell_persistence {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 130: dwell runs; fixture flags F->T->F = one run of 1.
    assert fe["BULL_TREND"]["joint_episode_dwell_runs"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "dwell_runs": 1,
        "total_dwell_rows": 1, "median_run_length": 1,
        "max_run_length": 1, "runs_ge2": 0,
        "single_run_episodes": 1, "multi_run_episodes": 0}
    for reg, d in list(f.items()) + list(fe.items()):
        dr = d["joint_episode_dwell_runs"]
        assert dr["multi_row_episodes"] + \
            dr["singleton_episodes"] == dr["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dr["single_run_episodes"] + \
            dr["multi_run_episodes"] <= \
            dr["multi_row_episodes"], reg
        assert dr["runs_ge2"] <= dr["dwell_runs"] <= \
            dr["total_dwell_rows"], reg
    assert f["BULL_TREND"]["joint_episode_dwell_runs"][
        "median_run_length"] is None
    assert "joint_episode_dwell_runs {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 131: dwell hazard; fixture run len 1, exit observed
    # (F->T->F) => age 1 at_risk 1, exits 1, hazard 1.0.
    assert fe["BULL_TREND"]["joint_episode_dwell_hazard"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "dwell_runs": 1,
        "censored_runs": 0, "uncensored_runs": 1,
        "hazard_by_age": {"1": {"at_risk": 1, "exits": 1,
                                "censored": 0,
                                "hazard_rate": 1.0}}}
    for reg, d in list(f.items()) + list(fe.items()):
        dh = d["joint_episode_dwell_hazard"]
        assert dh["multi_row_episodes"] + \
            dh["singleton_episodes"] == dh["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert dh["censored_runs"] + dh["uncensored_runs"] == \
            dh["dwell_runs"] == \
            d["joint_episode_dwell_runs"]["dwell_runs"], reg
        assert sum(v["exits"] for v in
                   dh["hazard_by_age"].values()) == \
            dh["uncensored_runs"], reg
        assert all(0.0 <= v["hazard_rate"] <= 1.0 and
                   v["exits"] + v["censored"] <= v["at_risk"]
                   for v in dh["hazard_by_age"].values()), reg
    assert f["BULL_TREND"]["joint_episode_dwell_hazard"][
        "hazard_by_age"] == {}
    assert "joint_episode_dwell_hazard {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 132: dwell survival; fixture run len 1 exit observed
    # => S(1)=0, median age 1, restricted mean S(0)=1.0.
    assert fe["BULL_TREND"]["joint_episode_dwell_survival"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "dwell_runs": 1,
        "censored_runs": 0, "uncensored_runs": 1,
        "survival_by_age": {"1": 0.0},
        "median_survival_age": 1, "restricted_mean_rows": 1.0}
    for reg, d in list(f.items()) + list(fe.items()):
        ds = d["joint_episode_dwell_survival"]
        assert ds["multi_row_episodes"] + \
            ds["singleton_episodes"] == ds["episodes"] == \
            d["joint_distance_episode"]["episodes"], reg
        assert ds["censored_runs"] + ds["uncensored_runs"] == \
            ds["dwell_runs"] == \
            d["joint_episode_dwell_hazard"]["dwell_runs"], reg
        vals = [ds["survival_by_age"][k] for k in
                sorted(ds["survival_by_age"], key=int)]
        assert all(0.0 <= v <= 1.0 for v in vals) and \
            vals == sorted(vals, reverse=True), reg
        assert ds["restricted_mean_rows"] is None or \
            ds["restricted_mean_rows"] >= 1.0, reg
    assert f["BULL_TREND"]["joint_episode_dwell_survival"][
        "survival_by_age"] == {}
    assert "joint_episode_dwell_survival {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 133: survival CI; fixture S(1)=0 absorbed => SE 0.0
    # degenerate, CI [0,0], width 0.
    assert fe["BULL_TREND"]["joint_episode_dwell_survival_ci"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "dwell_runs": 1,
        "censored_runs": 0, "uncensored_runs": 1,
        "se_by_age": {"1": 0.0}, "ci95_by_age": {"1": [0.0, 0.0]},
        "max_ci95_width": 0.0}
    for reg, d in list(f.items()) + list(fe.items()):
        dc = d["joint_episode_dwell_survival_ci"]
        ds = d["joint_episode_dwell_survival"]
        assert dc["dwell_runs"] == ds["dwell_runs"] and \
            dc["censored_runs"] == ds["censored_runs"], reg
        assert set(dc["se_by_age"]) == \
            set(ds["survival_by_age"]) == set(dc["ci95_by_age"]), reg
        for a, (lo, hi) in dc["ci95_by_age"].items():
            assert dc["se_by_age"][a] >= 0.0 and \
                lo <= ds["survival_by_age"][a] <= hi and \
                0.0 <= lo <= hi <= 1.0, reg
        assert dc["max_ci95_width"] is None or \
            0.0 <= dc["max_ci95_width"] <= 1.0, reg
    assert f["BULL_TREND"]["joint_episode_dwell_survival_ci"][
        "max_ci95_width"] is None
    assert "joint_episode_dwell_survival_ci {'episodes': 5" in \
        format_regime_line("BULL_TREND", fe["BULL_TREND"])
    # Cycle 134: precision accrual; fixture absorbed width 0 =>
    # degenerate, met/required None, never claimed met.
    assert fe["BULL_TREND"][
        "joint_episode_dwell_survival_precision"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "dwell_runs": 1,
        "censored_runs": 0, "uncensored_runs": 1,
        "target_max_ci95_width": 0.5,
        "current_max_ci95_width": 0.0,
        "current_max_ci95_width_unclamped": 0.0,
        "precision_met": None, "required_dwell_runs_est": None,
        "additional_dwell_runs_needed": None,
        "basis": "se_scales_1_over_sqrt_runs_"
                 "same_hazard_censoring_mix"}
    for reg, d in list(f.items()) + list(fe.items()):
        dp = d["joint_episode_dwell_survival_precision"]
        dc = d["joint_episode_dwell_survival_ci"]
        assert dp["dwell_runs"] == dc["dwell_runs"] and \
            dp["current_max_ci95_width"] == \
            dc["max_ci95_width"], reg
        assert dp["required_dwell_runs_est"] is None or \
            dp["required_dwell_runs_est"] >= dp["dwell_runs"] and \
            dp["additional_dwell_runs_needed"] == \
            dp["required_dwell_runs_est"] - dp["dwell_runs"], reg
        assert dp["precision_met"] is not True or \
            dp["current_max_ci95_width_unclamped"] <= 0.5, reg
    assert f["BULL_TREND"][
        "joint_episode_dwell_survival_precision"][
        "precision_met"] is None
    assert "joint_episode_dwell_survival_precision " \
        "{'episodes': 5" in format_regime_line(
            "BULL_TREND", fe["BULL_TREND"])
    # Cycle 135: precision ETA; fixture additional None
    # (degenerate) => verdicts/ETA None, rates still measured:
    # 1 run / 8 verdicts = 125.0 per 1000; span anchor 06:00
    # minus multi start 00:00 = 0.25d => 4.0 runs/day.
    assert fe["BULL_TREND"][
        "joint_episode_dwell_precision_eta"] == {
        "episodes": 5, "multi_row_episodes": 1,
        "singleton_episodes": 4, "dwell_runs": 1,
        "additional_dwell_runs_needed": None,
        "regime_verdicts": 8,
        "runs_per_1000_regime_verdicts": 125.0,
        "additional_regime_verdicts_est": None,
        "observation_span_days": 0.25, "runs_per_day": 4.0,
        "eta_days_est": None,
        "basis": "observed_accrual_rate_"
                 "same_regime_mix_not_a_forecast"}
    for reg, d in list(f.items()) + list(fe.items()):
        de = d["joint_episode_dwell_precision_eta"]
        dp = d["joint_episode_dwell_survival_precision"]
        assert de["dwell_runs"] == dp["dwell_runs"] and \
            de["additional_dwell_runs_needed"] == \
            dp["additional_dwell_runs_needed"], reg
        assert de["eta_days_est"] is None or \
            de["eta_days_est"] >= 0.0, reg
        assert de["additional_dwell_runs_needed"] is not None or \
            de["eta_days_est"] is None and \
            de["additional_regime_verdicts_est"] is None, reg
    assert f["BULL_TREND"][
        "joint_episode_dwell_precision_eta"][
        "eta_days_est"] is None
    assert "joint_episode_dwell_precision_eta " \
        "{'episodes': 5" in format_regime_line(
            "BULL_TREND", fe["BULL_TREND"])
    # Cycle 136: Garwood ETA CI; chi2 quantile vs known values
    # (df6 2.5% = 1.237, df8 97.5% = 17.535), fixture 1 run /
    # 0.25d additional None => rate CI [0.101, 22.286]/day,
    # ETA CI None.
    assert abs(_chi2_quantile(0.025, 6) - 1.237) < 0.01 and \
        abs(_chi2_quantile(0.975, 8) - 17.535) < 0.01
    assert fe["BULL_TREND"][
        "joint_episode_dwell_precision_eta_ci"] == {
        "dwell_runs": 1,
        "additional_dwell_runs_needed": None,
        "observation_span_days": 0.25, "runs_per_day": 4.0,
        "rate_ci95_per_day": [0.101, 22.287],
        "eta_days_est": None, "eta_ci95_days": None,
        "basis": "garwood_poisson_rate_ci95_"
                 "same_regime_mix_not_a_forecast"}
    for reg, d in list(f.items()) + list(fe.items()):
        dc = d["joint_episode_dwell_precision_eta_ci"]
        de = d["joint_episode_dwell_precision_eta"]
        assert dc["dwell_runs"] == de["dwell_runs"] and \
            dc["additional_dwell_runs_needed"] == \
            de["additional_dwell_runs_needed"] and \
            dc["eta_days_est"] == de["eta_days_est"], reg
        ci = dc["eta_ci95_days"]
        assert ci is None or ci[0] <= (dc["eta_days_est"]
            if dc["eta_days_est"] is not None else ci[0]) and \
            (ci[1] is None or dc["eta_days_est"] is None or
             dc["eta_days_est"] <= ci[1]), reg
    assert "joint_episode_dwell_precision_eta_ci " \
        "{'dwell_runs': 1" in format_regime_line(
            "BULL_TREND", fe["BULL_TREND"])
    # Cycle 165: extracted-fields disk cache.
    import tempfile
    _sig = {"consensus": {"gemini_mode": "TREND", "jayce_bias": "bearish",
            "gemini_ker": 0.5, "optimizer_telemetry": {
                "candidates_evaluated": 2, "vetoes": ["CRITIC_VETO(x)"],
                "binding_constraints": ["BELOW_MIN_NET_LCB"],
                "candidate_audit": [{"source": "trend_pullback",
                                     "side": "LONG", "junk": 1}]},
            "unused_big_field": "x" * 1000}, "watch": None}
    _ext = _extract_signal(_sig)
    assert _ext == {"consensus": {"gemini_mode": "TREND",
                    "jayce_bias": "bearish", "gemini_ker": 0.5,
                    "optimizer_telemetry": {
                        "candidates_evaluated": 2,
                        "vetoes": ["CRITIC_VETO(x)"],
                        "binding_constraints": ["BELOW_MIN_NET_LCB"],
                        "candidate_audit": [{"source": "trend_pullback",
                                             "side": "LONG"}]}}}
    with tempfile.TemporaryDirectory() as _td:
        _p = Path(_td) / "signal_X.json"
        _p.write_text(json.dumps(_sig))
        _c1 = _ExtractCache(Path(_td) / "cache.json")
        assert _c1.signal(_p) == _ext
        _c1.save()
        _p.write_text("NOT JSON")  # same size class, mtime changes
        _c2 = _ExtractCache(Path(_td) / "cache.json")
        try:
            _c2.signal(_p)
            raise AssertionError("changed file must re-read")
        except ValueError:
            pass
        _p.write_text(json.dumps(_sig))
        _c3 = _ExtractCache(Path(_td) / "cache.json")
        _c3.signal(_p); _c3.save()
        _st = _p.stat()
        _p.write_text("Z" * _st.st_size)  # same size, restore mtime
        os.utime(_p, ns=(_st.st_atime_ns, _st.st_mtime_ns))
        assert _ExtractCache(Path(_td) / "cache.json").signal(_p) == _ext
        _p.write_text(json.dumps(_sig))
        (Path(_td) / "cache.json").write_text("{corrupt")
        assert _ExtractCache(Path(_td) / "cache.json").signal(_p) == _ext
    _r, _bad = parse_signals('{"a": 1}\nNOT JSON\n{"b": 2}\n{"trunc')
    assert _r == [{"a": 1}, {"b": 2}] and _bad == 2, (_r, _bad)
    assert parse_signals("") == ([], 0)
    print("SELFTEST 284/284 PASS")

# Cycle 165: extracted-fields disk cache. Signal/jayce files are immutable
# once written; funnel uses only consensus subset below, bias_audit only
# biases. Re-reading+parsing ~4769 full files every cycle cost ~39s.
# Keyed by filename, validated by (mtime_ns, size); corrupt cache falls
# back to plain reads; opt-out PDCA_NO_FUNNEL_CACHE=1.
def _extract_signal(d):
    cons = (d or {}).get("consensus") or {}
    tel = cons.get("optimizer_telemetry") or {}
    return {"consensus": {
        "gemini_mode": cons.get("gemini_mode"),
        "jayce_bias": cons.get("jayce_bias"),
        "gemini_ker": cons.get("gemini_ker"),
        "optimizer_telemetry": {
            "candidates_evaluated": tel.get("candidates_evaluated"),
            "vetoes": tel.get("vetoes"),
            "binding_constraints": tel.get("binding_constraints"),
            "candidate_audit": [
                {"source": a.get("source"), "side": a.get("side")}
                for a in tel.get("candidate_audit") or []
                if isinstance(a, dict)]}}}

class _ExtractCache:
    def __init__(self, path):
        self.path, self.dirty = path, False
        self.enabled = not os.environ.get("PDCA_NO_FUNNEL_CACHE")
        try:
            self.data = json.loads(path.read_text()) if self.enabled else {}
            if not isinstance(self.data, dict):
                self.data = {}
        except Exception:
            self.data = {}

    def _get(self, p, extract):
        st = p.stat()
        ent = self.data.get(p.name)
        if (self.enabled and isinstance(ent, dict)
                and ent.get("mtime_ns") == st.st_mtime_ns
                and ent.get("size") == st.st_size and "v" in ent):
            return ent["v"]
        v = extract(json.loads(p.read_text()))
        if self.enabled:
            self.data[p.name] = {"mtime_ns": st.st_mtime_ns,
                                 "size": st.st_size, "v": v}
            self.dirty = True
        return v

    def signal(self, p):
        return self._get(Path(p), _extract_signal)

    def biases(self, p):
        return self._get(Path(p), lambda d: (d or {}).get("biases") or {})

    def gemini_state(self, p):
        # Cycle 166: k48 uses only these four state fields.
        def extract(d):
            st = (d or {}).get("state") or {}
            if not st:
                return {}
            return {k: st.get(k) for k in ("perm", "perm_mode", "ker", "state")}
        return self._get(Path(p), extract)

    def save(self):
        if self.enabled and self.dirty:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data))
            tmp.replace(self.path)

def parse_signals(text):
    # Cycle 172: one truncated tail line (kill mid-append) must degrade
    # to a counted skip, never crash CHECK; count stays visible.
    rows, bad = [], 0
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            # Cycle 177: non-dict JSON counts as bad too
            # (would crash r.get() downstream, cf. equity c175).
            if isinstance(d, dict):
                rows.append(d)
            else:
                bad += 1
        except Exception:
            bad += 1
    return rows, bad

def main():
    if "--selftest" in sys.argv:
        return selftest()
    rows, bad = parse_signals((J / "signals.jsonl").read_text())
    cache = _ExtractCache(J / "funnel_extract_cache.json")
    f = funnel(rows, lambda r: cache.signal(r["signal_file"]))
    audit = bias_audit([cache.biases(p)
                        for p in sorted(J.glob("jayce_*.json"))])
    cache.save()
    payload = {"generated_utc": datetime.now(timezone.utc).isoformat(),
               "paper_unproven": True, "system": "MaFin-original",
               "verdicts_total": len(rows), "unparsable_lines": bad,
               "regimes": f,
               "jayce_bias_audit": audit,
               "verdict": "DIAGNOSTIC_ONLY_EDGE_NOT_PROVEN"}
    (J / "CANDIDATE_FUNNEL.json").write_text(json.dumps(payload, indent=1))
    lines = ["# Candidate funnel — MaFin-original (diagnostic, paper, edge NOT proven)", ""]
    for reg, d in f.items():
        lines.append(format_regime_line(reg, d))
    lines += format_bias_lines(audit)
    (J / "CANDIDATE_FUNNEL_AR.md").write_text("\n".join(lines) + "\n")
    bull = f.get("BULL_TREND", {})
    if bad:
        print(f"ALERT candidate_funnel: {bad} unparsable signals.jsonl line(s) skipped")
    print(f"CANDIDATE_FUNNEL bull_cand_pos={bull.get('cand_pos')}/{bull.get('verdicts')} "
          f"unparsable_lines={bad} verdict=DIAGNOSTIC_ONLY_EDGE_NOT_PROVEN")

if __name__ == "__main__":
    main()
