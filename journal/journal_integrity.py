#!/usr/bin/env python3
"""Journal integrity audit (PDCA cycle 31, non-K). Read-only vs signals.jsonl.

Frozen metrics/alerts: plan/PDCA_CYCLE31_PREFLIGHT.md; last-24h window
split + current_alerts: plan/PDCA_CYCLE34_PREFLIGHT.md (historical
alerts kept, current health separated so a fixed runner stops
permanently firing red).
Outputs JOURNAL_INTEGRITY.json + JOURNAL_INTEGRITY_AR.md beside this file.
"""
import json, math, os, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNALS = os.path.join(HERE, "signals.jsonl")
KNOWN_VERDICTS = {"STAND ASIDE", "WAIT", "TACTICAL GO", "GO"}
KNOWN_DIRS = {"LONG", "SHORT", "NEUTRAL"}
# Cycle 41: boundary-alignment fix live-verified 2026-12-19 ~13:00Z
# (cycle 34). Rows closing at/before this are pre-fix legacy; the
# post_fix block separates them inside the rolling 24h window so a
# legacy-polluted LAG_P95_24H alert is interpretable. Display only.
FIX_TS = "2026-12-19T13:00:00Z"


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def audit(rows, fix_ts=FIX_TS):
    alerts, per_symbol = [], {}
    lags, neg_lag, off_boundary, out_of_order = [], 0, 0, 0
    violations = []
    prev_ts = None
    seen = Counter()
    timing_schema = 0
    slots = defaultdict(set)
    bounds = {}
    for i, r in enumerate(rows):
        sym, verdict = r.get("symbol"), r.get("verdict")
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
        if verdict not in KNOWN_VERDICTS:
            violations.append(f"row{i} unknown verdict {verdict!r}")
        if r.get("direction") not in KNOWN_DIRS:
            violations.append(f"row{i} unknown direction {r.get('direction')!r}")
        if not r.get("price") or r["price"] <= 0:
            violations.append(f"row{i} bad price {r.get('price')!r}")
        if verdict in ("WAIT", "TACTICAL GO", "GO"):
            for f in ("entry", "stop", "target_tp1", "target_tp2"):
                if r.get(f) is None:
                    violations.append(f"row{i} {verdict} missing {f}")
        if verdict == "STAND ASIDE" and r.get("entry") is not None:
            violations.append(f"row{i} STAND ASIDE with entry {r['entry']}")
    duplicates = {f"{s} {c}": n for (s, c), n in seen.items() if n > 1}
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
        pf_lags, legacy_closes = [], []
        for r in rows:
            close = parse_ts(r["candle_close_utc"])
            if not (win_lo < close <= hi_all):
                continue
            lag = (parse_ts(r["ts_utc"]) - close).total_seconds() / 60.0
            if close > fix:
                pf_lags.append(lag)
            elif lag > 10:
                legacy_closes.append(close)
        per_sym_pf = {}
        for sym in sorted(bounds):
            present = sum(1 for t in slots[sym] if pf_lo < t <= hi_all)
            per_sym_pf[sym] = {
                "expected_slots": expected_pf, "present_slots": present,
                "missing_slots": expected_pf - present,
                "coverage_pct": round(100.0 * present / expected_pf, 2)
                if expected_pf else 0.0}
        ps = sorted(pf_lags)
        pp95 = ps[min(len(ps) - 1, math.ceil(0.95 * len(ps)) - 1)] if ps else None
        post_fix = {
            "fix_ts": fix_ts, "per_symbol": per_sym_pf,
            "lag": {"median_min": round(statistics.median(pf_lags), 2) if pf_lags else None,
                    "p95_min": round(pp95, 2) if pp95 is not None else None,
                    "max_min": round(max(pf_lags), 2) if pf_lags else None,
                    "rows": len(pf_lags)},
            "legacy_high_lag_rows_in_24h": len(legacy_closes),
            "lag_alert_clears_after_utc":
                (max(legacy_closes) + timedelta(hours=24)).strftime("%Y-%m-%dT%H:%MZ")
                if legacy_closes else None,
        }
    if duplicates:
        alerts.append(f"DUPLICATES {len(duplicates)}")
        current_alerts.append(f"DUPLICATES {len(duplicates)}")
    if lag_stats["p95_min"] is not None and lag_stats["p95_min"] > 10:
        alerts.append(f"LAG_P95 {lag_stats['p95_min']}m")
    if neg_lag:
        alerts.append(f"NEGATIVE_LAG {neg_lag}")
        current_alerts.append(f"NEGATIVE_LAG {neg_lag}")
    if violations:
        alerts.append(f"CONSISTENCY {len(violations)}")
        current_alerts.append(f"CONSISTENCY {len(violations)}")
    alerts += [a for a in current_alerts if a not in alerts]
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "paper_unproven": True, "rows": len(rows),
        "verdicts": dict(Counter(r.get("verdict") for r in rows)),
        "per_symbol": per_symbol, "duplicates": duplicates,
        "lag": lag_stats, "off_15m_boundary": off_boundary,
        "out_of_order_rows": out_of_order,
        "timing_schema_rows": timing_schema,
        "pre_timing_schema_rows": len(rows) - timing_schema,
        "consistency_violations": violations[:20],
        "consistency_violation_count": len(violations),
        "window_24h": window_24h,
        "post_fix": post_fix,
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
    assert kinds == {"DUPLICATES", "LOW_COVERAGE", "LOW_COVERAGE_24H",
                     "NEGATIVE_LAG", "CONSISTENCY"}, out["alerts"]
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
    print("SELFTEST OK", out["alerts"], "| current clean fixture:", out2["current_alerts"],
          "| post_fix legacy:", pf["legacy_high_lag_rows_in_24h"],
          "clears", pf["lag_alert_clears_after_utc"])


def main():
    if "--selftest" in sys.argv:
        selftest(); return
    rows = [json.loads(l) for l in open(SIGNALS) if l.strip()]
    out = audit(rows)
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
    lines += [f"- تكرارات: {len(out['duplicates'])}",
              f"- تأخير التسجيل (كل التاريخ): وسيط {out['lag']['median_min']}د / p95 {out['lag']['p95_min']}د / أقصى {out['lag']['max_min']}د",
              f"- مخالفات اتساق: {out['consistency_violation_count']}",
              f"- تنبيهات حالية (24 ساعة): {out['current_alerts'] or 'لا شيء'}",
              f"- تنبيهات تاريخية: {out['alerts'] or 'لا شيء'}", ""]
    with open(os.path.join(HERE, "JOURNAL_INTEGRITY_AR.md"), "w") as f:
        f.write("\n".join(lines))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
