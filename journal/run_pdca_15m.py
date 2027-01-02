#!/usr/bin/env python3
"""PDCA DO: fresh OKX bundles -> MaFin signal BTC/ETH -> journal (+shot only on GO)."""
import asyncio, fcntl, json, multiprocessing, os, re, shutil, signal, subprocess, sys, time, traceback, urllib.request
from concurrent.futures import ThreadPoolExecutor
# BLAS thread cap (2026-12-21 Claud timeout repair, measured): each engine
# subprocess spawned ~10 BLAS threads; 2 symbols x 3 engines = ~60 threads
# thrashing a 1.5-CPU cell. Claud alone, default threads: killed at 694s
# wall / 440 CPU-s unfinished. Same bundle, threads=1: finished 137s wall /
# 28 CPU-s under load ~3-6. Cap BEFORE numpy loads anywhere; inherited by
# every engine subprocess. Math unchanged (same paths/seed/gates).
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
from datetime import datetime, timezone
from pathlib import Path
AUD = Path("/home/hatch/workspace/ai-forecast-audit")
J = Path("/home/hatch/workspace/million-dollar-system/journal")
J.mkdir(parents=True, exist_ok=True); (J / "shots").mkdir(exist_ok=True)
sys.path.insert(0, str(AUD / "repo"))
RUN_START = time.time()
SOFT_DEADLINE_S = float(os.environ.get("PDCA_SOFT_DEADLINE_S", "600"))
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

def _atomic_write(path, text):
    # Cycle 171: kill mid-write must not truncate bundle/signal files.
    # Pid-unique tmp: parallel per-symbol processes never share a tmp.
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    tmp.write_text(text)
    os.replace(tmp, path)

