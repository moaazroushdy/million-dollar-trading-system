#!/usr/bin/env python3
"""Timing-outcome measurement for closed paper GO trades (PDCA cycle 29).

Timing is metric #1 (owner 2026-12-18), but mae_r/mfe_r/bars_to_exit/
exit_reason/stop_first_then_target were written null at signal time and
never filled. This read-only tool measures them for every CLOSED trade in
equity_100.json from OKX 1m candles over [fill, fill+24h] (96x15m horizon,
same as plan/entry_timing_sim.py). Definitions frozen in
plan/PDCA_CYCLE29_PREFLIGHT.md. Paper/unproven; changes no signal, no gate.
Outputs journal/TIMING_OUTCOMES.json + journal/TIMING_OUTCOMES_AR.md.
"""
import json, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

J = Path("/home/hatch/workspace/million-dollar-system/journal")
sys.path.insert(0, str(J))
from equity_tracker import fetch_1m  # cycle 167: shared disk-cached fetch
EQUITY = J / "equity_100.json"
OUT_JSON = J / "TIMING_OUTCOMES.json"
OUT_AR = J / "TIMING_OUTCOMES_AR.md"
INST = {"BTCUSDT": "BTC-USDT-SWAP", "ETHUSDT": "ETH-USDT-SWAP"}
HORIZON_MS = 24 * 3600_000


def _ms(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp() * 1000)


def measure(trade, candles):
    """candles: sorted [ts,o,h,l,c] 1m covering [fill, fill+24h]. Pure function."""
    sign = 1 if trade["direction"] == "LONG" else -1
    entry, stop = trade["entry"], trade["stop"]
    tp1, tp2 = trade.get("tp1"), trade.get("tp2")
    R = abs(entry - stop)
    fill_ms, exit_ms = _ms(trade["fill_ts_utc"]), _ms(trade["exit_ts_utc"])
    sig_ms = _ms(trade["signal_ts_utc"])
    held = [c for c in candles if fill_ms <= c[0] <= exit_ms]
    mae = mfe = 0.0
    for ts, o, h, l, c in held:
        adverse = sign * (entry - l) / R if sign > 0 else sign * (entry - h) / R
        favor = sign * (h - entry) / R if sign > 0 else sign * (l - entry) / R
        mae, mfe = max(mae, adverse), max(mfe, favor)

    def first_touch(level, after_ms):
        if not level:
            return None
        for ts, o, h, l, c in candles:
            if ts <= after_ms:
                continue
            if (h >= level) if sign > 0 else (l <= level):
                return ts
        return None

    tp1_ts = first_touch(tp1, fill_ms - 1)
    stopped_first = trade["status"] == "CLOSED_STOP"
    tp1_after = first_touch(tp1, exit_ms) if stopped_first else None
    tp2_after = first_touch(tp2, exit_ms) if stopped_first else None
    return {
        "id": trade["id"], "symbol": trade["symbol"], "direction": trade["direction"],
        "status": trade["status"], "exit_reason": trade["status"],
        "r_multiple": trade.get("r_multiple"),
        "mae_r": round(mae, 4), "mfe_r": round(mfe, 4),
        "entry_delay_min": round((fill_ms - sig_ms) / 60000, 2),
        "entry_delay_bars15": round((fill_ms - sig_ms) / 900000, 3),
        "minutes_to_exit": round((exit_ms - fill_ms) / 60000, 2),
        "bars15_to_exit": round((exit_ms - fill_ms) / 900000, 3),
        "time_to_tp1_min": round((tp1_ts - fill_ms) / 60000, 2) if tp1_ts else None,
        "stop_first_then_target": bool(tp1_after),
        "stop_first_then_tp2": bool(tp2_after),
        "candles_held_1m": len(held), "candles_window_1m": len(candles),
        "window_complete": bool(candles) and candles[-1][0] >= fill_ms + HORIZON_MS - 60000,
    }


REQUIRED = ("id", "symbol", "direction", "status", "entry", "stop",
            "fill_ts_utc", "exit_ts_utc", "signal_ts_utc")


def load_closed(path):
    """Cycle 180: equity_100.json is rewritten every 15m; a kill mid-write
    (truncated JSON), non-dict root, trades-not-list, or a row missing
    fields measure() needs must degrade counted + alerted, never crash
    the CHECK step and never silently shrink the closed set.
    Returns (valid_closed, malformed, error)."""
    try:
        eq = json.loads(Path(path).read_text())
    except Exception as e:
        return [], 0, f"{type(e).__name__}: {e}"
    if not isinstance(eq, dict) or not isinstance(eq.get("trades", []), list):
        return [], 0, "equity root/trades wrong type"
    valid, malformed = [], 0
    for t in eq.get("trades", []):
        if not isinstance(t, dict) or not isinstance(t.get("status"), str):
            malformed += 1
            continue
        if not t["status"].startswith("CLOSED"):
            continue
        try:
            ok = (all(k in t for k in REQUIRED) and t["symbol"] in INST
                  and isinstance(t["entry"], (int, float))
                  and isinstance(t["stop"], (int, float))
                  and t["entry"] != t["stop"])
            if ok:
                _ms(t["fill_ts_utc"]); _ms(t["exit_ts_utc"]); _ms(t["signal_ts_utc"])
        except Exception:
            ok = False
        if ok:
            valid.append(t)
        else:
            malformed += 1
    return valid, malformed, None


