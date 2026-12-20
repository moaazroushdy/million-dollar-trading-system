#!/usr/bin/env python3
"""PDCA DO: fresh OKX bundles -> MaFin signal BTC/ETH -> journal (+shot only on GO)."""
import asyncio, json, os, re, shutil, subprocess, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
AUD = Path("/home/hatch/workspace/ai-forecast-audit")
J = Path("/home/hatch/workspace/million-dollar-system/journal")
J.mkdir(parents=True, exist_ok=True); (J / "shots").mkdir(exist_ok=True)
sys.path.insert(0, str(AUD / "repo"))
CAVEATS = ("OKX public (Binance geo-blocked 451); funding present; "
           "OI/long-short/taker/orderbook/liquidations empty (degraded derivatives); "
           "taker ratio neutral 0.5; basis synthetic zero")

def align_wait_seconds(now_epoch, period=900, max_wait=240, settle=15):
    """Seconds to sleep so the bundle build starts just after a 15m close.

    Cycle 33: dispatch lands ~1m BEFORE the boundary and the bundle
    builder drops the forming candle at fetch time, so every verdict
    was for the candle that closed 15m earlier (post-cycle-32 lag
    15.04-16.08m on 14/14 rows) — systematically one candle stale.
    Waiting until boundary+settle puts the just-closed candle in the
    bundle. Dispatched earlier than max_wait before a boundary, or
    after one, proceed immediately; cycle-32 catch-up covers skips.
    """
    to_boundary = period - (now_epoch % period)
    if to_boundary <= max_wait:
        return to_boundary + settle
    return 0.0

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