def journal(row):
    with open(J / "signals.jsonl", "a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

_journal_bad_alerted = False

def _signals_rows():
    """(rows, bad): parsable dict rows + counted unparsable/non-dict lines.

    Cycle 176: already() was the last silent-skip signals reader — a
    truncated line that WAS a slot's verdict made dedup return False
    (duplicate re-journal), and a non-dict line crashed the DO run on
    r.get(). Count bad lines and ALERT once per process, same counted
    degradation as every CHECK reader + equity ledger (cycles 172-175).
    """
    global _journal_bad_alerted
    p = J / "signals.jsonl"
    if not p.exists(): return [], 0
    rows, bad = [], 0
    for line in p.read_text().splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            bad += 1
            continue
        if not isinstance(r, dict):
            bad += 1
            continue
        rows.append(r)
    if bad and not _journal_bad_alerted:
        _journal_bad_alerted = True
        print(f"ALERT signals.jsonl unparsable_lines={bad} "
              f"(dedup guard degraded, cycle 176)", flush=True)
    return rows, bad

def already(sym, candle_ms):
    rows, _bad = _signals_rows()
    for r in rows:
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


def run_equity(tag):
    """Equity tracker must never be skipped by an engine timeout (2026-12-21
    repair): run FIRST at start and again in finally after the engine."""
    t0 = time.time()
    try:
        e = subprocess.run([sys.executable, str(J / "equity_tracker.py")],
                           capture_output=True, text=True, timeout=180)
        print(f"EQUITY[{tag}] {time.time()-t0:.1f}s", e.stdout.strip(), flush=True)
        if e.returncode != 0:
            print("EQUITY_TRACKER_FAILURE", (e.stderr or "")[-500:], flush=True)
    except Exception as e:
        print("EQUITY_TRACKER_FAILURE", type(e).__name__, e, flush=True)

def _okx_get(path, attempts=5):
    """Cycle 159: OKX throttles this IP intermittently (403/RemoteDisconnected
    on ~3/4 probes, not a hard block); one failed page killed the whole
    bundle. Retry with backoff 2/4/8/16s; raise only after last attempt."""
    last = None
    for i in range(attempts):
        try:
            req = urllib.request.Request("https://www.okx.com" + path,
                                         headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:
            last = e
            if i + 1 < attempts:
                time.sleep(2 ** (i + 1))
    raise last

def _candle_row(x, swap):
    vol = float(x[6]) if swap else float(x[5])
    return {"time": int(x[0]), "open": float(x[1]), "high": float(x[2]),
            "low": float(x[3]), "close": float(x[4]), "volume": vol,
            "quote_volume": float(x[7]) if len(x) > 7 else 0,
            "number_of_trades": 0, "taker_buy_base_volume": vol / 2,
            "taker_buy_quote_volume": 0, "taker_buy_ratio": 0.5,
            "delta_base": 0.0, "cumulative_delta": 0.0}

def _merge_candles(old, new, days=31):
    """Cache reuse (2026-12-21 repair): merge fresh page(s) into cached
    bundle candles instead of refetching 31d x 4 series (~40 requests)
    every 15m. Dedupe by time, fresh wins, drop forming, trim to window."""
    by_t = {int(c["time"]): c for c in old}
    for c in new:
        by_t[int(c["time"])] = c
    now = int(time.time() * 1000)
    start = now - days * 86400000
    return [by_t[t] for t in sorted(by_t) if start <= t and t + 900000 <= now]

def _gap_ranges(candles, step_ms=900000):
    """Interior missing-candle ranges [(last_before, first_after), ...]
    in a time-sorted 15m series (cycle 169: bundle cache heal)."""
    ts = [int(c["time"]) for c in candles]
    return [(a, b) for a, b in zip(ts, ts[1:]) if b - a > step_ms]

def build_bundle(sym):
    """Incremental OKX bundle for one symbol; full 31d fetch only when
    cache missing/stale (>2d gap) or PDCA_FULL_BUNDLE=1."""
    swap = sym.replace("USDT", "-USDT-SWAP"); spot = sym.replace("USDT", "-USDT")
    p = AUD / "repo/data" / f"{sym}-15m-market-bundle.json"
    cached = None
    if p.exists() and os.environ.get("PDCA_FULL_BUNDLE") != "1":
        try: cached = json.loads(p.read_text())
        except Exception: cached = None
    def fetch(inst, full):
        rows, after = {}, int(time.time() * 1000)
        start = after - 31 * 86400000
        while True:
            d = _okx_get(f"/api/v5/market/history-candles?instId={inst}&bar=15m&after={after}&limit=300")["data"]
            if not d: break
            for x in d: rows[int(x[0])] = _candle_row(x, inst.endswith("SWAP"))
            after = min(int(x[0]) for x in d)
            if not full or len(d) < 300 or after <= start: break
        return list(rows.values())
    last_cached = int(cached["candles"][-1]["time"]) if cached and cached.get("candles") else 0
    full = not cached or (time.time() * 1000 - last_cached) > 2 * 86400000
    def heal(inst, series):
        # Cycle 169: incremental merge only refreshes the latest page, so
        # an interior hole older than that would persist up to 31d and
        # feed the engine a discontinuous series. Fetch targeted pages
        # (OKX after is exclusive: after=first_after returns the missing
        # candles before it), bounded to 4 fetches per series per run.
        for _ in range(4):
            gaps = _gap_ranges(series)
            if not gaps:
                return series
            a, b = gaps[0]
            d = _okx_get(f"/api/v5/market/history-candles?instId={inst}"
                         f"&bar=15m&after={b}&limit=300")["data"]
            healed = _merge_candles(series, [_candle_row(
                x, inst.endswith("SWAP")) for x in d])
            print(f"BUNDLE_GAP_HEAL {inst} gap {a}->{b} "
                  f"rows {len(series)}->{len(healed)}", flush=True)
            if len(healed) == len(series):
                return healed  # genuinely absent on OKX; bounded, declared
            series = healed
        return series
    fut = heal(swap, _merge_candles([] if full else cached["candles"], fetch(swap, full)))
    spt = heal(spot, _merge_candles([] if full else cached.get("spot_candles", []), fetch(spot, full)))
    fh = _okx_get(f"/api/v5/public/funding-rate-history?instId={swap}&limit=100")["data"]
    funding = [{"time": int(x["fundingTime"]), "funding_rate": float(x["fundingRate"]),
                "mark_price": 0} for x in fh]
    basis = [{"time": c["time"], "spot_price": c["close"], "futures_price": c["close"],
              "basis_usd": 0.0, "basis_rate": 0.0} for c in fut]
    bundle = {"metadata": {"symbol": sym, "exchange": "OKX (Binance geo-blocked on this VM)",
              "market": "USDT_PERPETUAL", "primary_timeframe": "15m", "timezone": "UTC",
              "generated_at": int(time.time() * 1000), "history_days": 31},
              "candles": fut, "spot_candles": spt, "funding": funding,
              "open_interest": [], "long_short_ratios": [], "taker_flow": [],
              "basis": basis, "order_book": [], "liquidations": []}
    p.parent.mkdir(parents=True, exist_ok=True); _atomic_write(p, json.dumps(bundle))
    return sym, len(fut), fut[-1]["time"], "full" if full else "incremental"

async def main(symbols=("BTCUSDT", "ETHUSDT")):
    from backend.services.orchestrator import execute_full_analysis
    if os.environ.get("PDCA_NO_ALIGN") == "1":
        print("ALIGN disabled via PDCA_NO_ALIGN=1")
    else:
        wait = align_wait_seconds(time.time())
        print(f"ALIGN wait_s={wait:.1f} (boundary+15s settle, max_wait=240s)")
        if wait > 0:
            await asyncio.sleep(wait)
    try:
        _t0 = time.time()
        with ThreadPoolExecutor(max_workers=1) as ex:  # cycle 159: serial, halve OKX burst
            for sym, n, last_ms, mode in ex.map(build_bundle, list(symbols)):
                print(sym, "bundle", mode, "candles", n, "last", last_ms, flush=True)
        print(f"TIMING bundle_s={time.time()-_t0:.1f}", flush=True)
    except Exception as e:
        err = f"{type(e).__name__}: {e} {getattr(e,'stderr','') or ''}"[:500]
        journal({"ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                 "symbol": "BTCUSDT+ETHUSDT", "verdict": "FAILURE", "error": err,
                 "data_caveats": CAVEATS})
        print("FAILURE build_bundle:", err); return
    stamp = time.strftime("%Y%m%d-%H%M", time.gmtime())
    for sym in symbols:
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
        for candle_ms in sorted(slots, reverse=True):
            if candle_ms != bundle_last_ms and time.time() - RUN_START > SOFT_DEADLINE_S:
                print(sym, "CATCHUP_DEFERRED", candle_ms,
                      f"elapsed={time.time()-RUN_START:.0f}s>{SOFT_DEADLINE_S:.0f}s", flush=True)
                continue
            _slot_t0 = time.time()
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
                _atomic_write(sig_p, json.dumps({"consensus": c, "watch": r.get("watch")}, default=str, indent=2))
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
                print(f"TIMING {sym} slot_s={time.time()-_slot_t0:.1f} backfilled={backfilled}", flush=True)
            except Exception as e:
                err = f"{type(e).__name__}: {e}"[:500]
                traceback.print_exc()
                journal({"ts_utc": datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                         "symbol": sym, "verdict": "FAILURE", "error": err,
                         "candle_open_ms": candle_ms,
                         "candle_close_utc": datetime.fromtimestamp((candle_ms+900000)/1000, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                         "data_caveats": CAVEATS})
                print(sym, "FAILURE", candle_ms, err)

def degraded_row(sym, candle_ms, bundle_last_ms, price, reason):
    """Honest abstention when the engine exceeds the internal deadline:
    verdict WAIT, no direction/entry fabricated, clearly labelled."""
    close_dt = datetime.fromtimestamp((candle_ms + 900000) / 1000, timezone.utc)
    now = datetime.now(timezone.utc)
    return {
        "ts_utc": now.isoformat().replace("+00:00", "Z"),
        "candle_open_ms": candle_ms,
        "candle_close_utc": close_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "symbol": sym, "price": price, "regime": None,
        "verdict": "WAIT", "direction": None, "entry": None,
        "entry_zone": None, "stop": None, "target_tp1": None,
        "target_tp2": None, "rr_tp2": None,
        "key_reason": f"DEGRADED_ENGINE_TIMEOUT {reason}; abstain, no signal fabricated",
        "degraded": True, "degraded_reason": reason,
        "signal_file": None, "data_caveats": CAVEATS,
        "backfilled": candle_ms != bundle_last_ms,
        "registration_lag_min": round((now - close_dt).total_seconds() / 60, 2),
        "atr14_15m": None, "pivot_price": None, "pivot_source": None,
        "pivot_clearance_atr": None, "stop_atr": None, "timing_flags": [],
        "entry_delay_bars": None, "mae_r": None, "mfe_r": None,
        "bars_to_exit": None, "exit_reason": None,
        "stop_first_then_target": None,
    }

def journal_degraded_pending(sym, reason):
    """After a deadline kill, label every still-unjournaled slot in the
    bundle's last 4 candles as degraded WAIT (never rewrite a row)."""
    p = AUD / "repo/data" / f"{sym}-15m-market-bundle.json"
    try:
        bundle = json.loads(p.read_text())
        candles = bundle["candles"]
    except Exception as e:
        print(sym, "DEGRADED no bundle to label slots:", e, flush=True)
        return 0
    last_ms = int(candles[-1]["time"])
    by_t = {int(c["time"]): c for c in candles}
    n = 0
    for candle_ms in pending_slots(candles, sym, cap=4):
        row = degraded_row(sym, candle_ms, last_ms,
                           by_t[candle_ms]["close"], reason)
        journal(row); n += 1
        print(json.dumps(row, ensure_ascii=False), flush=True)
    return n

def _run_symbol(sym):
    os.setsid()  # own process group: deadline kill reaches engine children
    asyncio.run(main((sym,)))
    return sym

def _journal_rows(sym):
    p = J / "signals.jsonl"
    if not p.exists(): return 0
    return sum(1 for line in p.read_text().splitlines()
               if f'"symbol": "{sym}"' in line)

def run_symbols_parallel(symbols, deadline_s):
    """Parallel symbols, progress-aware deadline: kill only on STALL (no
    new journal row for PDCA_ENGINE_STALL_S, default 420s) or total cap
    PDCA_ENGINE_DEADLINE_S (default 1200s) — slow-but-progressing catch-up
    (measured ~150s/slot-round under load 7.8) is never killed. A killed
    engine's slots are journalled degraded WAIT, not FAILURE/dead run."""
    stall_s = float(os.environ.get("PDCA_ENGINE_STALL_S", "420"))
    procs = {}
    for sym in symbols:
        p = multiprocessing.Process(target=_run_symbol, args=(sym,))
        p.start(); procs[sym] = p
    t0 = time.time()
    for sym, p in procs.items():
        rows, last_progress = _journal_rows(sym), time.time()
        while p.is_alive():
            p.join(15)
            now = time.time()
            r = _journal_rows(sym)
            if r > rows:
                rows, last_progress = r, now
            if now - last_progress > stall_s or now - t0 > deadline_s:
                break
        if p.is_alive():
            print(sym, f"ENGINE_DEADLINE_KILL after {time.time()-t0:.0f}s "
                       f"(stall {stall_s:.0f}s / cap {deadline_s:.0f}s)",
                  flush=True)
            try: os.killpg(p.pid, signal.SIGTERM)
            except Exception: p.terminate()
            p.join(10)
            if p.is_alive():
                try: os.killpg(p.pid, signal.SIGKILL)
                except Exception: p.kill()
                p.join(10)
            n = journal_degraded_pending(
                sym, f"engine stall/cap exceeded (stall {stall_s:.0f}s, "
                     f"cap {deadline_s:.0f}s)")
            print(sym, "DEGRADED slots journalled", n, flush=True)
        print("SYMBOL_DONE", sym, "exit", p.exitcode,
              f"elapsed={time.time()-t0:.0f}s", flush=True)

if __name__ == "__main__" and "--selftest" in sys.argv:
    assert align_wait_seconds(900 - 60) == 75
    assert align_wait_seconds(100) == 0.0
    _m = _merge_candles([{"time": 1797000000000, "close": 1}],
                        [{"time": 1797000000000, "close": 2}])
    assert len(_m) == 1 and _m[0]["close"] == 2, _m
    _t0 = 1797000000000
    assert _gap_ranges([{"time": _t0}, {"time": _t0 + 900000}]) == []
    assert _gap_ranges([{"time": _t0}, {"time": _t0 + 2700000}]) == \
        [(_t0, _t0 + 2700000)]
    assert _gap_ranges([{"time": _t0}, {"time": _t0 + 1800000},
                        {"time": _t0 + 2700000},
                        {"time": _t0 + 4500000}]) == \
        [(_t0, _t0 + 1800000), (_t0 + 2700000, _t0 + 4500000)]
    assert os.environ["OMP_NUM_THREADS"] == "1"
    _r = degraded_row("BTCUSDT", 1797865200000, 1797865200000, 45000.0, "test")
    assert _r["verdict"] == "WAIT" and _r["degraded"] is True
    assert _r["direction"] is None and _r["entry"] is None
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _td:
        _ap = Path(_td) / "x.json"
        _atomic_write(_ap, '{"a": 1}')
        assert _ap.read_text() == '{"a": 1}'
        _atomic_write(_ap, '{"a": 2}')
        assert _ap.read_text() == '{"a": 2}'
        assert list(Path(_td).glob("*.tmp*")) == []
        # Cycle 176: dedup guard counted skip (truncated/junk/non-dict).
        _old_j = J
        try:
            J = Path(_td)
            assert _signals_rows() == ([], 0)  # missing file
            (J / "signals.jsonl").write_text("\n".join([
                json.dumps({"symbol": "BTCUSDT", "candle_open_ms": 111,
                            "verdict": "STAND ASIDE"}),
                json.dumps({"symbol": "ETHUSDT", "candle_open_ms": 222,
                            "verdict": "FAILURE"}),
                '{"symbol": "BTCUSDT", "candle_open_ms": 333, "verd',
                "not json at all",
                "[1, 2, 3]",
                "",
            ]) + "\n")
            _rows, _bad = _signals_rows()
            assert len(_rows) == 2 and _bad == 3, (_rows, _bad)
            assert already("BTCUSDT", 111) is True
            assert already("ETHUSDT", 222) is False  # FAILURE never dedups
            assert already("BTCUSDT", 333) is False  # truncated = not counted
        finally:
            J = _old_j
    print("SELFTEST PASS align/merge/threadcap/degraded/atomic/dedup")
    sys.exit(0)

if __name__ == "__main__":
    # Skip-if-in-flight (2026-12-21 repair): overlapping cron dispatches
    # used to stack full engines and push each other past the 900s
    # deadline. flock is released by the OS if a run is killed.
    _lock_f = open(J / ".run_pdca_15m.lock", "w")
    try:
        fcntl.flock(_lock_f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("SKIP_IN_FLIGHT another run holds the lock", flush=True)
        run_equity("skip-in-flight")
        sys.exit(0)
    run_equity("first")  # closes never wait on the engine again
    try:
        # v17 PRIMARY Stage B (owner decision cycle 35), failure-isolated.
        try:
            if os.environ.get("PDCA_NO_ALIGN") != "1":
                _wait = align_wait_seconds(time.time())
                if _wait:
                    print(f"ALIGN_WAIT {_wait:.1f}s (v17+engine)", flush=True)
                    time.sleep(_wait)
            _t0 = time.time()
            _v = subprocess.run([sys.executable, str(J / "turtle_v17_paper.py")],
                                capture_output=True, text=True, timeout=180)
            print(_v.stdout.strip(), flush=True)
            print(f"TIMING v17_s={time.time()-_t0:.1f}", flush=True)
            if _v.returncode != 0:
                print("V17_FAILURE", (_v.stderr or "")[-500:], flush=True)
        except Exception as _e:
            print("V17_FAILURE", type(_e).__name__, _e, flush=True)
        # Parallel BTC/ETH (2026-12-21 repair): separate processes, since
        # orchestrator _ANALYSIS_LOCK serializes in-process and each
        # symbol's bundle/report files are per-symbol. PDCA_SEQUENTIAL=1
        # restores the old path. Journal appends are single-line O_APPEND.
        if os.environ.get("PDCA_SEQUENTIAL") == "1":
            asyncio.run(main())
        else:
            run_symbols_parallel(
                ["BTCUSDT", "ETHUSDT"],
                float(os.environ.get("PDCA_ENGINE_DEADLINE_S", "1200")))
    finally:
        run_equity("finally")
        try:
            k = subprocess.run([sys.executable, str(J / "k40_bull_cell.py")],
                               capture_output=True, text=True, timeout=180)
            print(k.stdout.strip(), flush=True)
            if k.returncode != 0:
                print("K40_LEDGER_FAILURE", (k.stderr or "")[-500:], flush=True)
        except Exception as e:
            print("K40_LEDGER_FAILURE", type(e).__name__, e, flush=True)
        print(f"TIMING total_s={time.time()-RUN_START:.1f}", flush=True)
