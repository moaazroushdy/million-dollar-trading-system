#!/usr/bin/env python3
"""Pivot-margin audit (cycle 53, non-K): is the +0.25 ATR Livermore pivot
gate a marginal filter or a binary veto for MaFin-original candidates?
Read-only vs signals/equity. Episode-first WAITs, pre-fix-bug excluded.
Outputs PIVOT_MARGIN_AUDIT.json/AR.md. Counterfactual R is not profit."""
import json, os, statistics, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
THRESHOLD = 0.25
SENSITIVITY = [0.25, 0.0, -0.5, -1.0, -2.0]

def bucket(margin):
    return "near" if margin <= 0.5 else ("mid" if margin <= 1.5 else "far")

def verdict(near_share):
    if near_share >= 0.50: return "MARGINAL_FILTER_THRESHOLD_SENSITIVE"
    if near_share <= 0.25: return "BINARY_VETO_THRESHOLD_INSENSITIVE"
    return "MIXED"

def audit(waits, signals_by_ts):
    eps = [w for w in waits if w.get("episode_first")]
    pre = [w for w in eps if w.get("pivot_era") == "pre_fix_bug"]
    true_eps = [w for w in eps if w.get("pivot_era") != "pre_fix_bug"
                and w.get("pivot_clearance_atr") is not None]
    rows = []
    for w in true_eps:
        c = w["pivot_clearance_atr"]; margin = round(THRESHOLD - c, 4)
        sig = signals_by_ts.get(w["ts_utc"], {})
        rows.append({"ts_utc": w["ts_utc"], "symbol": w["symbol"],
                     "direction": w["direction"], "regime": sig.get("regime"),
                     "clearance_atr": c, "margin_atr": margin,
                     "bucket": bucket(margin), "cf_status": w.get("cf_status"),
                     "cf_r": w.get("cf_r_multiple")})
    buckets = {}
    for b in ("near", "mid", "far"):
        rs = [r for r in rows if r["bucket"] == b]
        closed = [r["cf_r"] for r in rs if r["cf_r"] is not None]
        buckets[b] = {"episodes": len(rs), "closed_cf": len(closed),
                      "cf_sum_r": round(sum(closed), 4) if closed else None,
                      "cf_e_r": round(sum(closed)/len(closed), 4) if closed else None,
                      "regimes": dict(Counter(r["regime"] for r in rs)),
                      "directions": dict(Counter(r["direction"] for r in rs))}
    near_share = (buckets["near"]["episodes"]/len(rows)) if rows else 0.0
    margins = [r["margin_atr"] for r in rows]
    return {"paper_unproven": True, "threshold_atr": THRESHOLD,
            "episode_first_waits": len(eps), "pre_fix_bug_excluded": len(pre),
            "true_definition_episodes": len(rows), "rows": rows,
            "buckets": buckets, "near_share": round(near_share, 4),
            "margin_median_atr": round(statistics.median(margins), 4) if margins else None,
            "margin_min_atr": min(margins) if margins else None,
            "sensitivity_pass_episodes": {str(t): sum(1 for r in rows if r["clearance_atr"] >= t)
                                          for t in SENSITIVITY},
            "verdict": verdict(near_share) if rows else "NO_DATA"}

def selftest():
    waits = [
        {"ts_utc": "a", "symbol": "ETHUSDT", "direction": "SHORT", "episode_first": True,
         "pivot_era": "true_definition", "pivot_clearance_atr": -0.0264,
         "cf_status": "PENDING_ENTRY", "cf_r_multiple": None},
        {"ts_utc": "b", "symbol": "BTCUSDT", "direction": "SHORT", "episode_first": True,
         "pivot_era": "true_definition", "pivot_clearance_atr": -2.2371,
         "cf_status": "CLOSED_STOP", "cf_r_multiple": -1.13},
        {"ts_utc": "c", "symbol": "ETHUSDT", "direction": "LONG", "episode_first": True,
         "pivot_era": "pre_fix_bug", "pivot_clearance_atr": 0.0,
         "cf_status": "CLOSED_BE_AFTER_TP1", "cf_r_multiple": 0.338},
        {"ts_utc": "d", "symbol": "ETHUSDT", "direction": "SHORT", "episode_first": False,
         "pivot_era": "true_definition", "pivot_clearance_atr": -1.0,
         "cf_status": "CLOSED_STOP", "cf_r_multiple": -1.0}]
    r = audit(waits, {"a": {"regime": "BEAR_TREND"}, "b": {"regime": "BEAR_TREND"}})
    assert r["true_definition_episodes"] == 2 and r["pre_fix_bug_excluded"] == 1
    assert r["buckets"]["near"]["episodes"] == 1 and r["buckets"]["far"]["episodes"] == 1
    assert r["buckets"]["far"]["cf_e_r"] == -1.13
    assert r["sensitivity_pass_episodes"]["0.25"] == 0
    assert r["sensitivity_pass_episodes"]["-0.5"] == 1
    assert verdict(0.5).startswith("MARGINAL") and verdict(0.25).startswith("BINARY")
    assert verdict(0.4) == "MIXED" and bucket(0.5) == "near" and bucket(1.5) == "mid"
    # Cycle 179: load_waits upstream hardening
    import tempfile
    def _lw(text):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write(text); p = f.name
        try:
            return load_waits(p)
        finally:
            os.unlink(p)
    v, m, e = _lw('{"waits": [{"ts_utc":"a","symbol":"ETHUSDT","direction":"SHORT"},'
                  ' {"ts_utc":"b"}, 42]}')
    assert len(v) == 1 and m == 2 and e is None
    v, m, e = _lw('{"waits": [{"ts_utc": "a"')  # truncated mid-write
    assert v == [] and m == 0 and e and "JSONDecodeError" in e
    v, m, e = _lw('{"x": 1}')
    assert v == [] and e
    v, m, e = _lw('[1, 2]')
    assert v == [] and e
    v, m, e = load_waits(os.path.join(HERE, "NO_SUCH_FILE_cycle179.json"))
    assert v == [] and e and "FileNotFoundError" in e
    assert audit([], {})["verdict"] == "NO_DATA"
    print("SELFTEST 14/14 PASS")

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