def pending_slots(candles, sym, cap=4):
    """Unjournaled closed-candle slots among the bundle's last `cap` candles.

    Cycle 32 root cause: bundles are built BTC-then-ETH sequentially and
    drop the forming candle at fetch time, so a build straddling a 15m
    boundary gives the two symbols different last candles, and any slot
    the bundle jumps over was permanently skipped (only the last candle
    was ever processed). Processing every unjournaled slot in the last
    `cap` candles (oldest first, end_time pinned per slot) closes that
    hole; slots older than the cap stay missing and visible in the
    journal-integrity audit instead of being silently rewritten.
    """
    times = sorted({int(c["time"]) for c in candles})[-cap:]
    return [t for t in times if not already(sym, t)]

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
    if os.environ.get("PDCA_NO_ALIGN") == "1":
        print("ALIGN disabled via PDCA_NO_ALIGN=1")
    else:
        wait = align_wait_seconds(time.time())
        print(f"ALIGN wait_s={wait:.1f} (boundary+15s settle, max_wait=240s)")
        if wait > 0:
            await asyncio.sleep(wait)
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
        bundle_p = AUD / "repo/data" / f"{sym}-15m-market-bundle.json"
        try:
            bundle = json.loads(bundle_p.read_text())
        except Exception as e:
            err = f"{type(e).__name__}: {e}"[:500]
            traceback.print_exc()
            journal({"ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                     "symbol": sym, "verdict": "FAILURE", "error": err, "data_caveats": CAVEATS})
            print(sym, "FAILURE bundle load", err); continue
        bundle_last_ms = int(bundle["candles"][-1]["time"])
        slots = pending_slots(bundle["candles"], sym, cap=4)
        if not slots:
            print(sym, "no pending slots in last 4 candles; skip"); continue
        if len(slots) > 1:
            print(sym, "CATCHUP pending slots", slots)
        for candle_ms in slots:
            try:
                backfilled = candle_ms != bundle_last_ms
                sliced = dict(bundle)
                sliced["candles"] = [x for x in bundle["candles"] if int(x["time"]) <= candle_ms]
                last = sliced["candles"][-1]
                close_dt = datetime.fromtimestamp((candle_ms+900000)/1000, timezone.utc)
                slot_stamp = stamp if not backfilled and len(slots) == 1 else f"{stamp}-{close_dt:%H%M}"
                # Engine slices bundle to <= end_time (orchestrator.py:287),
                # so a catch-up verdict uses no candle after its slot.
                r = await execute_full_analysis(sym, "15m", days=31, end_time=candle_ms)
                c = r.get("consensus") or {}
                sig_p = J / f"signal_{sym}_{slot_stamp}.json"
                sig_p.write_text(json.dumps({"consensus": c, "watch": r.get("watch")}, default=str, indent=2))
                copies = {}
                for kind, srcp in [("jayce", AUD / f"repo/data/{sym}-15m-jayce_structure_pro.report.json"),
                                  ("gemini", AUD / f"repo/data/{sym}-15m-gemini_regime.report.json")]:
                    dst = J / f"{kind}_{sym}_{slot_stamp}.json"
                    if srcp.exists(): shutil.copy2(srcp, dst); copies[kind] = dst
                verdict = c.get("verdict") or "WAIT"
                entry = c.get("entry") or c.get("entry_low")
                now = datetime.now(timezone.utc)
                row = {
                    "ts_utc": now.isoformat().replace("+00:00","Z"),
                    "candle_open_ms": candle_ms,
                    "candle_close_utc": close_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "symbol": sym,
                    "price": last["close"] if backfilled else (c.get("spot_price") or last["close"]),
                    "regime": c.get("regime_bucket") or c.get("regime"),
                    "verdict": verdict, "direction": c.get("direction"),
                    "entry": entry, "entry_zone": c.get("entry_zone"),
                    "stop": c.get("stop_loss_price") or c.get("stop_loss") or c.get("sl"),
                    "target_tp1": c.get("tp1_price") or c.get("tp1"),
                    "target_tp2": c.get("tp2_price") or c.get("tp2"),
                    "rr_tp2": c.get("rr_tp2"), "key_reason": c.get("key_reason"),
                    "signal_file": str(sig_p), "data_caveats": CAVEATS,
                    "backfilled": backfilled,
                    "registration_lag_min": round((now - close_dt).total_seconds() / 60, 2),
                }
                row.update(timing_fields(sliced, c, last))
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
                if verdict in ("GO", "TACTICAL GO") and backfilled:
                    # Bundle on disk contains candles after this slot; a
                    # screenshot would show future price action as if live.
                    row["screenshot"] = None
                    row["screenshot_error"] = "skipped: backfilled slot"
                    print(sym, "SHOT skipped backfilled GO", row["candle_close_utc"])
                elif verdict in ("GO", "TACTICAL GO"):
                    shot = J / "shots" / f"{sym}_{slot_stamp}.png"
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
                         "symbol": sym, "verdict": "FAILURE", "error": err,
                         "candle_open_ms": candle_ms,
                         "candle_close_utc": datetime.fromtimestamp((candle_ms+900000)/1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                         "data_caveats": CAVEATS})
                print(sym, "FAILURE", candle_ms, err)

# v17 PRIMARY Stage B (owner decision cycle 35): run FIRST in every 15m
# DO run. Cycle 37 found this was documented but never wired — v17 only
# ran in hourly PDCA cycles, so entry/exit alerts lagged up to ~1h after
# a 4H close. Align to the boundary first (same wait main() applies, so
# v17 sees the just-closed 4H bar; main()'s own align then computes ~0).
# Failure prints V17_FAILURE and never blocks the 15m engine.
try:
    if os.environ.get("PDCA_NO_ALIGN") != "1":
        _wait = align_wait_seconds(time.time())
        if _wait:
            print(f"ALIGN_WAIT {_wait:.1f}s (v17+engine)", flush=True)
            time.sleep(_wait)
    _v = subprocess.run([sys.executable, str(J / "turtle_v17_paper.py")],
                        capture_output=True, text=True, timeout=300)
    print(_v.stdout.strip(), flush=True)
    if _v.returncode != 0:
        print("V17_FAILURE", (_v.stderr or "")[-500:], flush=True)
except Exception as _e:
    print("V17_FAILURE", type(_e).__name__, _e, flush=True)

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
# K40 bull-cell ledger (cycle 45, MaFin original): read-only cell scoring
# per plan/MAFIN_K40_FROZEN_SPEC.md; failure never blocks the engine.
try:
    k = subprocess.run([sys.executable, str(J / "k40_bull_cell.py")],
                       capture_output=True, text=True, timeout=300)
    print(k.stdout.strip())
    if k.returncode != 0:
        print("K40_LEDGER_FAILURE", (k.stderr or "")[-500:])
except Exception as e:
    print("K40_LEDGER_FAILURE", type(e).__name__, e)