def main():
    if "--selftest" in sys.argv:
        return selftest()
    closed, malformed, error = load_closed(EQUITY)
    if error or malformed:
        print(f"ALERT timing_outcomes upstream equity error={error} "
              f"malformed_trades={malformed}")
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    rows = []
    for t in closed:
        fill_ms = _ms(t["fill_ts_utc"])
        candles = fetch_1m(INST[t["symbol"]], fill_ms, min(fill_ms + HORIZON_MS, now_ms))
        rows.append(measure(t, candles))
    n = len(rows)
    agg = {
        "closed_trades": n,
        "median_mae_r": round(statistics.median(r["mae_r"] for r in rows),4) if n else None,
        "median_mfe_r": round(statistics.median(r["mfe_r"] for r in rows),4) if n else None,
        "stop_first_then_target_rate": (round(sum(r["stop_first_then_target"] for r in rows) / n, 4)
                                        if n else None),
    }
    out = {"generated_utc": datetime.now(timezone.utc).isoformat(),
           "paper_unproven": True, "horizon_h": 24, "aggregate": agg, "trades": rows,
           "malformed_trades": malformed, "upstream_equity_error": error,
           "verdict": "NO_DATA" if error else "OK"}
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    lines = ["# نتائج التوقيت للصفقات المقفولة — MAE/MFE (ورقي / غير مثبت)",
             f"- توليد: {out['generated_utc']} | صفقات مقفولة: {n} | أفق القياس 24 ساعة من الدخول"]
    for r in rows:
        lines.append(
            f"- {r['symbol']} {r['direction']} {r['status']} | R={r['r_multiple']} | "
            f"MAE {r['mae_r']}R | MFE {r['mfe_r']}R | تأخير دخول {r['entry_delay_min']}د | "
            f"خروج بعد {r['minutes_to_exit']}د | ستوب-ثم-هدف TP1: {r['stop_first_then_target']} "
            f"(TP2: {r['stop_first_then_tp2']})" + ("" if r["window_complete"] else " [نافذة 24س لم تكتمل بعد — مؤقت]"))
    lines.append("- قياس فقط، لا يغيّر إشارة ولا بوابة. Stage B لم تُجتز، ورقي فقط.")
    OUT_AR.write_text("\n".join(lines) + "\n")
    print(json.dumps(out, ensure_ascii=False))
    return 0


def selftest():
    import tempfile, os
    ok = []
    good = {"id": 1, "symbol": "BTCUSDT", "direction": "LONG",
            "status": "CLOSED_STOP", "entry": 100.0, "stop": 90.0,
            "tp1": 120.0, "tp2": 140.0, "r_multiple": -1.0,
            "fill_ts_utc": "2027-01-01T00:00:00Z",
            "exit_ts_utc": "2027-01-01T01:00:00Z",
            "signal_ts_utc": "2027-01-01T00:00:00Z"}
    cases = [
        ('{"trades": [{"status": "CLOSED_STOP"', 0, 0, True),
        ('[{"status":"CLOSED_STOP"}]', 0, 0, True),
        ('{"trades": {"a":1}}', 0, 0, True),
        (json.dumps({"trades": [{"symbol": "BTCUSDT"}]}), 0, 1, False),
        (json.dumps({"trades": [{"status": 3}]}), 0, 1, False),
        (json.dumps({"trades": ["x"]}), 0, 1, False),
        (json.dumps({"trades": [good, {"status": "OPEN"}]}), 1, 0, False),
        (json.dumps({"trades": [dict(good, entry=90.0)]}), 0, 1, False),
        (json.dumps({"trades": [dict(good, symbol="DOGEUSDT")]}), 0, 1, False),
        (json.dumps({"trades": [dict(good, fill_ts_utc="junk")]}), 0, 1, False),
    ]
    for i, (text, nv, nm, has_err) in enumerate(cases):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write(text); path = f.name
        try:
            v, m, e = load_closed(path)
        finally:
            os.unlink(path)
        ok.append((f"load_{i}", len(v) == nv and m == nm and bool(e) == has_err))
    v, m, e = load_closed("/nonexistent/equity_100.json")
    ok.append(("missing_file", v == [] and e is not None))
    # measure(): LONG entry100 stop90, candle low 95 high 110 -> mae .5 mfe 1.0
    fill = _ms(good["fill_ts_utc"])
    r = measure(good, [[fill, 100, 110, 95, 105]])
    ok.append(("measure_mae_mfe", r["mae_r"] == 0.5 and r["mfe_r"] == 1.0
               and r["stop_first_then_target"] is False))
    for name, passed in ok:
        print(f"{'PASS' if passed else 'FAIL'} {name}")
    print(f"{sum(p for _, p in ok)}/{len(ok)} PASS")
    return 0 if all(p for _, p in ok) else 1


if __name__ == "__main__":
    sys.exit(main())
