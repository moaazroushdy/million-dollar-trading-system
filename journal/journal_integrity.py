#!/usr/bin/env python3
"""Journal integrity audit (PDCA cycle 31, non-K). Read-only vs signals.jsonl.

Frozen metrics/alerts: plan/PDCA_CYCLE31_PREFLIGHT.md.
Outputs JOURNAL_INTEGRITY.json + JOURNAL_INTEGRITY_AR.md beside this file.
"""
import json, math, os, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNALS = os.path.join(HERE, "signals.jsonl")
KNOWN_VERDICTS = {"STAND ASIDE", "WAIT", "TACTICAL GO", "GO"}
KNOWN_DIRS = {"LONG", "SHORT", "NEUTRAL"}


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def audit(rows):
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
    if duplicates:
        alerts.append(f"DUPLICATES {len(duplicates)}")
    if lag_stats["p95_min"] is not None and lag_stats["p95_min"] > 10:
        alerts.append(f"LAG_P95 {lag_stats['p95_min']}m")
    if neg_lag:
        alerts.append(f"NEGATIVE_LAG {neg_lag}")
    if violations:
        alerts.append(f"CONSISTENCY {len(violations)}")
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
        "alerts": alerts,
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
    assert kinds == {"DUPLICATES", "LOW_COVERAGE", "NEGATIVE_LAG", "CONSISTENCY"}, out["alerts"]
    assert out["per_symbol"]["BTCUSDT"]["missing_slots"] == 2
    assert out["consistency_violation_count"] == 3, out["consistency_violations"]
    print("SELFTEST OK", out["alerts"])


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
    lines += [f"- تكرارات: {len(out['duplicates'])}",
              f"- تأخير التسجيل: وسيط {out['lag']['median_min']}د / p95 {out['lag']['p95_min']}د / أقصى {out['lag']['max_min']}د",
              f"- مخالفات اتساق: {out['consistency_violation_count']}",
              f"- تنبيهات: {out['alerts'] or 'لا شيء'}", ""]
    with open(os.path.join(HERE, "JOURNAL_INTEGRITY_AR.md"), "w") as f:
        f.write("\n".join(lines))
    print(json.dumps(out))


if __name__ == "__main__":
    main()
