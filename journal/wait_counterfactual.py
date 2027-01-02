#!/usr/bin/env python3
"""Counterfactual ledger for WAIT (gate-blocked) candidates (PDCA cycle 30).

The Livermore pivot gate blocked 5/5 schema-era GO candidates as WAIT
TIMING_PIVOT_FAIL and nothing measured what the gate saved or cost.
This read-only tool simulates each blocked trade with
equity_tracker.simulate() imported unchanged (exact parity: zone-midpoint
fill, 24h validity, 50% TP1 -> breakeven -> TP2, stop-first in candle,
0.07%/side, funding not modeled), balance fixed $100 independent per
signal. Same symbol+direction WAITs within 4h = one episode; both
per-signal and per-episode (first only) sums reported — correlated
signals are not independent evidence. Definitions frozen in
plan/PDCA_CYCLE30_PREFLIGHT.md. Paper/unproven; changes no gate.
Outputs journal/WAIT_COUNTERFACTUAL.json + journal/WAIT_COUNTERFACTUAL_AR.md.
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from equity_tracker import INST, fetch_1m, simulate

J = Path("/home/hatch/workspace/million-dollar-system/journal")
SIGNALS = J / "signals.jsonl"
OUT_JSON = J / "WAIT_COUNTERFACTUAL.json"
OUT_AR = J / "WAIT_COUNTERFACTUAL_AR.md"
EPISODE_GAP_MS = 4 * 3600_000
STALE_OPEN_H = 24.0  # cycle 40: declared entry-validity horizon

def parse_signals(text):
    # Cycle 174: one truncated tail line (kill mid-append) must degrade
    # to a counted, alerted skip, never a silent ledger shrink.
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


def is_gate_blocked_wait(w):
    """Cycle 70: only a real gate-blocked candidate is counterfactual
    evidence. DEGRADED abstain WAITs (null direction/levels, cycle-63
    schema) were counted as episodes with INVALID_SIGNAL, provisional
    forever. Pure predicate; changes no gate."""
    return ((w.get("direction") or "").upper() in ("LONG", "SHORT")
            and w.get("entry_zone") is not None
            and w.get("stop") is not None
            and not w.get("degraded"))


def is_stale_open(status, age_h):
    """OPEN/PENDING beyond 24h: provisional that may never settle
    (simulate has no time exit). Display only; changes no rule."""
    return status in ("OPEN", "PENDING_ENTRY") and age_h > STALE_OPEN_H


def _ms(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp() * 1000)


def assign_episodes(waits):
    """waits sorted by ts; chain same symbol+direction within 4h. Pure."""
    ep, last = -1, {}
    for w in waits:
        key = (w["symbol"], (w.get("direction") or "").upper())
        if key not in last or _ms(w["ts_utc"]) - last[key] > EPISODE_GAP_MS:
            ep += 1
            w["_episode_first"] = True
        else:
            w["_episode_first"] = False
        w["_episode"] = ep
        last[key] = _ms(w["ts_utc"])
    return waits


def main():
    parsed, bad = parse_signals(SIGNALS.read_text())
    if bad:
        print(f"ALERT wait_counterfactual: {bad} unparsable signals.jsonl line(s) skipped")
    waits = [d for d in parsed if d.get("verdict") == "WAIT"]
    waits.sort(key=lambda d: d.get("ts_utc") or "")
    invalid = [w for w in waits if not is_gate_blocked_wait(w)]
    waits = [w for w in waits if is_gate_blocked_wait(w)]
    assign_episodes(waits)
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    rows = []
    for w in waits:
        sig_ms = _ms(w["ts_utc"])
        candles = fetch_1m(INST[w["symbol"]], sig_ms, now_ms)
        t = simulate(w, candles, 100.0)
        rows.append({
            "ts_utc": w["ts_utc"], "symbol": w["symbol"],
            "direction": (w.get("direction") or "").upper(),
            "pivot_clearance_atr": w.get("pivot_clearance_atr"),
            # cycle-28 bug signature: pivot set to spot, clearance identically 0
            "pivot_era": ("pre_fix_bug" if w.get("pivot_clearance_atr") == 0.0
                          and w.get("pivot_price") == w.get("price")
                          else "true_definition"),
            "episode": w["_episode"], "episode_first": w["_episode_first"],
            "cf_status": t["status"], "cf_entry": t.get("entry"),
            "cf_r_multiple": t.get("r_multiple"),
            "cf_pnl_usd_on_100": t.get("pnl_net_usd", t.get("unrealized_usd")),
            "age_h": round((now_ms - sig_ms) / 3600000, 2),
            "provisional": not t["status"].startswith("CLOSED")
                           and t["status"] != "EXPIRED_NO_FILL",
            "stale_open": is_stale_open(t["status"],
                                        round((now_ms - sig_ms) / 3600000, 2)),
        })
    closed = [r for r in rows if r["cf_status"].startswith("CLOSED")]
    ep_closed = [r for r in closed if r["episode_first"]]
    agg = {
        "wait_signals": len(rows) + len(invalid),
        "gate_blocked_waits": len(rows),
        "invalid_degraded_waits": len(invalid),
        "episodes": (max(r["episode"] for r in rows) + 1) if rows else 0,
        "cf_closed": len(closed),
        "cf_sum_r_per_signal": round(sum(r["cf_r_multiple"] or 0 for r in closed), 4),
        "cf_sum_r_per_episode_first": round(
            sum(r["cf_r_multiple"] or 0 for r in ep_closed), 4),
        "cf_wins": sum(1 for r in closed if (r["cf_r_multiple"] or 0) > 0),
        "cf_stale_open": sum(1 for r in rows if r["stale_open"]),
    }
    out = {"generated_utc": datetime.now(timezone.utc).isoformat(),
           "paper_unproven": True, "aggregate": agg, "waits": rows,
           "unparsable_lines": bad,
           "invalid_rows": [{"ts_utc": w.get("ts_utc"),
                             "symbol": w.get("symbol"),
                             "key_reason": w.get("key_reason")}
                            for w in invalid]}
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    lines = ["# سجل مضاد للواقع لإشارات WAIT المحجوبة ببوابة التوقيت (ورقي / غير مثبت)",
             f"- توليد: {out['generated_utc']} | إشارات WAIT: {agg['wait_signals']} "
             f"(محجوبة فعلًا {agg['gate_blocked_waits']} في {agg['episodes']} حلقة، "
             f"ومتدهورة/امتناع {agg['invalid_degraded_waits']} مش حلقات ولا دليل)",
             f"- لو اتاخدت: مقفولة {agg['cf_closed']}، مجموع R لكل إشارة "
             f"{agg['cf_sum_r_per_signal']:+.3f}، ولكل حلقة (أول إشارة فقط) "
             f"{agg['cf_sum_r_per_episode_first']:+.3f} — الإشارات المترابطة مش أدلة مستقلة"]
    for r in rows:
        lines.append(
            f"- {r['ts_utc']} {r['symbol']} {r['direction']} | خلوص البيفوت "
            f"{r['pivot_clearance_atr']} ATR | حلقة {r['episode']}"
            f"{' (الأولى)' if r['episode_first'] else ''} | مضاد: {r['cf_status']} "
            f"R={r['cf_r_multiple']}" + (" [مؤقت]" if r["provisional"] else "")
            + (" [مفتوحة قديمة >24h]" if r["stale_open"] else ""))
    lines.append("- قياس فقط بسعر البوابة، لا يغيّر عتبة ولا إشارة. أي تغيير عتبة = فرضية K جديدة. "
                 "Stage B لم تُجتز، ورقي فقط.")
    OUT_AR.write_text("\n".join(lines) + "\n")
    print(json.dumps(out, ensure_ascii=False))
    return 0


def selftest():
    base = {"direction": "LONG", "entry_zone": [1.0, 1.1], "stop": 0.9}
    cases = [
        (is_gate_blocked_wait(base), True),
        (is_gate_blocked_wait({**base, "direction": "short"}), True),
        (is_gate_blocked_wait({**base, "direction": None}), False),
        (is_gate_blocked_wait({**base, "entry_zone": None}), False),
        (is_gate_blocked_wait({**base, "stop": None}), False),
        (is_gate_blocked_wait({**base, "degraded": True}), False),
        (is_gate_blocked_wait({"direction": None, "entry_zone": None,
                               "stop": None, "degraded": True}), False),
    ]
    waits = [{"ts_utc": "2026-12-21T10:00:00Z", "symbol": "ETHUSDT",
              "direction": "SHORT"},
             {"ts_utc": "2026-12-21T11:00:00Z", "symbol": "ETHUSDT",
              "direction": "SHORT"},
             {"ts_utc": "2026-12-21T20:00:00Z", "symbol": "BTCUSDT",
              "direction": "LONG"}]
    assign_episodes(waits)
    cases.append(([w["_episode"] for w in waits] == [0, 0, 1], True))
    _r, _b = parse_signals('{"a": 1}\n\nnot json\n{"b": 2}\n{"c":')
    cases.append((_r == [{"a": 1}, {"b": 2}] and _b == 2, True))
    ok = all(got == want for got, want in cases)
    print(f"SELFTEST wait_counterfactual {sum(g == w for g, w in cases)}"
          f"/{len(cases)} {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
