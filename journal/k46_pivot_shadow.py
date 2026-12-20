#!/usr/bin/env python3
"""K46 forward ledger — MaFin original Livermore pivot gate shadow (cycle 46).

Frozen spec: plan/MAFIN_K46_FROZEN_SPEC.md (epoch candle_close >=
2026-12-20T13:00:00Z). Read-only vs signals/equity/v17: derives blocked
arm (WAIT + verdict_original GO/TACTICAL GO + TIMING_PIVOT_FAIL, scored
counterfactually) vs passed arm (post-gate GO/TACTICAL GO) aggregates
from signals.jsonl; outcomes via equity_tracker.simulate() imported
unchanged, fixed $100 independent balance. Unit = episode-first (same
symbol+direction+arm chained within 4h). Ledger R is monitoring parity
(0.07%/side, funding not modeled); verdict repricing at
1.5x+funding+gap is required by the spec.
Outputs journal/K46_PIVOT_SHADOW.json + K46_PIVOT_SHADOW_AR.md; one-line
stdout. --selftest: synthetic exact cases, no network, no file writes.
Paper/unproven; changes no alert, gate, or equity behaviour.
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from equity_tracker import INST, fetch_1m, simulate

J = Path("/home/hatch/workspace/million-dollar-system/journal")
SIGNALS = J / "signals.jsonl"
OUT_JSON = J / "K46_PIVOT_SHADOW.json"
OUT_AR = J / "K46_PIVOT_SHADOW_AR.md"
EPOCH_CLOSE = "2026-12-20T13:00:00Z"
EPISODE_GAP_MS = 4 * 3600_000
GATE_TRADES = 200


def _ms(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp() * 1000)


def classify(row):
    """Pure. Returns dict or None for non-candidate rows."""
    verdict = row.get("verdict")
    if (verdict == "WAIT"
            and row.get("verdict_original") in ("GO", "TACTICAL GO")
            and row.get("timing_gate") == "TIMING_PIVOT_FAIL"):
        arm = "BLOCKED"
    elif verdict in ("GO", "TACTICAL GO"):
        arm = "PASSED"
    else:
        return None
    close = row.get("candle_close_utc") or ""
    return {
        "arm": arm,
        "epoch": "forward" if close >= EPOCH_CLOSE else "pre_spec",
        "symbol": row.get("symbol"),
        "direction": (row.get("direction") or "").upper(),
        "regime": row.get("regime"),
        "pivot_clearance_atr": row.get("pivot_clearance_atr"),
        "candle_close_utc": close,
        "ts_utc": row.get("ts_utc"),
    }


def assign_episodes(cands):
    """cands sorted by ts; chain same symbol+direction+arm within 4h. Pure."""
    ep, last = -1, {}
    for c in cands:
        key = (c["symbol"], c["direction"], c["arm"])
        if key not in last or _ms(c["ts_utc"]) - last[key] > EPISODE_GAP_MS:
            ep += 1
            c["episode_first"] = True
        else:
            c["episode_first"] = False
        c["episode"] = ep
        last[key] = _ms(c["ts_utc"])
    return cands


def aggregate(rows):
    """rows: scored episode-first or per-signal dicts with status/r. Pure."""
    closed = [r for r in rows if str(r.get("status", "")).startswith("CLOSED")]
    rs = [r["r_multiple"] or 0 for r in closed]
    gains = sum(r for r in rs if r > 0)
    losses = -sum(r for r in rs if r < 0)
    return {
        "n": len(rows),
        "closed": len(closed),
        "wins": sum(1 for r in rs if r > 0),
        "sum_r": round(sum(rs), 4),
        "e_r": round(sum(rs) / len(rs), 4) if rs else None,
        "pf": round(gains / losses, 4) if losses > 0 else (None if not gains else 99.0),
        "expired_no_fill": sum(1 for r in rows if r.get("status") == "EXPIRED_NO_FILL"),
        "provisional": sum(1 for r in rows
                           if not str(r.get("status", "")).startswith("CLOSED")
                           and r.get("status") != "EXPIRED_NO_FILL"),
    }


def selftest():
    base = {"symbol": "ETHUSDT", "direction": "LONG",
            "candle_close_utc": "2026-12-20T13:00:00Z",
            "ts_utc": "2026-12-20T13:01:00Z", "regime": "BULL_TREND",
            "verdict": "WAIT", "verdict_original": "TACTICAL GO",
            "timing_gate": "TIMING_PIVOT_FAIL", "pivot_clearance_atr": -1.2}
    cases = []
    c = classify(base)
    cases.append(("blocked forward arm",
                  c["arm"] == "BLOCKED" and c["epoch"] == "forward"))
    c = classify({**base, "candle_close_utc": "2026-12-20T12:45:00Z"})
    cases.append(("pre-epoch excluded", c["epoch"] == "pre_spec"))
    c = classify({**base, "verdict": "TACTICAL GO",
                  "verdict_original": None, "timing_gate": "PASS"})
    cases.append(("passed arm", c["arm"] == "PASSED"))
    cases.append(("wait without pivot fail ignored",
                  classify({**base, "timing_gate": None}) is None))
    cases.append(("stand aside ignored",
                  classify({**base, "verdict": "STAND ASIDE"}) is None))
    mk = lambda ts, arm="BLOCKED", sym="ETHUSDT": {
        "symbol": sym, "direction": "LONG", "arm": arm, "ts_utc": ts}
    eps = assign_episodes([mk("2026-12-20T13:01:00Z"),
                           mk("2026-12-20T14:01:00Z"),
                           mk("2026-12-20T19:01:00Z"),
                           mk("2026-12-20T19:02:00Z", arm="PASSED")])
    cases.append(("episode chain 4h per arm",
                  [e["episode_first"] for e in eps] == [True, False, True, True]))
    agg = aggregate([{"status": "CLOSED_BE_AFTER_TP1", "r_multiple": 0.3},
                     {"status": "CLOSED_STOP", "r_multiple": -1.1},
                     {"status": "EXPIRED_NO_FILL", "r_multiple": None},
                     {"status": "OPEN", "r_multiple": None}])
    cases.append(("aggregate maths",
                  agg == {"n": 4, "closed": 2, "wins": 1, "sum_r": -0.8,
                          "e_r": -0.4, "pf": round(0.3 / 1.1, 4),
                          "expired_no_fill": 1, "provisional": 1}))
    cases.append(("empty aggregate",
                  aggregate([])["e_r"] is None and aggregate([])["closed"] == 0))
    for name, ok in cases:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"selftest {sum(ok for _, ok in cases)}/{len(cases)}")
    return 0 if all(ok for _, ok in cases) else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    raw = []
    for line in SIGNALS.read_text().splitlines():
        try:
            raw.append(json.loads(line))
        except Exception:
            continue
    classified = [(r, classify(r)) for r in raw]
    classified = [(r, c) for r, c in classified if c]
    counts = {
        "pre_spec_blocked": sum(1 for _, c in classified
                                if c["arm"] == "BLOCKED" and c["epoch"] == "pre_spec"),
        "pre_spec_passed": sum(1 for _, c in classified
                               if c["arm"] == "PASSED" and c["epoch"] == "pre_spec"),
    }
    fwd = [(r, c) for r, c in classified if c["epoch"] == "forward"]
    fwd.sort(key=lambda rc: rc[0].get("ts_utc") or "")
    assign_episodes([c for _, c in fwd])
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    rows = []
    for r, c in fwd:
        sig_ms = _ms(r["ts_utc"])
        candles = fetch_1m(INST[r["symbol"]], sig_ms, now_ms)
        t = simulate(r, candles, 100.0)
        rows.append({**c, "status": t["status"],
                     "r_multiple": t.get("r_multiple"),
                     "entry": t.get("entry")})
    arms = {}
    for arm in ("BLOCKED", "PASSED"):
        arm_rows = [r for r in rows if r["arm"] == arm]
        arms[arm] = {
            "per_signal": aggregate(arm_rows),
            "episode_first": aggregate([r for r in arm_rows if r["episode_first"]]),
            "episodes": sum(1 for r in arm_rows if r["episode_first"]),
        }
    blocked_closed = arms["BLOCKED"]["episode_first"]["closed"]
    out = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "paper_unproven": True, "system": "MaFin-original", "k": 46,
        "spec": "plan/MAFIN_K46_FROZEN_SPEC.md", "epoch_close_gte": EPOCH_CLOSE,
        "counts": counts, "arms": arms,
        "gate": {"target_closed_episodes": GATE_TRADES,
                 "blocked_closed_episodes": blocked_closed,
                 "distance": GATE_TRADES - blocked_closed,
                 "verdict": "MONITORING_ONLY_EDGE_NOT_PROVEN"},
        "rows": rows,
    }
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    b = arms["BLOCKED"]["episode_first"]
    p = arms["PASSED"]["episode_first"]
    lines = [
        "# دفتر K46 — MaFin الأصلي، ظل بوابة Livermore pivot (ورقي / غير مثبت)",
        f"- توليد: {out['generated_utc']} | epoch من إغلاق {EPOCH_CLOSE} | "
        f"مواصفة مجمّدة: plan/MAFIN_K46_FROZEN_SPEC.md",
        f"- قبل المواصفة (لا يُحسب): محجوبين {counts['pre_spec_blocked']}، "
        f"عدّوا البوابة {counts['pre_spec_passed']}",
        f"- ذراع المحجوبين (حلقة-أولى، مضاد للواقع): مقفولة "
        f"{b['closed']}/{GATE_TRADES}، E[R]={b['e_r']}، PF={b['pf']}، "
        f"مجموع {b['sum_r']:+.3f}R",
        f"- ذراع اللي عدّوا (حلقة-أولى): مقفولة {p['closed']}، "
        f"E[R]={p['e_r']}، PF={p['pf']}، مجموع {p['sum_r']:+.3f}R",
        "- قياس فقط؛ لا تغيير بوابة ولا فلوس حقيقية قبل بوابة 200 صفقة "
        "forward وإعادة تسعير 1.5x تكاليف + تمويل + فجوة. الحافة غير مثبتة.",
    ]
    OUT_AR.write_text("\n".join(lines) + "\n")
    print(f"K46_PIVOT_SHADOW blocked_closed_episodes={b['closed']}/{GATE_TRADES} "
          f"blocked_e_r={b['e_r']} passed_closed_episodes={p['closed']} "
          f"pre_spec_blocked={counts['pre_spec_blocked']} "
          f"pre_spec_passed={counts['pre_spec_passed']} "
          f"verdict=MONITORING_ONLY_EDGE_NOT_PROVEN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
