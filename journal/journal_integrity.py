#!/usr/bin/env python3
"""Journal integrity audit (PDCA cycle 31, non-K). Read-only vs signals.jsonl.

Frozen metrics/alerts: plan/PDCA_CYCLE31_PREFLIGHT.md; last-24h window
split + current_alerts: plan/PDCA_CYCLE34_PREFLIGHT.md (historical
alerts kept, current health separated so a fixed runner stops
permanently firing red).
Outputs JOURNAL_INTEGRITY.json + JOURNAL_INTEGRITY_AR.md beside this file.
"""
import json, math, os, re, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNALS = os.path.join(HERE, "signals.jsonl")
KNOWN_VERDICTS = {"STAND ASIDE", "WAIT", "TACTICAL GO", "GO", "FAILURE"}
KNOWN_DIRS = {"LONG", "SHORT", "NEUTRAL"}
# Cycle 41: boundary-alignment fix live-verified 2026-12-19 ~13:00Z
# (cycle 34). Rows closing at/before this are pre-fix legacy; the
# post_fix block separates them inside the rolling 24h window so a
# legacy-polluted LAG_P95_24H alert is interpretable. Display only.
FIX_TS = "2026-12-19T13:00:00Z"


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def audit(rows, fix_ts=FIX_TS, now=None):
    alerts, per_symbol = [], {}
    lags, neg_lag, off_boundary, out_of_order = [], 0, 0, 0
    violations = []
    degraded_rows = 0
    prev_ts = None
    seen = Counter()
    timing_schema = 0
    slots = defaultdict(set)
    bounds = {}
    for i, r in enumerate(rows):
        sym, verdict = r.get("symbol"), r.get("verdict")
        if not r.get("candle_close_utc"):
            # Cycle 130: FAILURE rows may lack candle_close_utc
            # (2026-12-27 403/disconnect); count degraded, skip
            # close-based metrics instead of crashing the suite.
            if verdict == "FAILURE":
                degraded_rows += 1
            else:
                violations.append(f"row{i} missing candle_close_utc")
            ts0 = parse_ts(r["ts_utc"])
            if prev_ts is not None and ts0 < prev_ts:
                out_of_order += 1
            prev_ts = ts0
            continue
        close = parse_ts(r["candle_close_utc"])
        ts = parse_ts(r["ts_utc"])
        seen[(sym, r["candle_close_utc"])] += 1
        slots[sym].add(close)
        lo, hi = bounds.get(sym, (close, close))
        bounds[sym] = (min(lo, close), max(hi, close))
        lag = (ts - close).total_seconds() / 60.0
        lags.append(lag)
        if lag < 0:
            neg_lag += 1
        if close.minute % 15 or close.second:
            off_boundary += 1
        if prev_ts is not None and ts < prev_ts:
            out_of_order += 1
        prev_ts = ts
        if "pivot_clearance_atr" in r:
            timing_schema += 1
        # Cycle 63: FAILURE rows and DEGRADED_* WAIT rows are intentional
        # runner schemas (null direction/price/levels = abstain, no signal
        # fabricated). Counting them as consistency violations fired a
        # permanent current alert masking real corruption. They are
        # counted visibly as degraded_rows; unexpected nulls (WAIT missing
        # levels without the DEGRADED marker) stay violations, as does a
        # degraded row carrying an entry.
        degraded = verdict == "FAILURE" or (
            verdict == "WAIT"
            and str(r.get("key_reason") or "").startswith("DEGRADED_"))
        if degraded:
            degraded_rows += 1
            if r.get("entry") is not None:
                violations.append(f"row{i} degraded {verdict} with entry {r['entry']}")
        if verdict not in KNOWN_VERDICTS:
            violations.append(f"row{i} unknown verdict {verdict!r}")
        if not degraded and r.get("direction") not in KNOWN_DIRS:
            violations.append(f"row{i} unknown direction {r.get('direction')!r}")
        if not degraded and (not r.get("price") or r["price"] <= 0):
            violations.append(f"row{i} bad price {r.get('price')!r}")
        if not degraded and verdict in ("WAIT", "TACTICAL GO", "GO"):
            for f in ("entry", "stop", "target_tp1", "target_tp2"):
                if r.get(f) is None:
                    violations.append(f"row{i} {verdict} missing {f}")
        if verdict == "STAND ASIDE" and r.get("entry") is not None:
            violations.append(f"row{i} STAND ASIDE with entry {r['entry']}")
    duplicates = {f"{s} {c}": n for (s, c), n in seen.items() if n > 1}
    # Cycle 61: a duplicate slot is actionable only with >=2 non-FAILURE
    # verdict rows (real double verdict, double-counts stats). FAILURE +
    # backfilled verdict is a benign repair pair (2026-12-21T15:15Z both
    # symbols) and must not fire a permanent current alert.
    nonfail = Counter((r.get("symbol"), r["candle_close_utc"]) for r in rows
                      if r.get("verdict") != "FAILURE"
                      and r.get("candle_close_utc"))
    duplicates_actionable = {f"{s} {c}": n for (s, c), n in nonfail.items()
                             if n > 1}
    duplicates_repair_pairs = {k: n for k, n in duplicates.items()
                               if k not in duplicates_actionable}
    for sym, (lo, hi) in sorted(bounds.items()):
        expected = int((hi - lo).total_seconds() // 900) + 1
        missing, t = [], lo
        while t <= hi:
            if t not in slots[sym]:
                missing.append(t.strftime("%Y-%m-%dT%H:%MZ"))
            t += timedelta(minutes=15)
        cov = round(100.0 * len(slots[sym]) / expected, 2) if expected else 0.0
        per_symbol[sym] = {
            "first_close": lo.strftime("%Y-%m-%dT%H:%MZ"),
            "last_close": hi.strftime("%Y-%m-%dT%H:%MZ"),
            "expected_slots": expected, "present_slots": len(slots[sym]),
            "missing_slots": len(missing), "missing_sample": missing[:20],
            "coverage_pct": cov,
        }
        if cov < 95.0:
            alerts.append(f"LOW_COVERAGE {sym} {cov}%")
    lags_sorted = sorted(lags)
    p95 = lags_sorted[min(len(lags_sorted) - 1, math.ceil(0.95 * len(lags_sorted)) - 1)] if lags else None
    lag_stats = {
        "median_min": round(statistics.median(lags), 2) if lags else None,
        "p95_min": round(p95, 2) if p95 is not None else None,
        "max_min": round(max(lags), 2) if lags else None,
        "negative": neg_lag,
    }
    # Last-24h window anchored at max candle_close (cycle 34): current
    # health, separated from all-history coverage/lag above.
    window_24h, current_alerts, post_fix = {}, [], {}
    if bounds:
        hi_all = max(hi for _, hi in bounds.values())
        win_lo = hi_all - timedelta(hours=24)
        win_lags = []
        for r in rows:
            if not r.get("candle_close_utc"):
                continue
            close = parse_ts(r["candle_close_utc"])
            if win_lo < close <= hi_all:
                win_lags.append((parse_ts(r["ts_utc"]) - close).total_seconds() / 60.0)
        per_sym_24h = {}
        for sym in sorted(bounds):
            present = sum(1 for t in slots[sym] if win_lo < t <= hi_all)
            cov24 = round(100.0 * present / 96, 2)
            per_sym_24h[sym] = {"expected_slots": 96, "present_slots": present,
                                "missing_slots": 96 - present, "coverage_pct": cov24}
            if cov24 < 95.0:
                current_alerts.append(f"LOW_COVERAGE_24H {sym} {cov24}%")
        ws = sorted(win_lags)
        wp95 = ws[min(len(ws) - 1, math.ceil(0.95 * len(ws)) - 1)] if ws else None
        window_24h = {
            "anchor_close": hi_all.strftime("%Y-%m-%dT%H:%MZ"),
            "per_symbol": per_sym_24h,
            "lag": {"median_min": round(statistics.median(win_lags), 2) if win_lags else None,
                    "p95_min": round(wp95, 2) if wp95 is not None else None,
                    "max_min": round(max(win_lags), 2) if win_lags else None,
                    "rows": len(win_lags)},
        }
        if wp95 is not None and wp95 > 10:
            current_alerts.append(f"LAG_P95_24H {round(wp95, 2)}m")
        # Cycle 41 post-fix slice: 24h window intersected with
        # close > fix_ts, plus legacy high-lag rows still polluting
        # the window and when the last of them exits it.
        fix = parse_ts(fix_ts)
        pf_lo = max(win_lo, fix)
        expected_pf = int((hi_all - pf_lo).total_seconds() // 900)
        pf_lags, pf_pairs, legacy_closes = [], [], []
        for r in rows:
            if not r.get("candle_close_utc"):
                continue
            close = parse_ts(r["candle_close_utc"])
            if not (win_lo < close <= hi_all):
                continue
            lag = (parse_ts(r["ts_utc"]) - close).total_seconds() / 60.0
            if close > fix:
                pf_lags.append(lag)
                pf_pairs.append((close, lag))
            elif lag > 10:
                legacy_closes.append(close)
        per_sym_pf = {}
        pf_missing_closes = []
        for sym in sorted(bounds):
            present = sum(1 for t in slots[sym] if pf_lo < t <= hi_all)
            # Cycle 66: name the missing closes behind a coverage
            # alert (was count-only; operator guessed the slot).
            missing_pf = []
            t = pf_lo + timedelta(minutes=15)
            while t <= hi_all:
                if t not in slots[sym]:
                    missing_pf.append(t)
                t += timedelta(minutes=15)
            pf_missing_closes += missing_pf
            per_sym_pf[sym] = {
                "expected_slots": expected_pf, "present_slots": present,
                "missing_slots": expected_pf - present,
                "missing_slot_closes": [m.strftime("%Y-%m-%dT%H:%MZ")
                                        for m in missing_pf],
                "coverage_pct": round(100.0 * present / expected_pf, 2)
                if expected_pf else 0.0}
        # Window is win_lo < close <= anchor: a missing close exits
        # at anchor = close + 24h; coverage alert clears then.
        cov_clears = (max(pf_missing_closes) + timedelta(hours=24)
                      ).strftime("%Y-%m-%dT%H:%MZ") \
            if pf_missing_closes else None
        ps = sorted(pf_lags)
        pp95 = ps[min(len(ps) - 1, math.ceil(0.95 * len(ps)) - 1)] if ps else None
        # Cycle 65: clears-after for an ACTIVE post-fix p95 alert.
        # Cycle 41 computed it only from pre-fix legacy rows, so a
        # post-fix incident (2026-12-21) alerted with clears=null.
        # Simulate the window sliding in 15m anchor steps assuming
        # cadence continues (1 row/symbol/15m) and future lags equal
        # the current post-fix median; first anchor with p95 <=10.
        pf_high = sum(1 for lag in pf_lags if lag > 10)
        clears = None
        if pp95 is not None and pp95 > 10:
            med = statistics.median(pf_lags)
            if med <= 10:
                for k in range(1, 97):
                    anchor = hi_all + timedelta(minutes=15 * k)
                    sim = [lag for close, lag in pf_pairs
                           if close > anchor - timedelta(hours=24)]
                    sim += [med] * (k * len(bounds))
                    ss = sorted(sim)
                    if ss[min(len(ss) - 1,
                              math.ceil(0.95 * len(ss)) - 1)] <= 10:
                        clears = anchor.strftime("%Y-%m-%dT%H:%MZ")
                        break
        elif legacy_closes:
            clears = (max(legacy_closes)
                      + timedelta(hours=24)).strftime("%Y-%m-%dT%H:%MZ")
        post_fix = {
            "fix_ts": fix_ts, "per_symbol": per_sym_pf,
            "lag": {"median_min": round(statistics.median(pf_lags), 2) if pf_lags else None,
                    "p95_min": round(pp95, 2) if pp95 is not None else None,
                    "max_min": round(max(pf_lags), 2) if pf_lags else None,
                    "rows": len(pf_lags)},
            "legacy_high_lag_rows_in_24h": len(legacy_closes),
            "post_fix_high_lag_rows_in_24h": pf_high,
            "lag_alert_clears_after_utc": clears,
            "coverage_alert_clears_after_utc": cov_clears,
        }
    # Cycle 59: tail staleness. window_24h anchors at max candle_close
    # present, so a dead runner reads 100% forever. due_close =
    # floor15(now-12m) (grace > lag p95); alert at >=2 missing due
    # slots (1 = catch-up may still be in flight).
    # now=None (fixtures): anchor due at last close, no tail gap.
    # main() passes real utcnow.
    if now is None:
        now = (max(hi for _, hi in bounds.values()) + timedelta(minutes=12)
               if bounds else datetime.now(timezone.utc))
    due = now - timedelta(minutes=12)
    due_close = due.replace(minute=(due.minute // 15) * 15, second=0,
                            microsecond=0)
    tail = {"due_close": due_close.strftime("%Y-%m-%dT%H:%MZ"),
            "grace_min": 12, "per_symbol": {}}
    for sym, (lo, hi) in sorted(bounds.items()):
        missing_tail = max(0, int((due_close - hi).total_seconds() // 900)) \
            if due_close > hi else 0
        tail["per_symbol"][sym] = {
            "last_close": hi.strftime("%Y-%m-%dT%H:%MZ"),
            "missing_tail_slots": missing_tail,
            "tail_lag_min": round((now - hi).total_seconds() / 60.0, 1)}
        if missing_tail >= 2:
            current_alerts.append(
                f"TAIL_GAP {sym} missing_tail={missing_tail}")
    if duplicates:
        alerts.append(f"DUPLICATES {len(duplicates)}")
    if duplicates_actionable:
        current_alerts.append(
            f"DUPLICATES_ACTIONABLE {len(duplicates_actionable)}")
    if lag_stats["p95_min"] is not None and lag_stats["p95_min"] > 10:
        alerts.append(f"LAG_P95 {lag_stats['p95_min']}m")
    if neg_lag:
        alerts.append(f"NEGATIVE_LAG {neg_lag}")
        current_alerts.append(f"NEGATIVE_LAG {neg_lag}")
    if violations:
        alerts.append(f"CONSISTENCY {len(violations)}")
        current_alerts.append(f"CONSISTENCY {len(violations)}")
    alerts += [a for a in current_alerts if a not in alerts]
    # Cycle 141: FAILURE incidents double-log as same-second pairs,
    # so the verdicts/degraded counts read 2x incidents and hide
    # recency + error class while backfill keeps coverage green.
    # Event = FAILURE rows sorted by ts_utc, gap <=120s joins the
    # previous event. Anchor = max ts_utc over all rows
    # (deterministic); 24h window anchor-24h < ts <= anchor, event
    # counted by its first row. Diagnostic only, no new alert.
    fail_ts = sorted(parse_ts(r["ts_utc"]) for r in rows
                     if r.get("verdict") == "FAILURE" and r.get("ts_utc"))
    fail_rows = [r for r in rows if r.get("verdict") == "FAILURE"]
    event_starts = []
    for t in fail_ts:
        if not event_starts or (t - event_starts[-1][1]).total_seconds() > 120:
            event_starts.append([t, t])
        else:
            event_starts[-1][1] = t
    anchor_ts = max((parse_ts(r["ts_utc"]) for r in rows
                     if r.get("ts_utc")), default=None)

    def _err_class(r):
        err = str(r.get("error") or "").strip()
        return err.split(":", 1)[0].strip() or "UNKNOWN_ERROR"

    def _in_24h(t):
        return anchor_ts is not None and \
            anchor_ts - timedelta(hours=24) < t <= anchor_ts

    failure_summary = {
        "rows": len(fail_rows),
        "events": len(event_starts),
        "last_failure_utc": fail_ts[-1].strftime("%Y-%m-%dT%H:%M:%SZ")
        if fail_ts else None,
        "hours_since_last_failure": round(
            (anchor_ts - fail_ts[-1]).total_seconds() / 3600.0, 2)
        if fail_ts and anchor_ts else None,
        "rows_24h": sum(1 for t in fail_ts if _in_24h(t)),
        "events_24h": sum(1 for s, _ in event_starts if _in_24h(s)),
        "error_classes": dict(Counter(_err_class(r) for r in fail_rows)),
        "error_classes_24h": dict(Counter(
            _err_class(r) for r in fail_rows
            if r.get("ts_utc") and _in_24h(parse_ts(r["ts_utc"])))),
        "basis": "event = FAILURE rows <=120s apart (incidents "
                 "double-log as pairs); anchor = max journal ts_utc; "
                 "24h event counted by first row; diagnostic only",
    }
    # Cycle 142: event counts hide their cost. Recovery = minutes
    # from event start until BOTH symbols emit a non-FAILURE row
    # after event end; backfill lag = minutes from the missed slot
    # (floor15 of event start) until both symbols' earliest
    # non-FAILURE rows for that slot land after event end.
    # Pre-existing slot rows never count as backfill. Diagnostic
    # only, no new alert.
    ok_rows = [(parse_ts(r["ts_utc"]), r.get("symbol"),
                r.get("candle_close_utc")) for r in rows
               if r.get("verdict") != "FAILURE" and r.get("ts_utc")
               and r.get("symbol") in ("BTCUSDT", "ETHUSDT")]
    recovery_mins, backfill_lags = [], []
    for ev_start, ev_end in event_starts:
        first_ok = {}
        for t, sym, _close in ok_rows:
            if t > ev_end and (sym not in first_ok or t < first_ok[sym]):
                first_ok[sym] = t
        if len(first_ok) == 2:
            recovery_mins.append(
                (max(first_ok.values()) - ev_start).total_seconds() / 60.0)
        slot = ev_start.replace(
            minute=(ev_start.minute // 15) * 15, second=0, microsecond=0)
        slot_str = slot.strftime("%Y-%m-%dT%H:%M:00Z")
        first_fill = {}
        for t, sym, close in ok_rows:
            if close == slot_str and t > ev_end and \
                    (sym not in first_fill or t < first_fill[sym]):
                first_fill[sym] = t
        if len(first_fill) == 2:
            backfill_lags.append(
                (max(first_fill.values()) - slot).total_seconds() / 60.0)

    def _med_max_last(vals):
        if not vals:
            return None, None, None
        return (round(statistics.median(vals), 2),
                round(max(vals), 2), round(vals[-1], 2))

    rec_med, rec_max, rec_last = _med_max_last(recovery_mins)
    fill_med, fill_max, fill_last = _med_max_last(backfill_lags)
    failure_recovery = {
        "events": len(event_starts),
        "recovered_events": len(recovery_mins),
        "unrecovered_events": len(event_starts) - len(recovery_mins),
        "recovery_min_median": rec_med,
        "recovery_min_max": rec_max,
        "recovery_min_last": rec_last,
        "backfilled_slots": len(backfill_lags),
        "unbackfilled_slots": len(event_starts) - len(backfill_lags),
        "backfill_lag_min_median": fill_med,
        "backfill_lag_min_max": fill_max,
        "backfill_lag_min_last": fill_last,
        "basis": "recovery = event start to later of first "
                 "non-FAILURE BTCUSDT/ETHUSDT rows after event end; "
                 "backfill lag = missed slot floor15(event start) "
                 "to later of earliest post-event non-FAILURE rows "
                 "for that slot, both symbols required; pre-existing "
                 "slot rows excluded; diagnostic only",
    }
    # Cycle 143: data_caveats was journalled on every row but never
    # quantified — the whole forward sample can be judged on degraded
    # derivatives / synthetic basis invisibly. Token flags by
    # substring; actionable subset answers whether WAIT/GO verdicts
    # were decided on degraded inputs. Diagnostic only, no alert.
    _TOKENS = {"funding_present": "funding present",
               "derivatives_empty": "empty (degraded derivatives)",
               "taker_neutral": "taker ratio neutral",
               "basis_synthetic_zero": "basis synthetic zero",
               "binance_geo_blocked": "binance geo-blocked"}
    def _cav(r):
        return str(r.get("data_caveats") or "")
    def _has(r, tok):
        return tok in _cav(r).lower()
    cav_rows = [r for r in rows if _cav(r).strip()]
    strings = Counter(_cav(r) for r in cav_rows)
    def _share(n, d):
        return round(100.0 * n / d, 2) if d else None
    actionable = [r for r in rows
                  if r.get("verdict") in ("WAIT", "GO", "TACTICAL GO")]
    act_deg = sum(1 for r in actionable
                  if _has(r, _TOKENS["derivatives_empty"]))
    rows_24h = [r for r in rows if r.get("ts_utc")
                and _in_24h(parse_ts(r["ts_utc"]))]
    deg_24h = sum(1 for r in rows_24h
                  if _has(r, _TOKENS["derivatives_empty"]))
    deg_ts = sorted(r["ts_utc"] for r in rows
                    if r.get("ts_utc")
                    and _has(r, _TOKENS["derivatives_empty"]))
    caveats_summary = {
        "rows": len(rows),
        "rows_with_caveats": len(cav_rows),
        "distinct_caveat_strings": len(strings),
        "top_string_rows": max(strings.values()) if strings else 0,
        "tokens": {k: {"rows": sum(1 for r in cav_rows if _has(r, v)),
                       "share_pct_of_caveat_rows": _share(
                           sum(1 for r in cav_rows if _has(r, v)),
                           len(cav_rows))}
                   for k, v in _TOKENS.items()},
        "actionable_rows": len(actionable),
        "actionable_derivatives_empty": act_deg,
        "actionable_derivatives_empty_share_pct": _share(
            act_deg, len(actionable)),
        "rows_24h": len(rows_24h),
        "derivatives_empty_24h": deg_24h,
        "derivatives_empty_share_24h_pct": _share(deg_24h, len(rows_24h)),
        "first_derivatives_empty_utc": deg_ts[0] if deg_ts else None,
        "last_derivatives_empty_utc": deg_ts[-1] if deg_ts else None,
        "basis": "token = case-insensitive substring of data_caveats; "
                 "actionable = WAIT/GO/TACTICAL GO; 24h anchor = max "
                 "journal ts_utc; diagnostic only, no alert/gate change",
    }
    # Cycle 144: key_reason blocker tokens journalled per row but
    # never aggregated — why ~97% STAND ASIDE (no eligible
    # candidates vs below-LCB vs veto) was unmeasured, so the
    # supply diagnosis could not name its dominant blocker.
    # Substring counts; a row may carry >1 token. Diagnostic only.
    _BLOCKERS = ["NO_ELIGIBLE_CANDIDATES_OR_BUDGET",
                 "BELOW_MIN_NET_LCB", "CRITIC_VETO",
                 "GEMINI_HAZARD_VETO", "TIMING_PIVOT_FAIL",
                 "DEGRADED_ENGINE_TIMEOUT"]
    def _kr(r):
        return str(r.get("key_reason") or "")
    sa_rows = [r for r in rows if r.get("verdict") == "STAND ASIDE"]
    wait_rows = [r for r in rows if r.get("verdict") == "WAIT"]
    sa_24h = [r for r in rows_24h if r.get("verdict") == "STAND ASIDE"]
    def _tok(rows_, tok):
        return sum(1 for r in rows_ if tok in _kr(r))
    regime_sa = {}
    for reg in sorted({str(r.get("regime")) for r in sa_rows}):
        sub = [r for r in sa_rows if str(r.get("regime")) == reg]
        counts = {t: _tok(sub, t) for t in _BLOCKERS}
        top = max(counts, key=counts.get) if sub else None
        regime_sa[reg] = {"stand_aside": len(sub),
                          "top_blocker": top if counts.get(top) else None,
                          "top_blocker_rows": counts.get(top, 0)}
    reason_summary = {
        "rows": len(rows), "stand_aside_rows": len(sa_rows),
        "stand_aside_share_pct": _share(len(sa_rows), len(rows)),
        "blockers": {t: {
            "stand_aside_rows": _tok(sa_rows, t),
            "share_pct_of_stand_aside": _share(_tok(sa_rows, t),
                                               len(sa_rows)),
            "wait_rows": _tok(wait_rows, t),
            "stand_aside_rows_24h": _tok(sa_24h, t)}
            for t in _BLOCKERS},
        "stand_aside_with_blocker": sum(
            1 for r in sa_rows if any(t in _kr(r) for t in _BLOCKERS)),
        "stand_aside_without_blocker": sum(
            1 for r in sa_rows
            if not any(t in _kr(r) for t in _BLOCKERS)),
        "stand_aside_rows_24h": len(sa_24h),
        "by_regime": regime_sa,
        "basis": "blocker = fixed token substring of key_reason; "
                 "row may carry >1 token so shares need not sum to "
                 "100; 24h anchor = max journal ts_utc; diagnostic "
                 "only, no alert/gate change",
    }
    # Cycle 145: optimizer "N% Agreement" journalled in key_reason
    # but never aggregated; it exists only on STAND ASIDE rows, so
    # engine consensus cannot be compared vs actionable rows, and
    # its regime split (K40 cell is BULL) was unmeasured. Diagnostic.
    _AGREE = re.compile(r"(\d+(?:\.\d+)?)% Agreement")
    def _agree(r):
        m = _AGREE.search(_kr(r))
        return float(m.group(1)) if m else None
    def _stats(vals):
        if not vals:
            return {"n": 0, "median": None, "mean": None,
                    "min": None, "max": None}
        return {"n": len(vals),
                "median": round(statistics.median(vals), 2),
                "mean": round(statistics.mean(vals), 2),
                "min": min(vals), "max": max(vals)}
    agree_by_verdict = {}
    for v in ["STAND ASIDE", "WAIT", "TACTICAL GO", "GO", "FAILURE"]:
        sub = [r for r in rows if r.get("verdict") == v]
        vals = [a for a in (_agree(r) for r in sub) if a is not None]
        agree_by_verdict[v] = {"rows": len(sub),
                               "with_agreement": len(vals),
                               **_stats(vals)}
    all_vals = [a for a in (_agree(r) for r in rows) if a is not None]
    vals_24h = [a for a in (_agree(r) for r in rows_24h)
                if a is not None]
    def _group(key):
        out_g = {}
        for g in sorted({str(r.get(key)) for r in rows}):
            vals = [a for r in rows if str(r.get(key)) == g
                    for a in [_agree(r)] if a is not None]
            if vals:
                out_g[g] = _stats(vals)
        return out_g
    agreement_summary = {
        "rows": len(rows), "rows_with_agreement": len(all_vals),
        "by_verdict": agree_by_verdict, "overall": _stats(all_vals),
        "share_ge70_pct": _share(
            sum(1 for a in all_vals if a >= 70), len(all_vals)),
        "share_lt40_pct": _share(
            sum(1 for a in all_vals if a < 40), len(all_vals)),
        "last_24h": _stats(vals_24h),
        "by_regime": _group("regime"), "by_symbol": _group("symbol"),
        "basis": "agreement = regex 'N% Agreement' in key_reason; "
                 "24h anchor = max journal ts_utc; diagnostic only, "
                 "no alert/gate/threshold change",
    }

    # Cycle 146: actionable recency/drought. Counts + accrual clocks
    # (cycles 137-140) hide current drought vs historical gaps: GO
    # drought 187.75h and BULL actionable 37.25h stale while headline
    # actionable looked 1.75h fresh via a SIDEWAYS WAIT. Diagnostic.
    _ACT = {"WAIT", "TACTICAL GO", "GO"}
    _closes = [parse_ts(r["candle_close_utc"]) for r in rows
               if r.get("candle_close_utc")]
    _anchor = max(_closes) if _closes else None
    _act = sorted([r for r in rows if r.get("verdict") in _ACT
                   and r.get("candle_close_utc")],
                  key=lambda r: r["candle_close_utc"])
    _act_no_close = sum(1 for r in rows if r.get("verdict") in _ACT
                        and not r.get("candle_close_utc"))
    def _rec(sub):
        if not sub or _anchor is None:
            return {"count": len(sub), "last_close_utc": None,
                    "hours_since": None}
        last = max(parse_ts(r["candle_close_utc"]) for r in sub)
        return {"count": len(sub),
                "last_close_utc": last.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "hours_since": round(
                    (_anchor - last).total_seconds() / 3600.0, 2)}
    _gaps = [(parse_ts(b["candle_close_utc"])
              - parse_ts(a["candle_close_utc"])).total_seconds() / 3600.0
             for a, b in zip(_act, _act[1:])]
    _overall = _rec(_act)
    _max_gap = round(max(_gaps), 2) if _gaps else None
    actionable_recency = {
        "anchor_close_utc": (_anchor.strftime("%Y-%m-%dT%H:%M:%SZ")
                             if _anchor else None),
        "actionable_rows": len(_act),
        "actionable_without_close": _act_no_close,
        "overall": _overall,
        "wait": _rec([r for r in _act if r.get("verdict") == "WAIT"]),
        "go": _rec([r for r in _act
                    if r.get("verdict") in ("TACTICAL GO", "GO")]),
        "by_symbol": {g: _rec([r for r in _act
                               if str(r.get("symbol")) == g])
                      for g in sorted({str(r.get("symbol"))
                                       for r in _act})},
        "by_regime": {g: _rec([r for r in _act
                               if str(r.get("regime")) == g])
                      for g in sorted({str(r.get("regime"))
                                       for r in _act})},
        "gap_hours": {"n": len(_gaps),
                      "median": (round(statistics.median(_gaps), 2)
                                 if _gaps else None),
                      "max": _max_gap},
        "drought_share_of_max_gap": (
            round(_overall["hours_since"] / _max_gap, 4)
            if _overall["hours_since"] is not None and _max_gap
            else None),
        "basis": "actionable = WAIT/TACTICAL GO/GO with "
                 "candle_close_utc; anchor = max journal "
                 "candle_close_utc; diagnostic only, no "
                 "alert/gate/threshold change",
    }

    # Cycle 147: actionable direction mix. Short side is the known
    # defect and K40 cell is LONG, yet direction supply was on no
    # surface: actionable 30 SHORT / 18 LONG, direction perfectly
    # regime-locked (BULL=LONG 18/18, else SHORT 30/30), all 3 GO
    # SHORT, BTC never LONG actionable, LONG 39.25h stale. Diagnostic.
    def _dircount(sub):
        c = Counter(str(r.get("direction")) for r in sub)
        n = len(sub)
        return {"rows": n, "LONG": c.get("LONG", 0),
                "SHORT": c.get("SHORT", 0),
                "none": n - c.get("LONG", 0) - c.get("SHORT", 0),
                "long_share_pct": _share(c.get("LONG", 0), n),
                "short_share_pct": _share(c.get("SHORT", 0), n)}
    _act_all = [r for r in rows if r.get("verdict") in _ACT]
    def _dirgroup(key):
        return {g: _dircount([r for r in _act_all
                              if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in _act_all})}
    _act_24h = [r for r in _act if _anchor is not None and
                (_anchor - parse_ts(r["candle_close_utc"])
                 ).total_seconds() <= 86400]
    direction_summary = {
        "actionable_rows": len(_act_all),
        "overall": _dircount(_act_all),
        "by_verdict": _dirgroup("verdict"),
        "by_regime": _dirgroup("regime"),
        "by_symbol": _dirgroup("symbol"),
        "last_24h": _dircount(_act_24h),
        "long_recency": _rec([r for r in _act
                              if r.get("direction") == "LONG"]),
        "short_recency": _rec([r for r in _act
                               if r.get("direction") == "SHORT"]),
        "basis": "actionable = WAIT/TACTICAL GO/GO; direction as "
                 "journalled (None = degraded abstain); 24h/recency "
                 "anchor = max candle_close_utc; diagnostic only, "
                 "no alert/gate/threshold change",
    }
    # Cycle 148: actionable session (UTC hour) mix. Recency (146) +
    # direction (147) shipped, but when in the day supply arrives was
    # on no surface: 10-11 UTC = 16/50 actionable (32%, rate 9.20%)
    # vs 18-23 UTC = 3/50 (6%, rate 0.53%) despite most rows there.
    # MINED on same window (24 bins, n=50): hypothesis only, no
    # session gate without new K + forward test. Diagnostic only.
    def _hour(r):
        return parse_ts(r["candle_close_utc"]).hour
    _closed = [r for r in rows if r.get("candle_close_utc")]
    def _sess(sub_rows, sub_act):
        return {"rows": len(sub_rows), "actionable": len(sub_act),
                "actionable_rate_pct": _share(len(sub_act), len(sub_rows)),
                "share_of_actionable_pct": _share(len(sub_act), len(_act))}
    _by_hour = {f"{h:02d}": _sess(
        [r for r in _closed if _hour(r) == h],
        [r for r in _act if _hour(r) == h]) for h in range(24)}
    _buckets = {}
    for _lo in (0, 6, 12, 18):
        _hs = range(_lo, _lo + 6)
        _b = _sess([r for r in _closed if _hour(r) in _hs],
                   [r for r in _act if _hour(r) in _hs])
        _b["long"] = sum(1 for r in _act if _hour(r) in _hs
                         and r.get("direction") == "LONG")
        _buckets[f"{_lo:02d}-{_lo + 5:02d}"] = _b
    _top = sorted(_by_hour.items(),
                  key=lambda kv: (-kv[1]["actionable"], kv[0]))[:2]
    session_summary = {
        "actionable_rows": len(_act),
        "by_hour_utc": _by_hour, "buckets_6h_utc": _buckets,
        "top2_hours_utc": [{"hour": h, **v} for h, v in _top],
        "top2_share_of_actionable_pct": _share(
            sum(v["actionable"] for _, v in _top), len(_act)),
        "zero_actionable_hours_utc": [h for h, v in _by_hour.items()
                                      if v["actionable"] == 0],
        "go_hours_utc": sorted({f"{_hour(r):02d}" for r in _act
                                if r.get("verdict") in
                                ("TACTICAL GO", "GO")}),
        "basis": "hour = UTC hour of candle_close_utc; actionable = "
                 "WAIT/TACTICAL GO/GO; mined pattern = hypothesis "
                 "only; diagnostic only, no alert/gate/threshold "
                 "change",
    }
    # Cycle 149: WAIT pivot-clearance distribution. WAIT = 47/50 of
    # actionable supply, TIMING_PIVOT_FAIL its blocker (144), but how
    # far each WAIT missed the pivot was on no surface: near-miss
    # share prices the timing gate, far-miss share indicts supply
    # quality. Descriptive only; gate change = new K + forward test.
    def _clr(sub):
        vals = [r["pivot_clearance_atr"] for r in sub
                if isinstance(r.get("pivot_clearance_atr"), (int, float))]
        return vals
    def _clrstats(sub):
        vals = _clr(sub)
        near = sum(1 for v in vals if v > -0.5)
        return {"rows": len(sub), "with_clearance": len(vals),
                "near_miss_gt_minus_0p5": near,
                "near_share_pct": _share(near, len(vals)),
                "median": (round(statistics.median(vals), 4)
                           if vals else None),
                "min": round(min(vals), 4) if vals else None,
                "max": round(max(vals), 4) if vals else None}
    _wait = [r for r in rows if r.get("verdict") == "WAIT"]
    _wvals = _clr(_wait)
    _bands = {"ge_0": sum(1 for v in _wvals if v >= 0),
              "minus_0p5_to_0": sum(1 for v in _wvals if -0.5 < v < 0),
              "minus_1_to_minus_0p5": sum(1 for v in _wvals
                                          if -1 < v <= -0.5),
              "minus_2_to_minus_1": sum(1 for v in _wvals
                                        if -2 < v <= -1),
              "le_minus_2": sum(1 for v in _wvals if v <= -2)}
    def _clrgroup(key):
        return {g: _clrstats([r for r in _wait
                              if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in _wait})}
    _wait24 = [r for r in _wait if r.get("candle_close_utc")
               and _anchor is not None and
               (_anchor - parse_ts(r["candle_close_utc"])
                ).total_seconds() <= 86400]
    clearance_summary = {
        "wait": _clrstats(_wait), "bands_atr": _bands,
        "by_regime": _clrgroup("regime"),
        "by_symbol": _clrgroup("symbol"),
        "go_clearances_atr": sorted(round(v, 4) for v in _clr(
            [r for r in rows
             if r.get("verdict") in ("TACTICAL GO", "GO")])),
        "last_24h_wait": _clrstats(_wait24),
        "basis": "pivot_clearance_atr as journalled (negative = "
                 "pivot not cleared, ATR units); near-miss = >-0.5; "
                 "24h anchor = max candle_close_utc; descriptive "
                 "only, no alert/gate/threshold change",
    }

    # Cycle 150: volatility summary (ATR% of price). atr14_15m is
    # journalled every row but raw ATR is not comparable across
    # symbols/price levels; ATR% is the unit stop distance and
    # sizing pay. Descriptive only; vol gate = new K + forward test.
    def _atrpct(r):
        a, pr = r.get("atr14_15m"), r.get("price")
        if isinstance(a, (int, float)) and isinstance(pr, (int, float)) \
                and a > 0 and pr > 0:
            return a / pr * 100.0
        return None
    def _volstats(sub):
        vals = [v for v in (_atrpct(r) for r in sub) if v is not None]
        return {"rows": len(sub), "with_atr_pct": len(vals),
                "median_pct": (round(statistics.median(vals), 4)
                               if vals else None),
                "min_pct": round(min(vals), 4) if vals else None,
                "max_pct": round(max(vals), 4) if vals else None}
    def _volgroup(key):
        return {g: _volstats([r for r in rows if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in rows
                                 if r.get(key) is not None})}
    _allvals = [v for v in (_atrpct(r) for r in rows) if v is not None]
    _latest = {}
    for sym in sorted({str(r.get("symbol")) for r in rows
                       if r.get("symbol")}):
        cand = [r for r in rows if str(r.get("symbol")) == sym
                and r.get("candle_close_utc") and _atrpct(r) is not None]
        if not cand:
            continue
        last = max(cand, key=lambda r: r["candle_close_utc"])
        med = _volstats([r for r in rows
                         if str(r.get("symbol")) == sym])["median_pct"]
        cur = _atrpct(last)
        _latest[sym] = {"candle_close_utc": last["candle_close_utc"],
                        "atr_pct": round(cur, 4),
                        "symbol_median_pct": med,
                        "ratio_to_median": (round(cur / med, 4)
                                            if med else None)}
    _rows24 = [r for r in rows if r.get("candle_close_utc")
               and _anchor is not None
               and (_anchor - parse_ts(r["candle_close_utc"])
                    ).total_seconds() <= 86400]
    volatility_summary = {
        "overall": _volstats(rows),
        "by_symbol": _volgroup("symbol"),
        "by_regime": _volgroup("regime"),
        "actionable": _volstats([r for r in rows if r.get("verdict")
                                 in ("WAIT", "TACTICAL GO", "GO")]),
        "stand_aside": _volstats([r for r in rows
                                  if r.get("verdict") == "STAND ASIDE"]),
        "bands_pct": {"lt_0p2": sum(1 for v in _allvals if v < 0.2),
                      "0p2_to_0p4": sum(1 for v in _allvals
                                        if 0.2 <= v < 0.4),
                      "0p4_to_0p6": sum(1 for v in _allvals
                                        if 0.4 <= v < 0.6),
                      "ge_0p6": sum(1 for v in _allvals if v >= 0.6)},
        "latest_by_symbol": _latest,
        "last_24h_by_symbol": {
            sym: _volstats([r for r in _rows24
                            if str(r.get("symbol")) == sym])
            for sym in sorted({str(r.get("symbol")) for r in _rows24
                               if r.get("symbol")})},
        "basis": "atr_pct = atr14_15m/price*100 as journalled; "
                 "latest = max candle_close_utc per symbol; 24h "
                 "anchor = max candle_close_utc; descriptive only, "
                 "no alert/gate/threshold change",
    }

    # Cycle 151: planned-risk summary (stop % of entry, implied
    # notional at 1% risk vs 3x cap, cost drag in R). stop_atr and
    # ATR% ship already, but price-% is the unit sizing pays.
    # Descriptive only; sizing/cost change = new K + forward test.
    def _riskrow(r):
        e, s = r.get("entry"), r.get("stop")
        if r.get("verdict") not in ("WAIT", "TACTICAL GO", "GO") \
                or not isinstance(e, (int, float)) \
                or not isinstance(s, (int, float)) or e <= 0 or s == e:
            return None
        sp = abs(e - s) / e * 100.0
        out_r = {"stop_pct": sp, "implied_notional_x": 1.0 / sp,
                 "cap_binds": 1.0 / sp > 3,
                 "cost_drag_r": 0.14 / sp,
                 "cost_drag_r_1p5x": 0.21 / sp}
        for name, key in (("tp1_r", "target_tp1"), ("tp2_r", "target_tp2")):
            t = r.get(key)
            out_r[name] = (abs(t - e) / abs(e - s)
                           if isinstance(t, (int, float)) else None)
        return out_r
    def _riskstats(sub):
        vals = [v for v in (_riskrow(r) for r in sub) if v is not None]
        def _med(key):
            xs = [v[key] for v in vals if v[key] is not None]
            return round(statistics.median(xs), 4) if xs else None
        sps = [v["stop_pct"] for v in vals]
        return {"rows": len(sub), "with_plan": len(vals),
                "stop_pct_median": _med("stop_pct"),
                "stop_pct_min": round(min(sps), 4) if sps else None,
                "stop_pct_max": round(max(sps), 4) if sps else None,
                "tp1_r_median": _med("tp1_r"),
                "tp2_r_median": _med("tp2_r"),
                "implied_notional_x_median": _med("implied_notional_x"),
                "cap_binds_rows": sum(1 for v in vals if v["cap_binds"]),
                "cost_drag_r_median": _med("cost_drag_r"),
                "cost_drag_r_1p5x_median": _med("cost_drag_r_1p5x")}
    def _riskgroup(key):
        act = [r for r in rows if r.get("verdict")
               in ("WAIT", "TACTICAL GO", "GO")]
        return {g: _riskstats([r for r in act if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in act
                                 if r.get(key) is not None})}
    _act = [r for r in rows if r.get("verdict")
            in ("WAIT", "TACTICAL GO", "GO")]
    _sps = [v["stop_pct"] for v in (_riskrow(r) for r in _act)
            if v is not None]
    planned_risk_summary = {
        "overall": _riskstats(_act),
        "by_verdict": _riskgroup("verdict"),
        "by_regime": _riskgroup("regime"),
        "by_symbol": _riskgroup("symbol"),
        "bands_stop_pct": {
            "lt_0p5": sum(1 for v in _sps if v < 0.5),
            "0p5_to_1": sum(1 for v in _sps if 0.5 <= v < 1),
            "1_to_1p5": sum(1 for v in _sps if 1 <= v < 1.5),
            "ge_1p5": sum(1 for v in _sps if v >= 1.5)},
        "basis": "actionable WAIT/GO with numeric entry>0, stop!=entry; "
                 "stop_pct=|entry-stop|/entry*100; implied notional at "
                 "1% risk = 1/stop_pct, cap binds iff >3x; cost drag "
                 "0.14/stop_pct R (2x0.07%/side), 1.5x friction "
                 "0.21/stop_pct, funding/gap excluded; descriptive "
                 "only, no alert/gate/threshold/sizing change",
    }
    # Cycle 152: entry-distance summary (signal price -> planned
    # entry, % and ATR, pullback vs chase). Planned risk (151)
    # prices the stop; fill feasibility prices the entry itself.
    # Descriptive only; entry change = new K + forward test.
    def _distrow(r):
        e, pr, a = r.get("entry"), r.get("price"), r.get("atr14_15m")
        if r.get("verdict") not in ("WAIT", "TACTICAL GO", "GO") \
                or not isinstance(e, (int, float)) \
                or not isinstance(pr, (int, float)) \
                or not isinstance(a, (int, float)) \
                or e <= 0 or pr <= 0 or a <= 0:
            return None
        d = r.get("direction")
        if e == pr:
            side = "at_price"
        elif d == "LONG":
            side = "pullback" if e < pr else "chase"
        elif d == "SHORT":
            side = "pullback" if e > pr else "chase"
        else:
            side = "unknown"
        return {"dist_pct_signed": (e - pr) / pr * 100.0,
                "dist_pct_abs": abs(e - pr) / pr * 100.0,
                "dist_atr": abs(e - pr) / a, "side": side}
    def _diststats(sub):
        vals = [v for v in (_distrow(r) for r in sub) if v is not None]
        def _med(key):
            xs = [v[key] for v in vals]
            return round(statistics.median(xs), 4) if xs else None
        das = [v["dist_atr"] for v in vals]
        return {"rows": len(sub), "with_entry_distance": len(vals),
                "dist_pct_signed_median": _med("dist_pct_signed"),
                "dist_pct_abs_median": _med("dist_pct_abs"),
                "dist_atr_median": _med("dist_atr"),
                "dist_atr_min": round(min(das), 4) if das else None,
                "dist_atr_max": round(max(das), 4) if das else None,
                "sides": {s: sum(1 for v in vals if v["side"] == s)
                          for s in ("pullback", "chase", "at_price",
                                    "unknown")}}
    def _distgroup(key):
        act = [r for r in rows if r.get("verdict")
               in ("WAIT", "TACTICAL GO", "GO")]
        return {g: _diststats([r for r in act if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in act
                                 if r.get(key) is not None})}
    _das = [v["dist_atr"] for v in (_distrow(r) for r in _act)
            if v is not None]
    entry_distance_summary = {
        "overall": _diststats(_act),
        "by_verdict": _distgroup("verdict"),
        "by_regime": _distgroup("regime"),
        "by_symbol": _distgroup("symbol"),
        "by_direction": _distgroup("direction"),
        "bands_dist_atr": {
            "lt_0p5": sum(1 for v in _das if v < 0.5),
            "0p5_to_1": sum(1 for v in _das if 0.5 <= v < 1),
            "1_to_2": sum(1 for v in _das if 1 <= v < 2),
            "ge_2": sum(1 for v in _das if v >= 2)},
        "basis": "actionable WAIT/GO with numeric entry>0, price>0, "
                 "atr14_15m>0; dist_pct_signed=(entry-price)/price*100; "
                 "dist_atr=|entry-price|/atr14_15m; pullback = entry "
                 "awaiting retrace (LONG below/SHORT above price), "
                 "chase = entry beyond price in trade direction; "
                 "descriptive only, no alert/gate/threshold/entry "
                 "change",
    }
    # Cycle 153: target-distance summary (entry -> TP1/TP2 in ATR
    # and %, signal price -> TP2 total travel). Planned risk (151)
    # shows reward in R only; travel distance is the timing cost.
    # Descriptive only; target change = new K + forward test.
    def _tgtrow(r):
        e, a = r.get("entry"), r.get("atr14_15m")
        t1, t2, pr = (r.get("target_tp1"), r.get("target_tp2"),
                      r.get("price"))
        if r.get("verdict") not in ("WAIT", "TACTICAL GO", "GO") \
                or not isinstance(e, (int, float)) \
                or not isinstance(a, (int, float)) or e <= 0 or a <= 0 \
                or not (isinstance(t1, (int, float))
                        or isinstance(t2, (int, float))):
            return None
        out_t = {}
        for name, t in (("tp1", t1), ("tp2", t2)):
            ok = isinstance(t, (int, float))
            out_t[name + "_dist_atr"] = abs(t - e) / a if ok else None
            out_t[name + "_dist_pct"] = (abs(t - e) / e * 100.0
                                         if ok else None)
        d1, d2 = out_t["tp1_dist_atr"], out_t["tp2_dist_atr"]
        out_t["tp1_share_of_tp2"] = (d1 / d2 if d1 is not None
                                     and d2 else None)
        out_t["travel_to_tp2_atr"] = (
            abs(t2 - pr) / a if isinstance(t2, (int, float))
            and isinstance(pr, (int, float)) and pr > 0 else None)
        return out_t
    def _tgtstats(sub):
        vals = [v for v in (_tgtrow(r) for r in sub) if v is not None]
        def _med(key):
            xs = [v[key] for v in vals if v[key] is not None]
            return round(statistics.median(xs), 4) if xs else None
        d2s = [v["tp2_dist_atr"] for v in vals
               if v["tp2_dist_atr"] is not None]
        return {"rows": len(sub), "with_target_distance": len(vals),
                "tp1_dist_atr_median": _med("tp1_dist_atr"),
                "tp2_dist_atr_median": _med("tp2_dist_atr"),
                "tp2_dist_atr_min": round(min(d2s), 4) if d2s else None,
                "tp2_dist_atr_max": round(max(d2s), 4) if d2s else None,
                "tp1_dist_pct_median": _med("tp1_dist_pct"),
                "tp2_dist_pct_median": _med("tp2_dist_pct"),
                "tp1_share_of_tp2_median": _med("tp1_share_of_tp2"),
                "travel_to_tp2_atr_median": _med("travel_to_tp2_atr")}
    def _tgtgroup(key):
        act = [r for r in rows if r.get("verdict")
               in ("WAIT", "TACTICAL GO", "GO")]
        return {g: _tgtstats([r for r in act if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in act
                                 if r.get(key) is not None})}
    _d2s = [v["tp2_dist_atr"] for v in (_tgtrow(r) for r in _act)
            if v is not None and v["tp2_dist_atr"] is not None]
    target_distance_summary = {
        "overall": _tgtstats(_act),
        "by_verdict": _tgtgroup("verdict"),
        "by_regime": _tgtgroup("regime"),
        "by_symbol": _tgtgroup("symbol"),
        "by_direction": _tgtgroup("direction"),
        "bands_tp2_dist_atr": {
            "lt_1": sum(1 for v in _d2s if v < 1),
            "1_to_2": sum(1 for v in _d2s if 1 <= v < 2),
            "2_to_4": sum(1 for v in _d2s if 2 <= v < 4),
            "ge_4": sum(1 for v in _d2s if v >= 4)},
        "basis": "actionable WAIT/GO with numeric entry>0, "
                 "atr14_15m>0, numeric tp1 or tp2; tp_dist_atr="
                 "|target-entry|/atr14_15m; tp_dist_pct="
                 "|target-entry|/entry*100; tp1_share_of_tp2="
                 "tp1_dist_atr/tp2_dist_atr; travel_to_tp2_atr="
                 "|tp2-price|/atr14_15m; descriptive only, no "
                 "alert/gate/threshold/target change",
    }

    # Cycle 154: entry-zone summary (zone width ATR/%/R, entry
    # position inside zone, midpoint-fill cost vs journalled entry
    # in R). Planned R uses entry; equity_tracker fills at zone
    # midpoint, so fill geometry differs by direction.
    # Descriptive only; fill/zone change = new K + forward test.
    def _zonerow(r):
        e, a = r.get("entry"), r.get("atr14_15m")
        if r.get("verdict") not in ("WAIT", "TACTICAL GO", "GO") \
                or not isinstance(e, (int, float)) \
                or not isinstance(a, (int, float)) or e <= 0 or a <= 0:
            return None
        nums = re.findall(r"[\d,]+\.?\d*", str(r.get("entry_zone") or ""))
        if len(nums) < 2:
            return None
        lo, hi = sorted(float(x.replace(",", "")) for x in nums[:2])
        if hi <= lo:
            return None
        width, mid = hi - lo, (lo + hi) / 2.0
        stop = r.get("stop")
        sd = abs(e - stop) if isinstance(stop, (int, float)) else 0
        sign = {"LONG": 1, "SHORT": -1}.get(r.get("direction"))
        return {"width_atr": width / a,
                "width_pct": width / e * 100.0,
                "entry_pos": (e - lo) / width,
                "mid_offset_atr": (mid - e) / a,
                "width_r": width / sd if sd > 0 else None,
                "fill_cost_r": (sign * (mid - e) / sd
                                if sd > 0 and sign else None)}
    def _zonestats(sub):
        vals = [v for v in (_zonerow(r) for r in sub) if v is not None]
        def _med(key):
            xs = [v[key] for v in vals if v[key] is not None]
            return round(statistics.median(xs), 4) if xs else None
        was = [v["width_atr"] for v in vals]
        return {"rows": len(sub), "with_entry_zone": len(vals),
                "width_atr_median": _med("width_atr"),
                "width_atr_min": round(min(was), 4) if was else None,
                "width_atr_max": round(max(was), 4) if was else None,
                "width_pct_median": _med("width_pct"),
                "entry_pos_median": _med("entry_pos"),
                "mid_offset_atr_median": _med("mid_offset_atr"),
                "width_r_median": _med("width_r"),
                "fill_cost_r_median": _med("fill_cost_r")}
    def _zonegroup(key):
        act = [r for r in rows if r.get("verdict")
               in ("WAIT", "TACTICAL GO", "GO")]
        return {g: _zonestats([r for r in act if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in act
                                 if r.get(key) is not None})}
    _was = [v["width_atr"] for v in (_zonerow(r) for r in _act)
            if v is not None]
    entry_zone_summary = {
        "overall": _zonestats(_act),
        "by_verdict": _zonegroup("verdict"),
        "by_regime": _zonegroup("regime"),
        "by_symbol": _zonegroup("symbol"),
        "by_direction": _zonegroup("direction"),
        "bands_width_atr": {
            "lt_0p1": sum(1 for v in _was if v < 0.1),
            "0p1_to_0p25": sum(1 for v in _was if 0.1 <= v < 0.25),
            "0p25_to_0p5": sum(1 for v in _was if 0.25 <= v < 0.5),
            "ge_0p5": sum(1 for v in _was if v >= 0.5)},
        "basis": "actionable WAIT/GO with numeric entry>0, "
                 "atr14_15m>0, entry_zone parseable lo<hi; "
                 "width_atr=(hi-lo)/atr14_15m; width_pct="
                 "(hi-lo)/entry*100; entry_pos=(entry-lo)/(hi-lo); "
                 "mid_offset_atr=(mid-entry)/atr14_15m; width_r="
                 "(hi-lo)/|entry-stop|; fill_cost_r=sign*(mid-entry)"
                 "/|entry-stop| sign +1 LONG -1 SHORT (positive = "
                 "midpoint fill worse than journalled entry); "
                 "descriptive only, no alert/gate/threshold/entry/"
                 "fill change",
    }
    # Cycle 155: plan-geometry consistency audit (stop/TP sides,
    # TP order, entry inside zone, journalled rr_tp2 vs recomputed).
    # Cycles 151-154 priced the legs; inconsistency here would
    # corrupt every downstream R. Descriptive only; any geometry
    # fix = new K + forward test, owner decision.
    def _georow(r):
        if r.get("verdict") not in ("WAIT", "TACTICAL GO", "GO"):
            return None
        sign = {"LONG": 1, "SHORT": -1}.get(r.get("direction"))
        e, s = r.get("entry"), r.get("stop")
        t1, t2 = r.get("target_tp1"), r.get("target_tp2")
        if not sign or not all(isinstance(x, (int, float)) and x > 0
                               for x in (e, s, t1, t2)):
            return None
        stop_d = sign * (e - s)
        tp1_d = sign * (t1 - e)
        tp2_d = sign * (t2 - e)
        rr_rec = tp2_d / stop_d if stop_d > 0 else None
        rr_j = r.get("rr_tp2")
        rr_diff = (rr_j - rr_rec if rr_rec is not None
                   and isinstance(rr_j, (int, float)) else None)
        nums = re.findall(r"[\d,]+\.?\d*", str(r.get("entry_zone") or ""))
        in_zone = None
        rr_diff_mid = None
        tp1_rr_entry = tp1_d / stop_d if stop_d > 0 else None
        tp1_rr_midpoint = None
        if len(nums) >= 2:
            lo, hi = sorted(float(x.replace(",", "")) for x in nums[:2])
            if hi > lo:
                in_zone = lo <= e <= hi
                # Cycle 156: rr_tp2 basis monitor. Cycle 155 found
                # post-hoc rr_tp2 is zone-midpoint based (48/48)
                # while entry-based rr_match is 0/48; freeze the
                # midpoint recomputation so a silent convention
                # change is measured, not rediscovered.
                mid = (lo + hi) / 2.0
                stop_d_mid = sign * (mid - s)
                if stop_d_mid > 0 and isinstance(rr_j, (int, float)):
                    rr_diff_mid = rr_j - sign * (t2 - mid) / stop_d_mid
                # Cycle 157: TP1 template monitor. TP1 banks 50%
                # and moves stop to breakeven in the paper tracker,
                # but no rr_tp1 is journalled; tp1_rr from zone
                # midpoint clusters by regime (~0.80/0.8467/0.95),
                # a template nothing monitored.
                if stop_d_mid > 0:
                    tp1_rr_midpoint = sign * (t1 - mid) / stop_d_mid
        return {"stop_side_ok": stop_d > 0, "tp1_side_ok": tp1_d > 0,
                "tp2_side_ok": tp2_d > 0,
                "tp_order_ok": 0 < tp1_d < tp2_d,
                "all_ok": stop_d > 0 and 0 < tp1_d < tp2_d,
                "rr_diff": rr_diff,
                "rr_match": (abs(rr_diff) <= 0.01
                             if rr_diff is not None else None),
                "rr_diff_midpoint": rr_diff_mid,
                "rr_match_midpoint": (abs(rr_diff_mid) <= 0.01
                                      if rr_diff_mid is not None
                                      else None),
                "tp1_rr_entry": tp1_rr_entry,
                "tp1_rr_midpoint": tp1_rr_midpoint,
                "entry_in_zone": in_zone}
    def _geostats(sub):
        vals = [v for v in (_georow(r) for r in sub) if v is not None]
        def _cnt(key):
            xs = [v[key] for v in vals if v[key] is not None]
            return {"ok": sum(1 for x in xs if x), "n": len(xs)}
        diffs = [v["rr_diff"] for v in vals if v["rr_diff"] is not None]
        mdiffs = [v["rr_diff_midpoint"] for v in vals
                  if v["rr_diff_midpoint"] is not None]
        tp1e = [v["tp1_rr_entry"] for v in vals
                if v["tp1_rr_entry"] is not None]
        tp1m = [v["tp1_rr_midpoint"] for v in vals
                if v["tp1_rr_midpoint"] is not None]
        def _mmm(xs):
            return (round(statistics.median(xs), 4) if xs else None,
                    round(min(xs), 4) if xs else None,
                    round(max(xs), 4) if xs else None)
        tp1e_med, tp1e_min, tp1e_max = _mmm(tp1e)
        tp1m_med, tp1m_min, tp1m_max = _mmm(tp1m)
        return {"rows": len(sub), "with_geometry": len(vals),
                "stop_side": _cnt("stop_side_ok"),
                "tp1_side": _cnt("tp1_side_ok"),
                "tp2_side": _cnt("tp2_side_ok"),
                "tp_order": _cnt("tp_order_ok"),
                "all_ok": _cnt("all_ok"),
                "rr_match": _cnt("rr_match"),
                "rr_match_midpoint": _cnt("rr_match_midpoint"),
                "entry_in_zone": _cnt("entry_in_zone"),
                "rr_diff_median": (round(statistics.median(diffs), 4)
                                   if diffs else None),
                "rr_diff_min": round(min(diffs), 4) if diffs else None,
                "rr_diff_max": round(max(diffs), 4) if diffs else None,
                "rr_diff_midpoint_median": (
                    round(statistics.median(mdiffs), 4) if mdiffs else None),
                "rr_diff_midpoint_min": (round(min(mdiffs), 4)
                                         if mdiffs else None),
                "rr_diff_midpoint_max": (round(max(mdiffs), 4)
                                         if mdiffs else None),
                "tp1_rr_entry_median": tp1e_med,
                "tp1_rr_entry_min": tp1e_min,
                "tp1_rr_entry_max": tp1e_max,
                "tp1_rr_midpoint_n": len(tp1m),
                "tp1_rr_midpoint_median": tp1m_med,
                "tp1_rr_midpoint_min": tp1m_min,
                "tp1_rr_midpoint_max": tp1m_max}
    def _geogroup(key):
        act = [r for r in rows if r.get("verdict")
               in ("WAIT", "TACTICAL GO", "GO")]
        return {g: _geostats([r for r in act if str(r.get(key)) == g])
                for g in sorted({str(r.get(key)) for r in act
                                 if r.get(key) is not None})}
    _conv = {"midpoint_only": 0, "entry_only": 0, "both": 0,
             "neither": 0, "measurable_rows": 0}
    for _r in _act:
        _v = _georow(_r)
        if (_v is None or _v["rr_match"] is None
                or _v["rr_match_midpoint"] is None):
            continue
        _conv["measurable_rows"] += 1
        if _v["rr_match_midpoint"] and _v["rr_match"]:
            _conv["both"] += 1
        elif _v["rr_match_midpoint"]:
            _conv["midpoint_only"] += 1
        elif _v["rr_match"]:
            _conv["entry_only"] += 1
        else:
            _conv["neither"] += 1
    _tp1_clusters = {}
    for _r in _act:
        _v = _georow(_r)
        if _v is None or _v["tp1_rr_midpoint"] is None:
            continue
        _k = f"{round(_v['tp1_rr_midpoint'], 2):.2f}"
        _tp1_clusters[_k] = _tp1_clusters.get(_k, 0) + 1
    plan_geometry_summary = {
        "overall": _geostats(_act),
        "rr_convention": _conv,
        "tp1_template_clusters": dict(sorted(_tp1_clusters.items())),
        "by_verdict": _geogroup("verdict"),
        "by_regime": _geogroup("regime"),
        "by_symbol": _geogroup("symbol"),
        "by_direction": _geogroup("direction"),
        "basis": "actionable WAIT/GO, direction LONG/SHORT, numeric "
                 "entry/stop/target_tp1/target_tp2>0; sign +1 LONG "
                 "-1 SHORT; stop_d=sign*(entry-stop), tp1_d="
                 "sign*(tp1-entry), tp2_d=sign*(tp2-entry); checks "
                 "stop_d>0, tp1_d>0, tp2_d>0, 0<tp1_d<tp2_d; "
                 "rr_recomputed=tp2_d/stop_d, rr_diff=rr_tp2-"
                 "rr_recomputed, rr_match=|rr_diff|<=0.01; "
                 "rr_midpoint recomputed from zone mid=(lo+hi)/2 "
                 "(stop_d_mid=sign*(mid-stop), tp2_d_mid="
                 "sign*(tp2-mid)), rr_match_midpoint same 0.01 "
                 "tolerance; rr_convention classifies rows where "
                 "both diffs measurable; "
                 "tp1_rr_entry=tp1_d/stop_d, tp1_rr_midpoint="
                 "sign*(tp1-mid)/stop_d_mid (no rr_tp1 journalled; "
                 "TP1 template monitor), tp1_template_clusters="
                 "counts of round(tp1_rr_midpoint,2) overall; "
                 "entry_in_zone lo<=entry<=hi when zone parseable; "
                 "descriptive only, no alert/gate/threshold/plan "
                 "change",
    }
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "paper_unproven": True, "rows": len(rows),
        "verdicts": dict(Counter(r.get("verdict") for r in rows)),
        "per_symbol": per_symbol, "duplicates": duplicates,
        "duplicates_actionable": duplicates_actionable,
        "duplicates_repair_pairs": duplicates_repair_pairs,
        "lag": lag_stats, "off_15m_boundary": off_boundary,
        "out_of_order_rows": out_of_order,
        "timing_schema_rows": timing_schema,
        "pre_timing_schema_rows": len(rows) - timing_schema,
        "degraded_rows": degraded_rows,
        "consistency_violations": violations[:20],
        "consistency_violation_count": len(violations),
        "window_24h": window_24h, "tail": tail,
        "post_fix": post_fix, "failure_summary": failure_summary,
        "failure_recovery": failure_recovery,
        "caveats_summary": caveats_summary,
        "reason_summary": reason_summary,
        "agreement_summary": agreement_summary,
        "actionable_recency": actionable_recency,
        "direction_summary": direction_summary,
        "session_summary": session_summary,
        "clearance_summary": clearance_summary,
        "volatility_summary": volatility_summary,
        "planned_risk_summary": planned_risk_summary,
        "entry_distance_summary": entry_distance_summary,
        "target_distance_summary": target_distance_summary,
        "entry_zone_summary": entry_zone_summary,
        "plan_geometry_summary": plan_geometry_summary,
        "alerts": alerts,
        "current_alerts": current_alerts,
    }


def selftest():
    base = {"symbol": "BTCUSDT", "direction": "NEUTRAL", "price": 100.0,
            "verdict": "STAND ASIDE", "entry": None, "stop": None,
            "target_tp1": None, "target_tp2": None}
    rows = []
    for h, m in [(0, 0), (0, 15), (0, 15), (1, 0)]:  # dup + 2 missing slots
        r = dict(base, candle_close_utc=f"2026-01-01T{h:02d}:{m:02d}:00Z",
                 ts_utc=f"2026-01-01T{h:02d}:{m:02d}:30Z")
        rows.append(r)
    bad = dict(base, verdict="WAIT", direction="LONG", entry=100.0,
               candle_close_utc="2026-01-01T01:15:00Z",
               ts_utc="2026-01-01T01:14:00Z")  # negative lag + missing stop/tps
    rows.append(bad)
    out = audit(rows)
    kinds = {a.split()[0] for a in out["alerts"]}
    assert kinds == {"DUPLICATES", "DUPLICATES_ACTIONABLE", "LOW_COVERAGE",
                     "LOW_COVERAGE_24H", "NEGATIVE_LAG", "CONSISTENCY"}, \
        out["alerts"]
    assert out["per_symbol"]["BTCUSDT"]["missing_slots"] == 2
    assert out["consistency_violation_count"] == 3, out["consistency_violations"]
    # Cycle 34: ancient gaps + clean last 24h -> historical red, current clean.
    rows2 = [dict(base, candle_close_utc="2026-01-01T00:00:00Z",
                  ts_utc="2026-01-01T00:01:00Z")]
    t0 = datetime(2026, 1, 3, 0, 15, tzinfo=timezone.utc)
    for i in range(96):
        c = t0 + timedelta(minutes=15 * i)
        rows2.append(dict(base,
                          candle_close_utc=c.strftime("%Y-%m-%dT%H:%M:%SZ"),
                          ts_utc=(c + timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")))
    out2 = audit(rows2)
    assert any(a.startswith("LOW_COVERAGE ") for a in out2["alerts"]), out2["alerts"]
    assert out2["current_alerts"] == [], out2["current_alerts"]
    assert out2["window_24h"]["per_symbol"]["BTCUSDT"]["coverage_pct"] == 100.0
    assert out2["window_24h"]["lag"]["median_min"] == 1.0
    # Cycle 41: legacy high-lag rows in window + clean post-fix slice.
    fix = datetime(2026, 1, 3, 12, 0, tzinfo=timezone.utc)
    rows3 = []
    for i in range(8):  # pre-fix, lag 16m, closes 10:15..12:00
        c = fix - timedelta(minutes=15 * (7 - i))
        rows3.append(dict(base, candle_close_utc=c.strftime("%Y-%m-%dT%H:%M:%SZ"),
                          ts_utc=(c + timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")))
    for i in range(1, 41):  # post-fix full slots 12:15..22:00, lag 2m
        c = fix + timedelta(minutes=15 * i)
        rows3.append(dict(base, candle_close_utc=c.strftime("%Y-%m-%dT%H:%M:%SZ"),
                          ts_utc=(c + timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ")))
    out3 = audit(rows3, fix_ts="2026-01-03T12:00:00Z")
    pf = out3["post_fix"]
    assert pf["per_symbol"]["BTCUSDT"]["coverage_pct"] == 100.0, pf
    assert pf["lag"]["p95_min"] == 2.0 and pf["lag"]["rows"] == 40, pf
    assert pf["legacy_high_lag_rows_in_24h"] == 8, pf
    assert pf["lag_alert_clears_after_utc"] == "2026-01-04T12:00Z", pf
    assert any(a.startswith("LAG_P95_24H") for a in out3["current_alerts"]), out3["current_alerts"]
    out4 = audit(rows3[8:], fix_ts="2026-01-03T12:00:00Z")
    assert out4["post_fix"]["legacy_high_lag_rows_in_24h"] == 0
    assert out4["post_fix"]["lag_alert_clears_after_utc"] is None
    # Cycle 65: ACTIVE post-fix p95 alert must carry a clear time.
    # 96 slots, oldest 11 lag 20m, rest 2m -> p95 20m; sliding sim
    # (future lag = median 2m) clears when 7 high rows have exited:
    # anchor = last close + 105m.
    rows7 = []
    t7 = datetime(2026, 1, 5, 0, 15, tzinfo=timezone.utc)
    for i in range(96):
        c = t7 + timedelta(minutes=15 * i)
        rows7.append(dict(base, candle_close_utc=c.strftime("%Y-%m-%dT%H:%M:%SZ"),
                          ts_utc=(c + timedelta(minutes=20 if i < 11 else 2)
                                  ).strftime("%Y-%m-%dT%H:%M:%SZ")))
    out7 = audit(rows7, fix_ts="2026-01-03T12:00:00Z")
    pf7 = out7["post_fix"]
    assert pf7["lag"]["p95_min"] == 20.0, pf7
    assert pf7["post_fix_high_lag_rows_in_24h"] == 11, pf7
    assert pf7["legacy_high_lag_rows_in_24h"] == 0, pf7
    last7 = t7 + timedelta(minutes=15 * 95)
    assert pf7["lag_alert_clears_after_utc"] == \
        (last7 + timedelta(minutes=105)).strftime("%Y-%m-%dT%H:%MZ"), pf7
    # Cycle 66: coverage alert names the missing close + clear time.
    assert pf7["coverage_alert_clears_after_utc"] is None, pf7
    assert pf7["per_symbol"]["BTCUSDT"]["missing_slot_closes"] == [], pf7
    gap = t7 + timedelta(minutes=15 * 50)
    rows8 = [r for r in rows7
             if r["candle_close_utc"] != gap.strftime("%Y-%m-%dT%H:%M:%SZ")]
    pf8 = audit(rows8, fix_ts="2026-01-03T12:00:00Z")["post_fix"]
    assert pf8["per_symbol"]["BTCUSDT"]["missing_slot_closes"] == \
        [gap.strftime("%Y-%m-%dT%H:%MZ")], pf8
    assert pf8["coverage_alert_clears_after_utc"] == \
        (gap + timedelta(hours=24)).strftime("%Y-%m-%dT%H:%MZ"), pf8
    # Cycle 59: tail gap, now injected. rows3 last close 22:00.
    last = fix + timedelta(minutes=15 * 40)
    for now_off, exp_missing, exp_alert in [(10, 0, False), (30, 1, False),
                                            (45, 2, True), (90, 5, True)]:
        o = audit(rows3, fix_ts="2026-01-03T12:00:00Z",
                  now=last + timedelta(minutes=now_off))
        mt = o["tail"]["per_symbol"]["BTCUSDT"]["missing_tail_slots"]
        assert mt == exp_missing, (now_off, mt)
        assert any(a.startswith("TAIL_GAP") for a in o["current_alerts"]) \
            == exp_alert, (now_off, o["current_alerts"])
    # Cycle 61: FAILURE + backfilled verdict = repair pair, not actionable;
    # two non-FAILURE verdicts in one slot = actionable double verdict.
    assert len(out["duplicates_actionable"]) == 1, out["duplicates_actionable"]
    assert any(a.startswith("DUPLICATES_ACTIONABLE")
               for a in out["current_alerts"]), out["current_alerts"]
    rows5 = [dict(base, verdict="FAILURE", direction=None, price=None,
                  candle_close_utc="2026-01-01T00:00:00Z",
                  ts_utc="2026-01-01T00:11:00Z"),
             dict(base, candle_close_utc="2026-01-01T00:00:00Z",
                  ts_utc="2026-01-01T00:40:00Z")]
    out5 = audit(rows5)
    assert out5["duplicates_actionable"] == {}, out5["duplicates_actionable"]
    assert len(out5["duplicates_repair_pairs"]) == 1, out5
    assert not any(a.startswith("DUPLICATES")
                   for a in out5["current_alerts"]), out5["current_alerts"]
    # Cycle 63: FAILURE + DEGRADED_ WAIT are known degraded schemas, not
    # consistency violations; unmarked WAIT missing levels still violates;
    # degraded row carrying an entry still violates.
    assert out5["degraded_rows"] == 1, out5
    assert out5["consistency_violation_count"] == 0, out5["consistency_violations"]
    rows6 = [dict(base, verdict="WAIT", direction=None,
                  key_reason="DEGRADED_ENGINE_TIMEOUT abstain",
                  candle_close_utc="2026-01-01T00:00:00Z",
                  ts_utc="2026-01-01T00:11:00Z"),
             dict(base, verdict="WAIT", direction=None,
                  candle_close_utc="2026-01-01T00:15:00Z",
                  ts_utc="2026-01-01T00:16:00Z"),
             dict(base, verdict="FAILURE", direction=None, price=None,
                  entry=100.0,
                  candle_close_utc="2026-01-01T00:30:00Z",
                  ts_utc="2026-01-01T00:31:00Z")]
    out6 = audit(rows6)
    assert out6["degraded_rows"] == 2, out6
    # unmarked WAIT: direction + 4 missing levels = 5; FAILURE w/ entry = 1
    assert out6["consistency_violation_count"] == 6, out6["consistency_violations"]
    # Cycle 141: failure_summary grouping / 24h / error classes / none.
    assert out2["failure_summary"]["rows"] == 0, out2["failure_summary"]
    assert out2["failure_summary"]["events"] == 0
    assert out2["failure_summary"]["last_failure_utc"] is None
    assert out2["failure_summary"]["hours_since_last_failure"] is None
    assert out2["failure_summary"]["error_classes"] == {}
    rows9 = [dict(base, candle_close_utc="2026-01-01T00:00:00Z",
                  ts_utc="2026-01-01T00:01:00Z"),
             {"symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE",
              "ts_utc": "2026-01-02T10:00:00Z",
              "error": "HTTPError: HTTP Error 403: Forbidden "},
             {"symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE",
              "ts_utc": "2026-01-02T10:00:01Z",
              "error": "RemoteDisconnected: closed "},
             {"symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE",
              "ts_utc": "2026-01-03T11:00:00Z"},
             dict(base, candle_close_utc="2026-01-03T12:00:00Z",
                  ts_utc="2026-01-03T12:01:00Z")]
    fs9 = audit(rows9)["failure_summary"]
    assert fs9["rows"] == 3 and fs9["events"] == 2, fs9
    assert fs9["last_failure_utc"] == "2026-01-03T11:00:00Z", fs9
    assert fs9["hours_since_last_failure"] == 1.02, fs9
    # anchor 2026-01-03T12:01Z: only the 01-03 failure inside 24h.
    assert fs9["rows_24h"] == 1 and fs9["events_24h"] == 1, fs9
    assert fs9["error_classes"] == {"HTTPError": 1,
                                    "RemoteDisconnected": 1,
                                    "UNKNOWN_ERROR": 1}, fs9
    assert fs9["error_classes_24h"] == {"UNKNOWN_ERROR": 1}, fs9
    # Cycle 142: failure_recovery recovered+backfilled / unrecovered
    # tail / pre-existing slot row excluded / none.
    assert out2["failure_recovery"]["events"] == 0
    assert out2["failure_recovery"]["recovery_min_median"] is None
    assert out2["failure_recovery"]["backfill_lag_min_max"] is None
    eth = dict(base, symbol="ETHUSDT")
    rows10 = [
        # pre-existing rows for the 10:00 slot, before the failure
        dict(base, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:00:30Z"),
        dict(eth, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:00:31Z"),
        {"symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE",
         "ts_utc": "2026-01-02T10:00:40Z", "error": "HTTPError: 403"},
        {"symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE",
         "ts_utc": "2026-01-02T10:00:41Z", "error": "HTTPError: 403"},
        # backfill for missed 10:00 slot lands 10:17 (lag 17m);
        # recovery completes then too (16.33m from 10:00:40)
        dict(base, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:17:00Z"),
        dict(eth, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:16:00Z"),
        # tail failure, never recovered/backfilled
        {"symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE",
         "ts_utc": "2026-01-02T12:00:10Z", "error": "HTTPError: 403"},
    ]
    fr10 = audit(rows10)["failure_recovery"]
    assert fr10["events"] == 2, fr10
    assert fr10["recovered_events"] == 1, fr10
    assert fr10["unrecovered_events"] == 1, fr10
    assert fr10["recovery_min_median"] == 16.33, fr10
    assert fr10["recovery_min_max"] == 16.33, fr10
    assert fr10["recovery_min_last"] == 16.33, fr10
    assert fr10["backfilled_slots"] == 1, fr10
    assert fr10["unbackfilled_slots"] == 1, fr10
    assert fr10["backfill_lag_min_median"] == 17.0, fr10
    # pre-existing-only slot: failure after both symbols already
    # wrote the slot, no post-event rows => not backfilled.
    rows11 = [
        dict(base, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:01:00Z"),
        dict(eth, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:01:01Z"),
        {"symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE",
         "ts_utc": "2026-01-02T10:05:00Z", "error": "HTTPError: 403"},
        dict(base, candle_close_utc="2026-01-02T10:15:00Z",
             ts_utc="2026-01-02T10:16:00Z"),
        dict(eth, candle_close_utc="2026-01-02T10:15:00Z",
             ts_utc="2026-01-02T10:16:30Z"),
    ]
    fr11 = audit(rows11)["failure_recovery"]
    assert fr11["recovered_events"] == 1, fr11
    assert fr11["recovery_min_last"] == 11.5, fr11
    assert fr11["backfilled_slots"] == 0, fr11
    assert fr11["unbackfilled_slots"] == 1, fr11
    assert fr11["backfill_lag_min_median"] is None, fr11

    # Cycle 143: caveats_summary all-degraded / mixed / none.
    deg_cav = ("OKX public (Binance geo-blocked 451); funding present; "
               "OI/long-short/taker/orderbook/liquidations empty "
               "(degraded derivatives); taker ratio neutral 0.5; "
               "basis synthetic zero")
    rows12 = [
        dict(base, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:01:00Z", data_caveats=deg_cav),
        dict(base, verdict="WAIT", direction="LONG", entry=100.0,
             stop=99.0, target_tp1=101.0, target_tp2=102.0,
             candle_close_utc="2026-01-02T10:15:00Z",
             ts_utc="2026-01-02T10:16:00Z", data_caveats=deg_cav),
        dict(base, candle_close_utc="2026-01-02T10:30:00Z",
             ts_utc="2026-01-02T10:31:00Z",
             data_caveats="funding present; derivatives complete"),
        dict(base, candle_close_utc="2026-01-02T10:45:00Z",
             ts_utc="2026-01-02T10:46:00Z"),
    ]
    cs12 = audit(rows12)["caveats_summary"]
    assert cs12["rows"] == 4 and cs12["rows_with_caveats"] == 3, cs12
    assert cs12["distinct_caveat_strings"] == 2, cs12
    assert cs12["top_string_rows"] == 2, cs12
    assert cs12["tokens"]["derivatives_empty"]["rows"] == 2, cs12
    assert cs12["tokens"]["funding_present"]["rows"] == 3, cs12
    assert cs12["tokens"]["basis_synthetic_zero"]["rows"] == 2, cs12
    assert cs12["actionable_rows"] == 1, cs12
    assert cs12["actionable_derivatives_empty"] == 1, cs12
    assert cs12["actionable_derivatives_empty_share_pct"] == 100.0, cs12
    assert cs12["derivatives_empty_24h"] == 2, cs12
    assert cs12["first_derivatives_empty_utc"] == \
        "2026-01-02T10:01:00Z", cs12
    cs_none = audit([dict(base, candle_close_utc="2026-01-02T10:00:00Z",
                          ts_utc="2026-01-02T10:01:00Z")]
                    )["caveats_summary"]
    assert cs_none["rows_with_caveats"] == 0, cs_none
    assert cs_none["tokens"]["derivatives_empty"][
        "share_pct_of_caveat_rows"] is None, cs_none
    assert cs_none["actionable_derivatives_empty_share_pct"] is None
    assert cs_none["first_derivatives_empty_utc"] is None, cs_none
    # Cycle 144: reason_summary mixed / none.
    rows13 = [
        dict(base, candle_close_utc="2026-01-02T10:00:00Z",
             ts_utc="2026-01-02T10:01:00Z", regime="BULL_TREND",
             key_reason="[X STAND ASIDE] NO_ELIGIBLE_CANDIDATES_OR_BUDGET"),
        dict(base, candle_close_utc="2026-01-02T10:15:00Z",
             ts_utc="2026-01-02T10:16:00Z", regime="BULL_TREND",
             key_reason="[X STAND ASIDE] CRITIC_VETO; BELOW_MIN_NET_LCB"),
        dict(base, candle_close_utc="2026-01-02T10:30:00Z",
             ts_utc="2026-01-02T10:31:00Z", regime="BEAR_TREND",
             key_reason="[X STAND ASIDE] something else"),
        dict(base, verdict="WAIT", direction="LONG", entry=100.0,
             stop=99.0, target_tp1=101.0, target_tp2=102.0,
             candle_close_utc="2026-01-02T10:45:00Z",
             ts_utc="2026-01-02T10:46:00Z", regime="BULL_TREND",
             key_reason="TIMING_PIVOT_FAIL clearance=0.0 ATR"),
    ]
    rs13 = audit(rows13)["reason_summary"]
    assert rs13["stand_aside_rows"] == 3, rs13
    assert rs13["stand_aside_share_pct"] == 75.0, rs13
    assert rs13["blockers"]["NO_ELIGIBLE_CANDIDATES_OR_BUDGET"][
        "stand_aside_rows"] == 1, rs13
    assert rs13["blockers"]["CRITIC_VETO"][
        "share_pct_of_stand_aside"] == 33.33, rs13
    assert rs13["blockers"]["TIMING_PIVOT_FAIL"]["wait_rows"] == 1, rs13
    assert rs13["stand_aside_with_blocker"] == 2, rs13
    assert rs13["stand_aside_without_blocker"] == 1, rs13
    assert rs13["by_regime"]["BULL_TREND"]["stand_aside"] == 2, rs13
    assert rs13["by_regime"]["BEAR_TREND"]["top_blocker"] is None, rs13
    rs_none = audit([dict(base, candle_close_utc="2026-01-02T10:00:00Z",
                          ts_utc="2026-01-02T10:01:00Z")]
                    )["reason_summary"]
    assert rs_none["stand_aside_without_blocker"] == 1, rs_none
    assert rs_none["blockers"]["CRITIC_VETO"][
        "share_pct_of_stand_aside"] == 0.0, rs_none
    # Cycle 145: agreement_summary mixed / none.
    rows14 = [
        dict(base, candle_close_utc="2026-01-02T11:00:00Z",
             ts_utc="2026-01-02T11:01:00Z", regime="BULL_TREND",
             key_reason="[X STAND ASIDE \u00b7 40% Agreement] CRITIC_VETO"),
        dict(base, candle_close_utc="2026-01-02T11:15:00Z",
             ts_utc="2026-01-02T11:16:00Z", regime="BEAR_TREND",
             symbol="ETHUSDT",
             key_reason="[X STAND ASIDE \u00b7 80% Agreement] CRITIC_VETO"),
        dict(base, verdict="WAIT", direction="LONG", entry=100.0,
             stop=99.0, target_tp1=101.0, target_tp2=102.0,
             candle_close_utc="2026-01-02T11:30:00Z",
             ts_utc="2026-01-02T11:31:00Z", regime="BULL_TREND",
             key_reason="TIMING_PIVOT_FAIL"),
    ]
    ag14 = audit(rows14)["agreement_summary"]
    assert ag14["rows_with_agreement"] == 2, ag14
    assert ag14["by_verdict"]["STAND ASIDE"]["median"] == 60.0, ag14
    assert ag14["by_verdict"]["WAIT"]["with_agreement"] == 0, ag14
    assert ag14["share_ge70_pct"] == 50.0, ag14
    assert ag14["share_lt40_pct"] == 0.0, ag14
    assert ag14["by_regime"]["BULL_TREND"]["median"] == 40.0, ag14
    assert ag14["by_symbol"]["ETHUSDT"]["median"] == 80.0, ag14
    ag_none = audit([dict(base, candle_close_utc="2026-01-02T11:00:00Z",
                          ts_utc="2026-01-02T11:01:00Z")]
                    )["agreement_summary"]
    assert ag_none["rows_with_agreement"] == 0, ag_none
    assert ag_none["overall"]["median"] is None, ag_none
    assert ag_none["share_ge70_pct"] is None, ag_none

    # Cycle 146: actionable_recency mixed / none.
    rows15 = [
        dict(base, verdict="TACTICAL GO", direction="SHORT", entry=100.0,
             stop=101.0, target_tp1=99.0, target_tp2=98.0,
             candle_close_utc="2026-01-02T12:00:00Z",
             ts_utc="2026-01-02T12:01:00Z", regime="BEAR_TREND"),
        dict(base, verdict="WAIT", direction="LONG", entry=100.0,
             stop=99.0, target_tp1=101.0, target_tp2=102.0,
             symbol="ETHUSDT",
             candle_close_utc="2026-01-02T14:00:00Z",
             ts_utc="2026-01-02T14:01:00Z", regime="BULL_TREND"),
        dict(base, candle_close_utc="2026-01-02T15:00:00Z",
             ts_utc="2026-01-02T15:01:00Z", regime="SIDEWAYS_RANGE"),
    ]
    ar15 = audit(rows15)["actionable_recency"]
    assert ar15["actionable_rows"] == 2, ar15
    assert ar15["overall"]["hours_since"] == 1.0, ar15
    assert ar15["go"]["hours_since"] == 3.0, ar15
    assert ar15["wait"]["hours_since"] == 1.0, ar15
    assert ar15["by_symbol"]["ETHUSDT"]["count"] == 1, ar15
    assert ar15["by_regime"]["BULL_TREND"]["hours_since"] == 1.0, ar15
    assert ar15["gap_hours"] == {"n": 1, "median": 2.0, "max": 2.0}, ar15
    assert ar15["drought_share_of_max_gap"] == 0.5, ar15
    ar_none = audit([dict(base, candle_close_utc="2026-01-02T15:00:00Z",
                          ts_utc="2026-01-02T15:01:00Z")]
                    )["actionable_recency"]
    assert ar_none["actionable_rows"] == 0, ar_none
    assert ar_none["overall"]["hours_since"] is None, ar_none
    assert ar_none["gap_hours"]["max"] is None, ar_none
    assert ar_none["drought_share_of_max_gap"] is None, ar_none
    # Cycle 147: direction_summary mixed / none.
    ds15 = audit(rows15)["direction_summary"]
    assert ds15["overall"] == {"rows": 2, "LONG": 1, "SHORT": 1,
                               "none": 0, "long_share_pct": 50.0,
                               "short_share_pct": 50.0}, ds15
    assert ds15["by_regime"]["BULL_TREND"]["LONG"] == 1, ds15
    assert ds15["by_verdict"]["TACTICAL GO"]["SHORT"] == 1, ds15
    assert ds15["long_recency"]["hours_since"] == 1.0, ds15
    assert ds15["short_recency"]["hours_since"] == 3.0, ds15
    assert ds15["last_24h"]["rows"] == 2, ds15
    ds_none = audit([dict(base, candle_close_utc="2026-01-02T15:00:00Z",
                          ts_utc="2026-01-02T15:01:00Z")]
                    )["direction_summary"]
    assert ds_none["actionable_rows"] == 0, ds_none
    assert ds_none["long_recency"]["hours_since"] is None, ds_none
    # Cycle 148: session_summary mixed / none (rows15: GO 12Z,
    # WAIT LONG 14Z, STAND ASIDE 15Z).
    ss15 = audit(rows15)["session_summary"]
    assert ss15["buckets_6h_utc"]["12-17"]["actionable"] == 2, ss15
    assert ss15["buckets_6h_utc"]["12-17"]["long"] == 1, ss15
    assert ss15["top2_share_of_actionable_pct"] == 100.0, ss15
    assert ss15["go_hours_utc"] == ["12"], ss15
    assert "00" in ss15["zero_actionable_hours_utc"], ss15
    ss_none = audit([dict(base, candle_close_utc="2026-01-02T15:00:00Z",
                          ts_utc="2026-01-02T15:01:00Z")]
                    )["session_summary"]
    assert ss_none["actionable_rows"] == 0, ss_none
    assert ss_none["top2_share_of_actionable_pct"] is None, ss_none

    # Cycle 149: clearance_summary mixed / none.
    rows16 = [dict(r) for r in rows15]
    rows16[0]["pivot_clearance_atr"] = 0.4
    rows16[1]["pivot_clearance_atr"] = -0.3
    rows16.append(dict(base, verdict="WAIT", direction="SHORT",
                       entry=100.0, stop=101.0, target_tp1=99.0,
                       target_tp2=98.0, regime="BEAR_TREND",
                       pivot_clearance_atr=-2.5,
                       candle_close_utc="2026-01-02T13:00:00Z",
                       ts_utc="2026-01-02T13:01:00Z"))
    cs16 = audit(rows16)["clearance_summary"]
    assert cs16["wait"]["with_clearance"] == 2, cs16
    assert cs16["wait"]["near_miss_gt_minus_0p5"] == 1, cs16
    assert cs16["wait"]["near_share_pct"] == 50.0, cs16
    assert cs16["bands_atr"]["minus_0p5_to_0"] == 1, cs16
    assert cs16["bands_atr"]["le_minus_2"] == 1, cs16
    assert cs16["go_clearances_atr"] == [0.4], cs16
    assert cs16["by_regime"]["BULL_TREND"]["median"] == -0.3, cs16
    cs_none = audit([dict(base, candle_close_utc="2026-01-02T15:00:00Z",
                          ts_utc="2026-01-02T15:01:00Z")]
                    )["clearance_summary"]
    assert cs_none["wait"]["rows"] == 0, cs_none
    assert cs_none["wait"]["median"] is None, cs_none
    assert cs_none["go_clearances_atr"] == [], cs_none

    # Cycle 150: volatility_summary mixed / none.
    rows17 = [dict(base, symbol="BTCUSDT", regime="BULL_TREND",
                   verdict="WAIT", direction="LONG", entry=100.0,
                   stop=99.0, target_tp1=102.0, target_tp2=104.0,
                   price=100.0, atr14_15m=0.5,
                   candle_close_utc="2026-01-02T16:00:00Z",
                   ts_utc="2026-01-02T16:01:00Z"),
              dict(base, symbol="BTCUSDT", regime="BULL_TREND",
                   price=200.0, atr14_15m=0.2,
                   candle_close_utc="2026-01-02T16:15:00Z",
                   ts_utc="2026-01-02T16:16:00Z"),
              dict(base, symbol="ETHUSDT", regime="BEAR_TREND",
                   price=50.0, atr14_15m=None,
                   candle_close_utc="2026-01-02T16:15:00Z",
                   ts_utc="2026-01-02T16:16:00Z")]
    vs17 = audit(rows17)["volatility_summary"]
    assert vs17["overall"]["with_atr_pct"] == 2, vs17
    assert vs17["overall"]["median_pct"] == 0.3, vs17
    assert vs17["bands_pct"]["lt_0p2"] == 1, vs17
    assert vs17["bands_pct"]["0p4_to_0p6"] == 1, vs17
    assert vs17["actionable"]["median_pct"] == 0.5, vs17
    assert vs17["latest_by_symbol"]["BTCUSDT"]["atr_pct"] == 0.1, vs17
    assert vs17["latest_by_symbol"]["BTCUSDT"]["ratio_to_median"] == round(0.1/0.3, 4), vs17
    assert "ETHUSDT" not in vs17["latest_by_symbol"], vs17
    vs_none = audit([dict(base, candle_close_utc="2026-01-02T17:00:00Z",
                          ts_utc="2026-01-02T17:01:00Z")]
                    )["volatility_summary"]
    assert vs_none["overall"]["with_atr_pct"] == 0, vs_none
    assert vs_none["overall"]["median_pct"] is None, vs_none
    assert vs_none["latest_by_symbol"] == {}, vs_none

    # Cycle 151: planned_risk_summary mixed / none.
    rows18 = rows17 + [dict(base, symbol="ETHUSDT", regime="BEAR_TREND",
                            verdict="WAIT", direction="SHORT",
                            entry=100.0, stop=100.2, target_tp1=99.0,
                            target_tp2=None,
                            candle_close_utc="2026-01-02T16:30:00Z",
                            ts_utc="2026-01-02T16:31:00Z")]
    pr18 = audit(rows18)["planned_risk_summary"]
    assert pr18["overall"]["rows"] == 2, pr18
    assert pr18["overall"]["with_plan"] == 2, pr18
    assert pr18["overall"]["stop_pct_median"] == 0.6, pr18
    assert pr18["overall"]["cap_binds_rows"] == 1, pr18
    assert pr18["bands_stop_pct"]["lt_0p5"] == 1, pr18
    assert pr18["bands_stop_pct"]["1_to_1p5"] == 1, pr18
    assert pr18["by_symbol"]["BTCUSDT"]["tp1_r_median"] == 2.0, pr18
    assert pr18["by_symbol"]["BTCUSDT"]["cost_drag_r_1p5x_median"] == 0.21, pr18
    assert pr18["by_symbol"]["ETHUSDT"]["implied_notional_x_median"] == 5.0, pr18
    assert pr18["by_symbol"]["ETHUSDT"]["tp2_r_median"] is None, pr18
    pr_none = audit([dict(base, candle_close_utc="2026-01-02T17:15:00Z",
                          ts_utc="2026-01-02T17:16:00Z")]
                    )["planned_risk_summary"]
    assert pr_none["overall"]["rows"] == 0, pr_none
    assert pr_none["overall"]["stop_pct_median"] is None, pr_none
    assert pr_none["overall"]["cap_binds_rows"] == 0, pr_none

    # Cycle 152: entry_distance_summary mixed / none.
    rows19 = [
        dict(base, symbol="BTCUSDT", regime="BULL_TREND", verdict="WAIT",
             direction="LONG", price=100.0, entry=99.0, atr14_15m=0.5,
             candle_close_utc="2026-01-02T18:00:00Z",
             ts_utc="2026-01-02T18:01:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND", verdict="WAIT",
             direction="SHORT", price=100.0, entry=98.0, atr14_15m=1.0,
             candle_close_utc="2026-01-02T18:15:00Z",
             ts_utc="2026-01-02T18:16:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND",
             verdict="TACTICAL GO", direction="SHORT", price=100.0,
             entry=100.0, atr14_15m=1.0,
             candle_close_utc="2026-01-02T18:30:00Z",
             ts_utc="2026-01-02T18:31:00Z")]
    ed19 = audit(rows19)["entry_distance_summary"]
    assert ed19["overall"]["rows"] == 3, ed19
    assert ed19["overall"]["with_entry_distance"] == 3, ed19
    assert ed19["overall"]["dist_atr_median"] == 2.0, ed19
    assert ed19["overall"]["dist_pct_signed_median"] == -1.0, ed19
    assert ed19["overall"]["sides"] == {"pullback": 1, "chase": 1,
                                        "at_price": 1, "unknown": 0}, ed19
    assert ed19["bands_dist_atr"] == {"lt_0p5": 1, "0p5_to_1": 0,
                                      "1_to_2": 0, "ge_2": 2}, ed19
    assert ed19["by_direction"]["LONG"]["dist_atr_median"] == 2.0, ed19
    ed_none = audit([dict(base, candle_close_utc="2026-01-02T18:45:00Z",
                          ts_utc="2026-01-02T18:46:00Z")]
                    )["entry_distance_summary"]
    assert ed_none["overall"]["rows"] == 0, ed_none
    assert ed_none["overall"]["dist_atr_median"] is None, ed_none
    assert ed_none["overall"]["sides"]["pullback"] == 0, ed_none
    # Cycle 153: target_distance_summary mixed / none.
    rows20 = [
        dict(base, symbol="BTCUSDT", regime="BULL_TREND", verdict="WAIT",
             direction="LONG", price=99.0, entry=100.0, atr14_15m=0.5,
             target_tp1=101.0, target_tp2=103.0,
             candle_close_utc="2026-01-02T19:00:00Z",
             ts_utc="2026-01-02T19:01:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND", verdict="WAIT",
             direction="SHORT", price=100.0, entry=100.0, atr14_15m=1.0,
             target_tp1=99.0, target_tp2=None,
             candle_close_utc="2026-01-02T19:15:00Z",
             ts_utc="2026-01-02T19:16:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND",
             verdict="TACTICAL GO", direction="SHORT", price=100.0,
             entry=100.0, atr14_15m=1.0, target_tp1=None,
             target_tp2=95.0,
             candle_close_utc="2026-01-02T19:30:00Z",
             ts_utc="2026-01-02T19:31:00Z")]
    td20 = audit(rows20)["target_distance_summary"]
    assert td20["overall"]["rows"] == 3, td20
    assert td20["overall"]["with_target_distance"] == 3, td20
    assert td20["overall"]["tp1_dist_atr_median"] == 1.5, td20
    assert td20["overall"]["tp2_dist_atr_median"] == 5.5, td20
    assert td20["overall"]["tp1_share_of_tp2_median"] == round(1/3, 4), td20
    assert td20["overall"]["travel_to_tp2_atr_median"] == 6.5, td20
    assert td20["bands_tp2_dist_atr"] == {"lt_1": 0, "1_to_2": 0,
                                          "2_to_4": 0, "ge_4": 2}, td20
    assert td20["by_direction"]["LONG"]["tp2_dist_pct_median"] == 3.0, td20
    td_none = audit([dict(base, candle_close_utc="2026-01-02T19:45:00Z",
                          ts_utc="2026-01-02T19:46:00Z")]
                    )["target_distance_summary"]
    assert td_none["overall"]["rows"] == 0, td_none
    assert td_none["overall"]["tp2_dist_atr_median"] is None, td_none
    assert td_none["bands_tp2_dist_atr"]["ge_4"] == 0, td_none

    # Cycle 154: entry_zone_summary mixed / none.
    rows21 = [
        dict(base, symbol="BTCUSDT", regime="BULL_TREND", verdict="WAIT",
             direction="LONG", price=99.0, entry=100.0, stop=98.0,
             atr14_15m=0.5, entry_zone="$100.00 - $101.00",
             candle_close_utc="2026-01-02T20:00:00Z",
             ts_utc="2026-01-02T20:01:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND", verdict="WAIT",
             direction="SHORT", price=100.0, entry=100.0, stop=102.0,
             atr14_15m=1.0, entry_zone="$100.00 - $100.50",
             candle_close_utc="2026-01-02T20:15:00Z",
             ts_utc="2026-01-02T20:16:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND",
             verdict="TACTICAL GO", direction="SHORT", price=100.0,
             entry=100.0, stop=101.0, atr14_15m=1.0,
             entry_zone="--",
             candle_close_utc="2026-01-02T20:30:00Z",
             ts_utc="2026-01-02T20:31:00Z")]
    ez21 = audit(rows21)["entry_zone_summary"]
    assert ez21["overall"]["rows"] == 3, ez21
    assert ez21["overall"]["with_entry_zone"] == 2, ez21
    assert ez21["overall"]["width_atr_median"] == 1.25, ez21
    assert ez21["overall"]["entry_pos_median"] == 0.0, ez21
    assert ez21["overall"]["width_r_median"] == 0.375, ez21
    assert ez21["by_direction"]["LONG"]["fill_cost_r_median"] == 0.25, ez21
    assert ez21["by_direction"]["SHORT"]["fill_cost_r_median"] == -0.125, ez21
    assert ez21["bands_width_atr"] == {"lt_0p1": 0, "0p1_to_0p25": 0,
                                       "0p25_to_0p5": 0, "ge_0p5": 2}, ez21
    ez_none = audit([dict(base, candle_close_utc="2026-01-02T20:45:00Z",
                          ts_utc="2026-01-02T20:46:00Z")]
                    )["entry_zone_summary"]
    assert ez_none["overall"]["rows"] == 0, ez_none
    assert ez_none["overall"]["width_atr_median"] is None, ez_none
    assert ez_none["bands_width_atr"]["ge_0p5"] == 0, ez_none
    # Cycle 155: plan_geometry_summary mixed / none.
    rows22 = [
        dict(base, symbol="BTCUSDT", regime="BULL_TREND", verdict="WAIT",
             direction="LONG", price=99.0, entry=100.0, stop=98.0,
             target_tp1=101.0, target_tp2=103.0, rr_tp2=1.5,
             entry_zone="$100.00 - $101.00",
             candle_close_utc="2026-01-02T21:00:00Z",
             ts_utc="2026-01-02T21:01:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND", verdict="WAIT",
             direction="SHORT", price=100.0, entry=100.0, stop=102.0,
             target_tp1=99.0, target_tp2=98.0, rr_tp2=1.2,
             entry_zone="$99.00 - $99.50",
             candle_close_utc="2026-01-02T21:15:00Z",
             ts_utc="2026-01-02T21:16:00Z"),
        dict(base, symbol="ETHUSDT", regime="BEAR_TREND",
             verdict="TACTICAL GO", direction="SHORT", price=100.0,
             entry=100.0, stop=99.0, target_tp1=101.0,
             target_tp2=97.0, rr_tp2=None, entry_zone="--",
             candle_close_utc="2026-01-02T21:30:00Z",
             ts_utc="2026-01-02T21:31:00Z")]
    pg22 = audit(rows22)["plan_geometry_summary"]
    assert pg22["overall"]["rows"] == 3, pg22
    assert pg22["overall"]["with_geometry"] == 3, pg22
    assert pg22["overall"]["all_ok"] == {"ok": 2, "n": 3}, pg22
    assert pg22["overall"]["stop_side"] == {"ok": 2, "n": 3}, pg22
    assert pg22["overall"]["tp_order"] == {"ok": 2, "n": 3}, pg22
    assert pg22["overall"]["rr_match"] == {"ok": 1, "n": 2}, pg22
    assert pg22["overall"]["entry_in_zone"] == {"ok": 1, "n": 2}, pg22
    assert pg22["overall"]["rr_diff_median"] == 0.1, pg22
    assert pg22["by_direction"]["LONG"]["all_ok"]["ok"] == 1, pg22
    # Cycle 156: midpoint rr basis. Row1 entry-based matches only
    # (rr_mid=1.0 vs journalled 1.5), row2 neither, row3 unmeasurable.
    assert pg22["overall"]["rr_match_midpoint"] == {"ok": 0, "n": 2}, pg22
    assert pg22["overall"]["rr_diff_midpoint_median"] == 0.6227, pg22
    assert pg22["rr_convention"] == {"midpoint_only": 0, "entry_only": 1,
                                     "both": 0, "neither": 1,
                                     "measurable_rows": 2}, pg22
    rows23 = [dict(base, symbol="BTCUSDT", regime="BULL_TREND",
                   verdict="WAIT", direction="LONG", price=99.0,
                   entry=100.0, stop=98.0, target_tp1=101.0,
                   target_tp2=103.0, rr_tp2=1.0,
                   entry_zone="$100.00 - $101.00",
                   candle_close_utc="2026-01-02T22:00:00Z",
                   ts_utc="2026-01-02T22:01:00Z")]
    pg23 = audit(rows23)["plan_geometry_summary"]
    assert pg23["overall"]["rr_match_midpoint"] == {"ok": 1, "n": 1}, pg23
    assert pg23["overall"]["rr_diff_midpoint_median"] == 0.0, pg23
    assert pg23["rr_convention"]["midpoint_only"] == 1, pg23
    # Cycle 157: TP1 template monitor. Row1 tp1_rr entry 0.5 /
    # midpoint 0.2, row2 entry 0.5 / midpoint 0.0909, row3 stop
    # wrong side + zone unparseable = both None.
    assert pg22["overall"]["tp1_rr_entry_median"] == 0.5, pg22
    assert pg22["overall"]["tp1_rr_midpoint_n"] == 2, pg22
    assert pg22["overall"]["tp1_rr_midpoint_median"] == 0.1455, pg22
    assert pg22["overall"]["tp1_rr_midpoint_min"] == 0.0909, pg22
    assert pg22["overall"]["tp1_rr_midpoint_max"] == 0.2, pg22
    assert pg22["tp1_template_clusters"] == {"0.09": 1, "0.20": 1}, pg22
    assert sum(pg22["tp1_template_clusters"].values()) == \
        pg22["overall"]["tp1_rr_midpoint_n"], pg22
    pg_none = audit([dict(base, candle_close_utc="2026-01-02T21:45:00Z",
                          ts_utc="2026-01-02T21:46:00Z")]
                    )["plan_geometry_summary"]
    assert pg_none["overall"]["rows"] == 0, pg_none
    assert pg_none["overall"]["rr_diff_median"] is None, pg_none
    assert pg_none["overall"]["all_ok"] == {"ok": 0, "n": 0}, pg_none
    assert pg_none["overall"]["tp1_rr_midpoint_median"] is None, pg_none
    assert pg_none["tp1_template_clusters"] == {}, pg_none
    print("SELFTEST OK", out["alerts"], "| current clean fixture:", out2["current_alerts"],
          "| post_fix legacy:", pf["legacy_high_lag_rows_in_24h"],
          "clears", pf["lag_alert_clears_after_utc"])


def parse_signals(text):
    # Cycle 173: one truncated tail line (kill mid-append) must degrade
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
        selftest(); return
    rows, bad = parse_signals(open(SIGNALS).read())
    out = audit(rows, now=datetime.now(timezone.utc))
    out["unparsable_lines"] = bad
    if bad:
        print(f"ALERT journal_integrity: {bad} unparsable signals.jsonl line(s) skipped")
    with open(os.path.join(HERE, "JOURNAL_INTEGRITY.json"), "w") as f:
        json.dump(out, f, indent=1)
    lines = ["# سلامة الجورنال — Journal Integrity (paper/unproven)", "",
             f"صفوف: {out['rows']} | أحكام: {out['verdicts']}", ""]
    for sym, s in out["per_symbol"].items():
        lines.append(f"- {sym}: تغطية {s['coverage_pct']}% "
                     f"({s['present_slots']}/{s['expected_slots']} خانة 15د، "
                     f"ناقص {s['missing_slots']}) {s['first_close']} → {s['last_close']}")
    w = out.get("window_24h") or {}
    for sym, s in (w.get("per_symbol") or {}).items():
        lines.append(f"- آخر 24 ساعة {sym}: تغطية {s['coverage_pct']}% "
                     f"({s['present_slots']}/{s['expected_slots']}، ناقص {s['missing_slots']})")
    if w:
        lines.append(f"- تأخير آخر 24 ساعة: وسيط {w['lag']['median_min']}د / "
                     f"p95 {w['lag']['p95_min']}د / أقصى {w['lag']['max_min']}د")
    pf = out.get("post_fix") or {}
    if pf:
        cov = "، ".join(f"{s} {v['coverage_pct']}%" for s, v in pf["per_symbol"].items())
        lines.append(f"- بعد إصلاح المحاذاة ({pf['fix_ts']}): تغطية {cov}، "
                     f"تأخير وسيط {pf['lag']['median_min']}د / p95 {pf['lag']['p95_min']}د، "
                     f"صفوف قديمة عالية التأخير داخل 24 ساعة: {pf['legacy_high_lag_rows_in_24h']}"
                     + (f"، تنبيه التأخير يخرج من النافذة بعد {pf['lag_alert_clears_after_utc']}"
                        if pf["lag_alert_clears_after_utc"] else ""))
    tl = out.get("tail") or {}
    for sym, v in (tl.get("per_symbol") or {}).items():
        lines.append(f"- ذيل {sym}: آخر إغلاق {v['last_close']}، مستحق "
                     f"{tl.get('due_close')}، خانات ذيل ناقصة "
                     f"{v['missing_tail_slots']}، عمر الذيل {v['tail_lag_min']}د")
    lines += [f"- تكرارات: {len(out['duplicates'])}",
              f"- تأخير التسجيل (كل التاريخ): وسيط {out['lag']['median_min']}د / p95 {out['lag']['p95_min']}د / أقصى {out['lag']['max_min']}د",
              f"- مخالفات اتساق: {out['consistency_violation_count']}، صفوف متدهورة معروفة (FAILURE/DEGRADED): {out['degraded_rows']}",
              f"- أحداث FAILURE: {out['failure_summary']['events']} حدث ({out['failure_summary']['rows']} صف، الحادثة بتتسجل زوج)، آخرها {out['failure_summary']['last_failure_utc']} (من {out['failure_summary']['hours_since_last_failure']} ساعة)، آخر 24 ساعة: {out['failure_summary']['events_24h']} حدث، أنواع الخطأ: {out['failure_summary']['error_classes']}",
              f"- تعافي FAILURE: رجع {out['failure_recovery']['recovered_events']}/{out['failure_recovery']['events']} حدث (وسيط {out['failure_recovery']['recovery_min_median']}د / أقصى {out['failure_recovery']['recovery_min_max']}د / آخر {out['failure_recovery']['recovery_min_last']}د)، خانات اتعوّضت {out['failure_recovery']['backfilled_slots']}/{out['failure_recovery']['events']} بتأخير وسيط {out['failure_recovery']['backfill_lag_min_median']}د / أقصى {out['failure_recovery']['backfill_lag_min_max']}د",
              f"- تحذيرات البيانات (data_caveats): صفوف بيها تحذير {out['caveats_summary']['rows_with_caveats']}/{out['caveats_summary']['rows']}، "
              f"مشتقات فاضية/متدهورة {out['caveats_summary']['tokens']['derivatives_empty']['rows']} ({out['caveats_summary']['tokens']['derivatives_empty']['share_pct_of_caveat_rows']}%)، "
              f"منها أحكام قابلة للتنفيذ WAIT/GO: {out['caveats_summary']['actionable_derivatives_empty']}/{out['caveats_summary']['actionable_rows']} ({out['caveats_summary']['actionable_derivatives_empty_share_pct']}%)، "
              f"آخر 24 ساعة {out['caveats_summary']['derivatives_empty_24h']}/{out['caveats_summary']['rows_24h']} ({out['caveats_summary']['derivatives_empty_share_24h_pct']}%) — تشخيص بس، توصيل المشتقات الحقيقية قرار المالك (بيصفّر الإيبوك)",
              f"- أسباب STAND ASIDE (reason_summary): {out['reason_summary']['stand_aside_rows']}/{out['reason_summary']['rows']} ({out['reason_summary']['stand_aside_share_pct']}%) — "
              + "، ".join(f"{t} {v['stand_aside_rows']} ({v['share_pct_of_stand_aside']}%)"
                          for t, v in out['reason_summary']['blockers'].items()
                          if v['stand_aside_rows'])
              + f"؛ من غير سبب معروف {out['reason_summary']['stand_aside_without_blocker']} — تشخيص بس، مفيش تغيير بوابة",
              f"- اتفاق المحرك (agreement_summary): صفوف بيها Agreement {out['agreement_summary']['rows_with_agreement']}/{out['agreement_summary']['rows']}، وسيط {out['agreement_summary']['overall']['median']}%، >=70% نسبتها {out['agreement_summary']['share_ge70_pct']}%، <40% نسبتها {out['agreement_summary']['share_lt40_pct']}%؛ قابل للتنفيذ WAIT/GO بيه Agreement: {out['agreement_summary']['by_verdict']['WAIT']['with_agreement'] + out['agreement_summary']['by_verdict']['TACTICAL GO']['with_agreement'] + out['agreement_summary']['by_verdict']['GO']['with_agreement']}/{out['agreement_summary']['by_verdict']['WAIT']['rows'] + out['agreement_summary']['by_verdict']['TACTICAL GO']['rows'] + out['agreement_summary']['by_verdict']['GO']['rows']} — تشخيص بس، مفيش تغيير بوابة",
              f"- حداثة القابل للتنفيذ (actionable_recency): WAIT/GO {out['actionable_recency']['actionable_rows']}، آخره من {out['actionable_recency']['overall']['hours_since']} ساعة، GO آخره من {out['actionable_recency']['go']['hours_since']} ساعة، BULL_TREND آخر قابل للتنفيذ من {(out['actionable_recency']['by_regime'].get('BULL_TREND') or {}).get('hours_since')} ساعة؛ فجوات تاريخية وسيط {out['actionable_recency']['gap_hours']['median']} ساعة / أقصى {out['actionable_recency']['gap_hours']['max']} ساعة — تشخيص بس، مفيش تغيير بوابة",
              f"- اتجاه القابل للتنفيذ (direction_summary): LONG {out['direction_summary']['overall']['LONG']} ({out['direction_summary']['overall']['long_share_pct']}%) / SHORT {out['direction_summary']['overall']['SHORT']} ({out['direction_summary']['overall']['short_share_pct']}%) من {out['direction_summary']['actionable_rows']}؛ آخر LONG من {out['direction_summary']['long_recency']['hours_since']} ساعة، آخر SHORT من {out['direction_summary']['short_recency']['hours_since']} ساعة؛ آخر 24 ساعة LONG {out['direction_summary']['last_24h']['LONG']} / SHORT {out['direction_summary']['last_24h']['SHORT']} — تشخيص بس، مفيش تغيير بوابة",
              f"- جلسة القابل للتنفيذ UTC (session_summary): أعلى ساعتين {[(t['hour'], t['actionable']) for t in out['session_summary']['top2_hours_utc']]} = {out['session_summary']['top2_share_of_actionable_pct']}% من القابل للتنفيذ؛ فترات 6 ساعات " + "، ".join(f"{k}: {v['actionable']} ({v['actionable_rate_pct']}%)" for k, v in out['session_summary']['buckets_6h_utc'].items()) + f"؛ ساعات صفرية {len(out['session_summary']['zero_actionable_hours_utc'])} — نمط مستخرج من نفس النافذة = فرضية بس، تشخيص بس، مفيش تغيير بوابة",
              f"- هامش الـ pivot لصفوف WAIT (clearance_summary): بيه clearance {out['clearance_summary']['wait']['with_clearance']}/{out['clearance_summary']['wait']['rows']}، قريب من البوابة (>-0.5 ATR) {out['clearance_summary']['wait']['near_miss_gt_minus_0p5']} ({out['clearance_summary']['wait']['near_share_pct']}%)، وسيط {out['clearance_summary']['wait']['median']} ATR، أبعد {out['clearance_summary']['wait']['min']}؛ نطاقات {out['clearance_summary']['bands_atr']}؛ GO clearance {out['clearance_summary']['go_clearances_atr']} — وصف بس، مفيش تغيير بوابة",
              f"- تقلب ATR% من السعر (volatility_summary): بيه ATR% {out['volatility_summary']['overall']['with_atr_pct']}/{out['volatility_summary']['overall']['rows']}، وسيط {out['volatility_summary']['overall']['median_pct']}%؛ قابل للتنفيذ وسيط {out['volatility_summary']['actionable']['median_pct']}% مقابل STAND ASIDE {out['volatility_summary']['stand_aside']['median_pct']}%؛ آخر قراءة " + "، ".join(f"{k} {v['atr_pct']}% (x{v['ratio_to_median']} من وسيطه)" for k, v in out['volatility_summary']['latest_by_symbol'].items()) + f"؛ نطاقات {out['volatility_summary']['bands_pct']} — وصف بس، مفيش تغيير بوابة",
              f"- المخاطرة المخططة (planned_risk_summary): خطط WAIT/GO بيها entry/stop {out['planned_risk_summary']['overall']['with_plan']}/{out['planned_risk_summary']['overall']['rows']}، وسيط مسافة الستوب {out['planned_risk_summary']['overall']['stop_pct_median']}% من الدخول (أدنى {out['planned_risk_summary']['overall']['stop_pct_min']}% / أقصى {out['planned_risk_summary']['overall']['stop_pct_max']}%)، TP1 وسيط {out['planned_risk_summary']['overall']['tp1_r_median']}R وTP2 وسيط {out['planned_risk_summary']['overall']['tp2_r_median']}R؛ نوتشنال ضمني عند مخاطرة 1% وسيط x{out['planned_risk_summary']['overall']['implied_notional_x_median']}، سقف 3x بيقيّد {out['planned_risk_summary']['overall']['cap_binds_rows']} صف؛ تكلفة الاحتكاك وسيط {out['planned_risk_summary']['overall']['cost_drag_r_median']}R وبـ1.5x تبقى {out['planned_risk_summary']['overall']['cost_drag_r_1p5x_median']}R (من غير funding/gap)؛ نطاقات {out['planned_risk_summary']['bands_stop_pct']} — وصف بس، مفيش تغيير بوابة/حجم",
              f"- مسافة الدخول (entry_distance_summary): خطط WAIT/GO بيها entry/price/ATR {out['entry_distance_summary']['overall']['with_entry_distance']}/{out['entry_distance_summary']['overall']['rows']}، وسيط المسافة من سعر الإشارة للدخول {out['entry_distance_summary']['overall']['dist_atr_median']} ATR ({out['entry_distance_summary']['overall']['dist_pct_abs_median']}% من السعر، موقعة {out['entry_distance_summary']['overall']['dist_pct_signed_median']}%)، أدنى {out['entry_distance_summary']['overall']['dist_atr_min']} / أقصى {out['entry_distance_summary']['overall']['dist_atr_max']} ATR؛ جهات الدخول {out['entry_distance_summary']['overall']['sides']} (pullback = مستني ارتداد، chase = ورا السعر في اتجاه الصفقة)؛ نطاقات ATR {out['entry_distance_summary']['bands_dist_atr']} — وصف بس، مفيش تغيير بوابة/دخول",
              f"- مسافة الأهداف (target_distance_summary): خطط WAIT/GO بيها entry/ATR/هدف {out['target_distance_summary']['overall']['with_target_distance']}/{out['target_distance_summary']['overall']['rows']}، وسيط مسافة TP1 {out['target_distance_summary']['overall']['tp1_dist_atr_median']} ATR وTP2 {out['target_distance_summary']['overall']['tp2_dist_atr_median']} ATR ({out['target_distance_summary']['overall']['tp2_dist_pct_median']}% من الدخول، أدنى {out['target_distance_summary']['overall']['tp2_dist_atr_min']} / أقصى {out['target_distance_summary']['overall']['tp2_dist_atr_max']} ATR)؛ TP1 بياخد وسيط {out['target_distance_summary']['overall']['tp1_share_of_tp2_median']} من مسافة TP2، والسفر الكلي من سعر الإشارة لـ TP2 وسيط {out['target_distance_summary']['overall']['travel_to_tp2_atr_median']} ATR؛ نطاقات TP2 {out['target_distance_summary']['bands_tp2_dist_atr']} — وصف بس، مفيش تغيير بوابة/هدف",
              f"- زون الدخول (entry_zone_summary): خطط WAIT/GO بيها entry/ATR/زون قابلة للقراءة {out['entry_zone_summary']['overall']['with_entry_zone']}/{out['entry_zone_summary']['overall']['rows']}، وسيط عرض الزون {out['entry_zone_summary']['overall']['width_atr_median']} ATR ({out['entry_zone_summary']['overall']['width_pct_median']}% من الدخول، أدنى {out['entry_zone_summary']['overall']['width_atr_min']} / أقصى {out['entry_zone_summary']['overall']['width_atr_max']} ATR)؛ موضع الدخول جوه الزون وسيط {out['entry_zone_summary']['overall']['entry_pos_median']} (0 = الحافة السفلى)؛ عرض الزون بـR وسيط {out['entry_zone_summary']['overall']['width_r_median']}R وتكلفة ملء المنتصف مقابل سعر الدخول المسجل وسيط {out['entry_zone_summary']['overall']['fill_cost_r_median']}R (موجب = الملء أسوأ)؛ نطاقات العرض {out['entry_zone_summary']['bands_width_atr']} — وصف بس، مفيش تغيير بوابة/دخول/ملء",
              f"- اتساق هندسة الخطة (plan_geometry_summary): خطط WAIT/GO بيها هندسة كاملة {out['plan_geometry_summary']['overall']['with_geometry']}/{out['plan_geometry_summary']['overall']['rows']}، كل الفحوصات سليمة {out['plan_geometry_summary']['overall']['all_ok']['ok']}/{out['plan_geometry_summary']['overall']['all_ok']['n']} (ستوب في الجهة الصح {out['plan_geometry_summary']['overall']['stop_side']['ok']}/{out['plan_geometry_summary']['overall']['stop_side']['n']}، ترتيب TP1 قبل TP2 {out['plan_geometry_summary']['overall']['tp_order']['ok']}/{out['plan_geometry_summary']['overall']['tp_order']['n']})؛ rr_tp2 المسجل بيطابق المحسوب {out['plan_geometry_summary']['overall']['rr_match']['ok']}/{out['plan_geometry_summary']['overall']['rr_match']['n']} (فرق وسيط {out['plan_geometry_summary']['overall']['rr_diff_median']}، أدنى {out['plan_geometry_summary']['overall']['rr_diff_min']} / أقصى {out['plan_geometry_summary']['overall']['rr_diff_max']})؛ الدخول جوه الزون {out['plan_geometry_summary']['overall']['entry_in_zone']['ok']}/{out['plan_geometry_summary']['overall']['entry_in_zone']['n']}؛ rr_tp2 على أساس منتصف الزون بيطابق {out['plan_geometry_summary']['overall']['rr_match_midpoint']['ok']}/{out['plan_geometry_summary']['overall']['rr_match_midpoint']['n']} (فرق وسيط {out['plan_geometry_summary']['overall']['rr_diff_midpoint_median']})، تصنيف الأساس {out['plan_geometry_summary']['rr_convention']}؛ TP1 على أساس منتصف الزون وسيط {out['plan_geometry_summary']['overall']['tp1_rr_midpoint_median']}R (n={out['plan_geometry_summary']['overall']['tp1_rr_midpoint_n']})، قوالب TP1 {out['plan_geometry_summary']['tp1_template_clusters']} — وصف بس، مفيش تغيير بوابة/خطة",
              f"- تنبيهات حالية (24 ساعة): {out['current_alerts'] or 'لا شيء'}",
              f"- تنبيهات تاريخية: {out['alerts'] or 'لا شيء'}", ""]
    with open(os.path.join(HERE, "JOURNAL_INTEGRITY_AR.md"), "w") as f:
        f.write("\n".join(lines))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
