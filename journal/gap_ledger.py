#!/usr/bin/env python3
"""Gap ledger (cycle 161, non-K, read-only): permanent 15m slot loss.

Per symbol: missing candle_close slots between first/last journalled
close, grouped into episodes; tail-due missing (due = floor15(now-12m
grace), same rule as journal_integrity cycle 59); upper-bound lost
candidates = missing slots x observed (WAIT+GO)/verdict rate.
Bound, not evidence: missing slots may have held anything.
Writes journal/GAP_LEDGER.json + GAP_LEDGER_AR.md. Never writes signals.
"""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

J = Path(__file__).resolve().parent
SLOT = timedelta(minutes=15)

def parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)

def fmt(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

def episodes(missing):
    """Group sorted missing closes into consecutive-15m episodes."""
    eps = []
    for t in missing:
        if eps and t - eps[-1]["end"] == SLOT:
            eps[-1]["end"] = t; eps[-1]["slots"] += 1
        else:
            eps.append({"start": t, "end": t, "slots": 1})
    return [{"start": fmt(e["start"]), "end": fmt(e["end"]), "slots": e["slots"],
             "hours": round(e["slots"] * 0.25, 2)} for e in eps]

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

def build(rows, now):
    due = (now - timedelta(minutes=12)).replace(
        minute=(now - timedelta(minutes=12)).minute // 15 * 15,
        second=0, microsecond=0)
    out = {"generated_utc": fmt(now), "due_close_utc": fmt(due), "symbols": {}}
    verdicts = [r for r in rows if r.get("candle_close_utc")]
    actionable = sum(1 for r in verdicts if r.get("verdict") in ("WAIT", "GO", "TACTICAL GO"))
    rate = actionable / len(verdicts) if verdicts else 0.0
    out["observed_actionable_rate"] = round(rate, 6)
    out["observed_verdicts"] = len(verdicts)
    total_missing = 0
    for sym in sorted({r["symbol"] for r in verdicts}):
        closes = sorted({parse(r["candle_close_utc"]) for r in verdicts
                         if r["symbol"] == sym})
        have = set(closes)
        missing, t = [], closes[0]
        while t <= closes[-1]:
            if t not in have:
                missing.append(t)
            t += SLOT
        tail, t = [], closes[-1] + SLOT
        while t <= due:
            tail.append(t); t += SLOT
        eps = episodes(missing)
        total_missing += len(missing) + len(tail)
        out["symbols"][sym] = {
            "first_close": fmt(closes[0]), "last_close": fmt(closes[-1]),
            "journalled_slots": len(closes),
            "missing_interior_slots": len(missing),
            "missing_tail_slots": len(tail),
            "gap_episodes": eps,
            "largest_episode_slots": max((e["slots"] for e in eps), default=0),
            "lost_candidate_upper_bound": round((len(missing) + len(tail)) * rate, 2),
        }
    out["total_missing_slots"] = total_missing
    out["lost_candidate_upper_bound_total"] = round(total_missing * rate, 2)
    out["note"] = ("Upper bound only: missing slots x observed actionable rate. "
                   "Not evidence any candidate existed. Non-K, read-only.")
    return out

def render_ar(d):
    lines = ["# سجل الفجوات — MaFin الأصلي (دورة 161، غير-K، قراءة فقط)",
             f"- اتولّد: {d['generated_utc']} · آخر إغلاق مستحق: {d['due_close_utc']}",
             f"- معدل القابل للتنفيذ المرصود (WAIT+GO): {d['observed_actionable_rate']:.4f} "
             f"على {d['observed_verdicts']} فيرديكت"]
    for sym, s in d["symbols"].items():
        lines.append(f"- {sym}: آخر إغلاق {s['last_close']} · مفقود داخلي "
                     f"{s['missing_interior_slots']} · ذيل {s['missing_tail_slots']} · "
                     f"أكبر فجوة {s['largest_episode_slots']} slot · "
                     f"حد أعلى لمرشحين ضايعين {s['lost_candidate_upper_bound']}")
        for e in s["gap_episodes"]:
            if e["slots"] >= 8:
                lines.append(f"  - فجوة {e['start']} -> {e['end']} ({e['slots']} slot = {e['hours']} ساعة)")
    lines.append(f"- الإجمالي المفقود: {d['total_missing_slots']} slot · "
                 f"حد أعلى ضايع: {d['lost_candidate_upper_bound_total']} مرشح (حد أعلى، مش دليل)")
    return "\n".join(lines) + "\n"

def selftest():
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = [{"symbol": "BTCUSDT", "verdict": "STAND ASIDE",
             "candle_close_utc": fmt(base + SLOT * i)} for i in (0, 1, 4, 5)]
    rows[0]["verdict"] = "WAIT"
    d = build(rows, base + SLOT * 7 + timedelta(minutes=13))
    s = d["symbols"]["BTCUSDT"]
    assert s["missing_interior_slots"] == 2, s          # slots 2,3
    assert s["gap_episodes"][0]["slots"] == 2
    assert s["missing_tail_slots"] == 2, s              # due=slot7, have to 5
    assert d["observed_actionable_rate"] == 0.25
    assert s["lost_candidate_upper_bound"] == 1.0       # 4 missing x 0.25
    r2, bad = parse_signals('{"a": 1}\nNOT JSON\n{"b": 2}\n{"trunc')
    assert r2 == [{"a": 1}, {"b": 2}] and bad == 2, (r2, bad)
    r3, bad3 = parse_signals("")
    assert r3 == [] and bad3 == 0
    print("SELFTEST PASS gap_ledger")

if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest(); raise SystemExit(0)
    rows, bad = parse_signals((J / "signals.jsonl").read_text())
    d = build(rows, datetime.now(timezone.utc))
    d["unparsable_lines"] = bad
    if bad:
        print(f"ALERT gap_ledger: {bad} unparsable signals.jsonl line(s) skipped")
    (J / "GAP_LEDGER.json").write_text(json.dumps(d, indent=2, ensure_ascii=False))
    (J / "GAP_LEDGER_AR.md").write_text(render_ar(d))
    print(json.dumps({k: d[k] for k in ("total_missing_slots",
          "lost_candidate_upper_bound_total", "due_close_utc")}, ensure_ascii=False))
    for sym, s in d["symbols"].items():
        print(sym, "last", s["last_close"], "interior", s["missing_interior_slots"],
              "tail", s["missing_tail_slots"], "largest", s["largest_episode_slots"])