def load_waits(path):
    # Cycle 179: upstream WAIT_COUNTERFACTUAL.json is written by an
    # earlier CHECK step; a kill mid-write (truncated JSON), a missing
    # file, or a schema drift must degrade to empty waits + ALERT +
    # NO_DATA, never crash this step (cycles 172-178 jsonl class).
    # Returns (valid_waits, malformed_count, error_or_None).
    try:
        with open(path) as f:
            cf = json.load(f)
    except Exception as e:
        return [], 0, f"{type(e).__name__}: {e}"
    if not isinstance(cf, dict) or not isinstance(cf.get("waits"), list):
        return [], 0, "upstream JSON not a dict with waits list"
    valid, malformed = [], 0
    for w in cf["waits"]:
        if isinstance(w, dict) and all(k in w for k in
                                       ("ts_utc", "symbol", "direction")):
            valid.append(w)
        else:
            malformed += 1
    return valid, malformed, None

def main():
    if "--selftest" in sys.argv:
        selftest(); return
    waits, malformed, upstream_error = load_waits(
        os.path.join(HERE, "WAIT_COUNTERFACTUAL.json"))
    if upstream_error:
        print(f"ALERT pivot_margin_audit: upstream WAIT_COUNTERFACTUAL.json "
              f"unusable ({upstream_error}); reporting NO_DATA")
    if malformed:
        print(f"ALERT pivot_margin_audit: {malformed} malformed wait row(s) skipped")
    _rows, bad = parse_signals(open(os.path.join(HERE, "signals.jsonl")).read())
    if bad:
        print(f"ALERT pivot_margin_audit: {bad} unparsable signals.jsonl line(s) skipped")
    signals = {s["ts_utc"]: s for s in _rows if s.get("ts_utc")}
    # Count rows truly lacking ts_utc (dict size also shrinks on
    # duplicate ts_utc across symbols — that is not missing data).
    missing_ts = sum(1 for s in _rows if not s.get("ts_utc"))
    if missing_ts:
        print(f"ALERT pivot_margin_audit: {missing_ts} signals row(s) missing ts_utc skipped")
    r = audit(waits, signals)
    r["unparsable_lines"] = bad
    r["malformed_waits"] = malformed
    r["upstream_waits_error"] = upstream_error
    r["signals_missing_ts"] = missing_ts
    with open(os.path.join(HERE, "PIVOT_MARGIN_AUDIT.json"), "w") as f:
        json.dump(r, f, indent=2, ensure_ascii=False)
    b = r["buckets"]
    ar = f"""# تدقيق هامش بوابة الـPivot — MaFin الأصلي (دورة 53، غير K)
ورقي/غير مثبت. وحدة = أول WAIT في كل حلقة، عصر ما قبل إصلاح الباج مستبعد.
- حلقات تعريف حقيقي: {r['true_definition_episodes']} (مستبعد pre-fix: {r['pre_fix_bug_excluded']})
- قريب (هامش ≤0.5 ATR): {b['near']['episodes']} | وسط: {b['mid']['episodes']} | بعيد (>1.5): {b['far']['episodes']}
- نسبة القريب: {r['near_share']:.1%}، وسيط الهامش {r['margin_median_atr']} ATR، أصغر هامش {r['margin_min_atr']}
- حساسية العتبة (عرض فقط): {r['sensitivity_pass_episodes']}
- الحكم المجمد: {r['verdict']}
R المضاد للواقع مش ربح. لا تغيير عتبة/بوابة؛ K=48.
"""
    with open(os.path.join(HERE, "PIVOT_MARGIN_AUDIT_AR.md"), "w") as f:
        f.write(ar)
    print(f"PIVOT_MARGIN episodes={r['true_definition_episodes']} near={b['near']['episodes']} "
          f"mid={b['mid']['episodes']} far={b['far']['episodes']} near_share={r['near_share']} "
          f"median_margin={r['margin_median_atr']} verdict={r['verdict']}")

if __name__ == "__main__":
    main()
