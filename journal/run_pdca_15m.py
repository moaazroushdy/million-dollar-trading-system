#!/usr/bin/env python3
"""PDCA DO: fresh OKX bundles -> MaFin signal BTC/ETH -> journal (+shot only on GO)."""
import asyncio, json, re, shutil, subprocess, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
AUD = Path("/home/hatch/workspace/ai-forecast-audit")
J = Path("/home/hatch/workspace/million-dollar-system/journal")
J.mkdir(parents=True, exist_ok=True); (J / "shots").mkdir(exist_ok=True)
sys.path.insert(0, str(AUD / "repo"))
CAVEATS = ("OKX public (Binance geo-blocked 451); funding present; "
           "OI/long-short/taker/orderbook/liquidations empty (degraded derivatives); "
           "taker ratio neutral 0.5; basis synthetic zero")

def journal(row):
    with open(J / "signals.jsonl", "a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def already(sym, candle_ms):
    p = J / "signals.jsonl"
    if not p.exists(): return False
    for line in p.read_text().splitlines():
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("symbol") == sym and r.get("candle_open_ms") == candle_ms and r.get("verdict") != "FAILURE":
            return True
    return False

def timing_fields(bundle, c, last):
    """Entry-timing-masters: ATR14(15m), Livermore pivot clearance, stop ATR."""
    candles = bundle.get("candles") or []
    trs = []
    for i in range(max(1, len(candles) - 14), len(candles)):
        cur, prev = candles[i], candles[i - 1]
        trs.append(max(cur["high"] - cur["low"],
                       abs(cur["high"] - prev["close"]),
                       abs(cur["low"] - prev["close"])))
    atr = sum(trs) / len(trs) if trs else None
    direction = (c.get("direction") or "").upper()
    nums = [float(x.replace(",", "")) for x in
            re.findall(r"[\d,]+\.\d+|[\d,]+", c.get("entry_zone") or "")]
    entry = c.get("entry") or c.get("entry_low")
    stop = c.get("stop_loss_price") or c.get("stop_loss") or c.get("sl")
    close = float(last["close"])
    pivot = clearance = stop_atr = None
    flags = []
    if atr and direction in ("LONG", "SHORT") and (nums or entry):
        # Livermore pivot as backtested (ENTRY_TIMING_PREFLIGHT): prior
        # 20-bar extreme EXCLUDING signal bar. NOT entry_zone edge: engine
        # builds zone [entry, spot], so zone edge == close, clearance == 0
        # identically and the gate could never pass (cycle 28 bug fix).
        prior = candles[-21:-1]
        if len(prior) >= 20:
            pivot = (max(x["high"] for x in prior) if direction == "LONG"
                     else min(x["low"] for x in prior))
        if pivot is not None:
            clearance = ((close - pivot) / atr if direction == "LONG"
                         else (pivot - close) / atr)
        mid = sum(nums[:2]) / 2 if len(nums) >= 2 else float(entry)
        if stop:
            stop_atr = abs(mid - float(stop)) / atr
            if stop_atr < 0.8 or stop_atr > 2.5:
                flags.append("STOP_ATR_OUTLIER")
    return {
        "atr14_15m": round(atr, 6) if atr else None,
        "pivot_price": pivot,
        "pivot_source": "prior20_excl_signal" if pivot is not None else None,
        "pivot_clearance_atr": round(clearance, 4) if clearance is not None else None,
        "stop_atr": round(stop_atr, 4) if stop_atr is not None else None,
        "timing_flags": flags,
        "entry_delay_bars": None, "mae_r": None, "mfe_r": None,
        "bars_to_exit": None, "exit_reason": None,
        "stop_first_then_target": None,
    }

async def main():
    from backend.services.orchestrator import execute_full_analysis
    try:
        out = subprocess.run([sys.executable, str(AUD / "build_bundle_okx.py")],
                             check=True, capture_output=True, text=True, timeout=600)
        print(out.stdout.strip())
    except Exception as e:
        err = f"{type(e).__name__}: {e} {getattr(e,'stderr','') or ''}"[:500]
        journal({"ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                 "symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE", "error": err,
                 "data_caveats": CAVEATS})
        print("FAILURE build_bundle:", err); return
    stamp = time.strftime("%Y%m%d-%H%M", time.gmtime())
    for sym in ["BTCUSDT", "ETHUSDT"]:
        try:
            bundle_p = AUD / "repo/data" / f"{sym}-15m-market-bundle.json"
            bundle = json.loads(bundle_p.read_text())
            last = bundle["candles"][-1]
            candle_ms = int(last["time"])
            if already(sym, candle_ms):
                print(sym, "DUPLICATE candle", candle_ms, "already journaled; skip"); continue
            r = await execute_full_analysis(sym, "15m", days=31, end_time=candle_ms)
            c = r.get("consensus") or {}
            sig_p = J / f"signal_{sym}_{stamp}.json"
            sig_p.write_text(json.dumps({"consensus": c, "watch": r.get("watch")}, default=str, indent=2))
            copies = {}
            for kind, src in [("jayce", AUD / f"repo/data/{sym}-15m-jayce_structure_pro.report.json"),
                              ("gemini", AUD / f"repo/data/{sym}-15m-gemini_regime.report.json")]:
                dst = J / f"{kind}_{sym}_{stamp}.json"
                if src.exists(): shutil.copy2(src, dst); copies[kind] = dst
            verdict = c.get("verdict") or "WAIT"
            entry = c.get("entry") or c.get("entry_low")
            row = {
                "ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                "candle_open_ms": candle_ms,
                "candle_close_utc": datetime.fromtimestamp((candle_ms+900000)/1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "symbol": sym, "price": c.get("spot_price") or last["close"],
                "regime": c.get("regime_bucket") or c.get("regime"),
                "verdict": verdict, "direction": c.get("direction"),
                "entry": entry, "entry_zone": c.get("entry_zone"),
                "stop": c.get("stop_loss_price") or c.get("stop_loss") or c.get("sl"),
                "target_tp1": c.get("tp1_price") or c.get("tp1"),
                "target_tp2": c.get("tp2_price") or c.get("tp2"),
                "rr_tp2": c.get("rr_tp2"), "key_reason": c.get("key_reason"),
                "signal_file": str(sig_p), "data_caveats": CAVEATS,
            }
            row.update(timing_fields(bundle, c, last))
            # Livermore pivot gate BEFORE any GO alert (owner 2026-12-18):
            # close must clear pivot/zone edge by >=0.25 ATR in trade direction.
            if verdict in ("GO", "TACTICAL GO"):
                clr = row["pivot_clearance_atr"]
                if clr is None or clr < 0.25:
                    row["verdict_original"] = verdict
                    row["verdict"] = verdict = "WAIT"
                    row["timing_gate"] = "TIMING_PIVOT_FAIL"
                    row["key_reason"] = (f"TIMING_PIVOT_FAIL clearance={clr} ATR "
                                         f"(need >=0.25); " + str(row.get("key_reason") or ""))
                else:
                    row["timing_gate"] = "PASS"
            if verdict in ("GO", "TACTICAL GO"):
                shot = J / "shots" / f"{sym}_{stamp}.png"
                cmd = [sys.executable, str(J / "make_screenshot.py"), sym, str(sig_p), str(bundle_p), str(shot)]
                if "jayce" in copies: cmd += ["--jayce", str(copies["jayce"])]
                if "gemini" in copies: cmd += ["--gemini", str(copies["gemini"])]
                s = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                row["screenshot"] = str(shot) if s.returncode == 0 and shot.exists() else None
                row["screenshot_error"] = None if row["screenshot"] else (s.stderr or s.stdout)[-500:]
                print(sym, "SHOT", row["screenshot"], row["screenshot_error"] or "")
            journal(row)
            print(json.dumps(row, ensure_ascii=False))
        except Exception as e:
            err = f"{type(e).__name__}: {e}"[:500]
            traceback.print_exc()
            journal({"ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                     "symbol": sym, "verdict": "FAILURE", "error": err, "data_caveats": CAVEATS})
            print(sym, "FAILURE", err)

asyncio.run(main())
# Paper $100 cumulative equity tracker: prints ALERT_EQUITY_CLOSED lines for
# newly closed GO trades (balance after trade) for alert delivery.
try:
    e = subprocess.run([sys.executable, str(J / "equity_tracker.py")],
                       capture_output=True, text=True, timeout=300)
    print(e.stdout.strip())
    if e.returncode != 0:
        print("EQUITY_TRACKER_FAILURE", (e.stderr or "")[-500:])
except Exception as e:
    print("EQUITY_TRACKER_FAILURE", type(e).__name__, e)
