#!/usr/bin/env python3
"""Paper $100 cumulative equity tracker for MaFin GO signals.

Rules (declared, frozen for this tracker):
- Start balance: $100.00 paper. PAPER / UNPROVEN, no real money.
- Risk per trade: 1% of realized balance at entry (masters rule, never >2%).
  Notional = risk_$ / |entry-stop|/entry. Leverage implied = notional/balance,
  reported per trade; if it would exceed 3x, notional is capped at 3x balance
  and actual risk $ shrinks accordingly.
- Entry fill: first 1m OKX SWAP candle after signal ts whose range intersects
  the entry zone; fill at zone midpoint (conservative). Entry valid 24h,
  else EXPIRED (no trade, $0).
- Exit: 50% at TP1, stop moves to breakeven, remaining 50% at TP2.
  If one 1m candle touches stop and a target, stop is assumed first
  (conservative). Costs: 0.07%/side of notional (fee+slippage estimate);
  funding not modeled (disclosed).
- Rebuild is deterministic/idempotent from journal/signals.jsonl.
  Newly closed trades since previous run print an Arabic ALERT line with
  balance after the trade, for PDCA alert delivery.
"""
import json, os, re, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

J = Path("/home/hatch/workspace/million-dollar-system/journal")
import sys as _sys; _sys.path.insert(0, str(J))
from candidate_funnel import poisson_rate_eta_ci  # cycle 140 clock CI
SIGNALS = J / "signals.jsonl"
STATE = J / "equity_100.json"
REPORT = J / "EQUITY_100_AR.md"
START, RISK_PCT, COST_SIDE, MAX_LEV = 100.0, 0.01, 0.0007, 3.0
INST = {"BTCUSDT": "BTC-USDT-SWAP", "ETHUSDT": "ETH-USDT-SWAP"}

def parse_signals(text):
    # Cycle 175: one truncated tail line (kill mid-append) must degrade
    # to a counted, alerted skip, never a silent ledger shrink — this is
    # the money ledger, a dropped GO line would shrink the balance with
    # no trace. Non-dict JSON counts as bad too (would crash d.get()).
    rows, bad = [], 0
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
        except Exception:
            bad += 1
            continue
        if isinstance(d, dict):
            rows.append(d)
        else:
            bad += 1
    return rows, bad

def parse_zone(sig):
    nums = [float(x.replace(",", "")) for x in re.findall(r"[\d,]+\.\d+|[\d,]+", sig.get("entry_zone") or "")]
    nums = [n for n in nums if n > 0]
    if len(nums) >= 2:
        return min(nums), max(nums)
    e = sig.get("entry")
    return (float(e), float(e)) if e else (None, None)

_FETCH_CACHE = {}  # inst -> (start_ms, end_ms, rows); widest range this process
CANDLE_CACHE = J / "candle_cache_1m.json"  # cycle 164: closed 1m rows on disk

def _now_ms():
    return int(time.time() * 1000)

def _disk_enabled():
    return os.environ.get("PDCA_NO_DISK_CACHE") != "1"

def _closed_hi_ms(now_ms=None):
    """Last 1m open whose candle is fully closed (immutable)."""
    now = _now_ms() if now_ms is None else now_ms
    return (now // 60000) * 60000 - 60000

def _atomic_write(path, text):
    """Cycle 170: tmp + replace so a kill mid-write never truncates the
    live file (same pattern as _disk_save for the candle cache)."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)

def _load_prev_state(path=None):
    """Previous equity state for closed-trade alert dedupe. Missing or
    corrupt -> {} (cycle 170): state is recomputable from signals.jsonl,
    so a truncated file must not freeze equity/alerts until manual
    repair. After corruption, closed alerts may re-fire once."""
    path = STATE if path is None else path
    try:
        d = json.loads(path.read_text())
        return d if isinstance(d, dict) else {}
    except FileNotFoundError:
        return {}
    except Exception:
        print(f"EQUITY_STATE_CORRUPT {path} -> rebuild from journal")
        return {}


def _disk_load(inst):
    """(lo, hi, rows) for inst from disk cache, or None. Corrupt = None."""
    try:
        d = json.loads(CANDLE_CACHE.read_text())
        e = d[inst]
        rows = [[int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])]
                for r in e["rows"]]
        return int(e["lo"]), int(e["hi"]), rows
    except Exception:
        return None

def _disk_save(inst, lo, hi, rows):
    """Persist closed rows only; forming candle is never cached.
    Merges with other instruments already in the file; atomic replace."""
    if not _disk_enabled():
        return
    hi_saved = min(hi, _closed_hi_ms())
    if hi_saved < lo:
        return
    kept = [r for r in rows if lo <= r[0] <= hi_saved]
    try:
        try:
            d = json.loads(CANDLE_CACHE.read_text())
            if not isinstance(d, dict):
                d = {}
        except Exception:
            d = {}
        d[inst] = {"lo": lo, "hi": hi_saved, "rows": kept}
        tmp = CANDLE_CACHE.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(d))
        tmp.replace(CANDLE_CACHE)
    except Exception:
        pass  # cache is an optimization; never break the fetch

def fetch_1m(inst, start_ms, end_ms):
    """Cached fetch_1m: subset requests slice the widest snapshot fetched
    this process; expansion refetches the union range. Closed 1m history
    is immutable, so rows returned are identical to an uncached fetch,
    while per-row callers (wait_cf/k40/k46) stop re-paging overlapping
    ranges (cycle 58). Cycle 164: closed rows also persist on disk, so
    separate CHECK processes fetch only the uncached head/tail gaps."""
    hit = _FETCH_CACHE.get(inst)
    if hit and hit[0] <= start_ms and end_ms <= hit[1]:
        return [r for r in hit[2] if start_ms <= r[0] <= end_ms]
    lo = min(start_ms, hit[0]) if hit else start_ms
    hi = max(end_ms, hit[1]) if hit else end_ms
    disk = _disk_load(inst) if _disk_enabled() else None
    if disk and not hit:
        d_lo, d_hi, d_rows = disk
        gaps = []
        if lo < d_lo:
            gaps.append((lo, d_lo - 1))
        if hi > d_hi:
            gaps.append((max(lo, d_hi + 1), hi))
        # Cycle 168: heal interior holes. A dropped aligned-end candle
        # (pre-fix _fetch_1m_raw) left missing minutes inside [lo,hi]
        # that outside-only gap logic could never recover (live BTC
        # hole 2027-01-01 02:02+02:03Z). Fetch exactly the missing
        # minute runs + an aligned-hi endpoint hole; genuinely absent
        # OKX minutes are re-probed once per process, bounded.
        present = {r[0] for r in d_rows}
        if present:
            run_start = None
            t = min(present)
            last = max(present)
            while t <= last:
                if t not in present and run_start is None:
                    run_start = t
                elif t in present and run_start is not None:
                    gaps.append((run_start, t - 60000))
                    run_start = None
                t += 60000
            if d_hi % 60000 == 0 and d_hi not in present:
                gaps.append((d_hi, d_hi))
        merged = {r[0]: r for r in d_rows}
        for g_lo, g_hi in gaps:
            for r in _fetch_1m_raw(inst, g_lo, g_hi):
                merged[r[0]] = r  # fresh rows win (forming tail)
        rows = sorted(merged.values())
        u_lo, u_hi = min(lo, d_lo), max(hi, d_hi)
        _FETCH_CACHE[inst] = (u_lo, u_hi, rows)
        _disk_save(inst, u_lo, u_hi, rows)
        return [r for r in rows if start_ms <= r[0] <= end_ms]
    rows = _fetch_1m_raw(inst, lo, hi)
    _FETCH_CACHE[inst] = (lo, hi, rows)
    _disk_save(inst, lo, hi, rows)
    return [r for r in rows if start_ms <= r[0] <= end_ms]

def _fetch_1m_raw(inst, start_ms, end_ms):
    """OKX history-candles 1m, paged backwards from end_ms. Returns sorted [ts,o,h,l,c].

    Cycle 168: OKX `after` is exclusive (records earlier than the
    timestamp), so paging must start at end_ms+1 or an exactly-aligned
    end candle is silently dropped (proven cycle 167/168)."""
    if end_ms < start_ms:
        return []
    out, after = [], end_ms + 1
    while after > start_ms:
        url = (f"https://www.okx.com/api/v5/market/history-candles?instId={inst}"
               f"&bar=1m&after={after}&limit=300")
        req = urllib.request.Request(url, headers={"User-Agent": "mafin-equity-tracker"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r).get("data") or []
        if not data:
            break
        rows = [[int(x[0]), float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in data]
        out += rows
        after = min(r[0] for r in rows)
        if len(rows) < 2:
            break
    return sorted([r for r in out if start_ms <= r[0] <= end_ms])

def simulate(sig, candles, balance):
    lo, hi = parse_zone(sig)
    direction = (sig.get("direction") or "").upper()
    stop, tp1, tp2 = sig.get("stop"), sig.get("target_tp1"), sig.get("target_tp2")
    t = {"id": f"{sig['symbol']}_{sig.get('candle_close_utc')}", "symbol": sig["symbol"],
         "direction": direction, "signal_ts_utc": sig.get("ts_utc"),
         "entry_zone": [lo, hi], "stop": stop, "tp1": tp1, "tp2": tp2,
         "status": "PENDING_ENTRY", "balance_before": round(balance, 2)}
    if not lo or not stop or direction not in ("LONG", "SHORT"):
        t["status"] = "INVALID_SIGNAL"; return t
    entry = (lo + hi) / 2
    sig_ms = int(datetime.fromisoformat(sig["ts_utc"].replace("Z", "+00:00")).timestamp() * 1000)
    fill = next((c for c in candles if c[0] >= sig_ms and c[0] <= sig_ms + 86400_000
                 and c[3] <= hi and c[2] >= lo), None)
    if not fill:
        last = candles[-1][0] if candles else sig_ms
        t["status"] = "EXPIRED_NO_FILL" if last > sig_ms + 86400_000 else "PENDING_ENTRY"
        return t
    sign = 1 if direction == "LONG" else -1
    risk_dist = abs(entry - stop)
    risk_usd = balance * RISK_PCT
    notional = risk_usd / (risk_dist / entry)
    if notional > MAX_LEV * balance:
        notional = MAX_LEV * balance
        risk_usd = notional * risk_dist / entry
    qty = notional / entry
    t.update(entry=round(entry, 4), fill_ts_utc=datetime.fromtimestamp(fill[0]/1000, timezone.utc).isoformat(),
             risk_usd=round(risk_usd, 4), notional_usd=round(notional, 2),
             leverage_x=round(notional / balance, 3), qty=qty, status="OPEN")
    remaining, pnl, cur_stop, tp1_done = 1.0, 0.0, stop, False
    for ts, o, h, l, c in candles:
        if ts < fill[0]:
            continue
        hit_stop = (l <= cur_stop) if sign > 0 else (h >= cur_stop)
        if hit_stop:  # conservative: stop before target inside same candle
            pnl += sign * (cur_stop - entry) * qty * remaining
            t.update(status="CLOSED_STOP" if not tp1_done else "CLOSED_BE_AFTER_TP1",
                     exit_ts_utc=datetime.fromtimestamp(ts/1000, timezone.utc).isoformat(),
                     exit_price=cur_stop)
            remaining = 0.0; break
        if tp1 and not tp1_done and ((h >= tp1) if sign > 0 else (l <= tp1)):
            pnl += sign * (tp1 - entry) * qty * 0.5
            remaining, tp1_done, cur_stop = 0.5, True, entry
            t["tp1_ts_utc"] = datetime.fromtimestamp(ts/1000, timezone.utc).isoformat()
            continue
        if tp2 and tp1_done and ((h >= tp2) if sign > 0 else (l <= tp2)):
            pnl += sign * (tp2 - entry) * qty * remaining
            t.update(status="CLOSED_TP2",
                     exit_ts_utc=datetime.fromtimestamp(ts/1000, timezone.utc).isoformat(),
                     exit_price=tp2)
            remaining = 0.0; break
        t["last_price"] = c
    costs = COST_SIDE * notional * (1 + (1 - remaining if remaining == 0 else 0.5 if tp1_done else 0))
    if remaining == 0:
        net = pnl - costs
        t.update(pnl_gross_usd=round(pnl, 4), costs_usd=round(costs, 4),
                 pnl_net_usd=round(net, 4),
                 r_multiple=round(net / risk_usd, 3) if risk_usd else None,
                 balance_after=round(balance + net, 2))
    else:
        last = t.get("last_price", entry)
        unreal = sign * (last - entry) * qty * remaining + (pnl if tp1_done else 0)
        t.update(unrealized_usd=round(unreal - COST_SIDE * notional, 4), last_price=last)
    return t

STAGE_B_TARGET = 200

def stage_b_clock(closed_count, span_days, last_exit_utc, last_close_utc):
    """Pure (cycle 140). Accrual clock for MaFin-original's headline
    Stage B gate (forward >=200 closed GO trades): closed per day
    over first-to-last journal candle_close span, ETA to remaining,
    Garwood exact Poisson 95% CI (candidate_funnel machinery, cycles
    136-139; same shape as K40/K46/K48 clocks). Closed 0 => ETA None
    but eta_ci95 lower bound = fastest plausible at CI upper rate;
    remaining 0 => ETA 0. Same-mix observed rate, not a forecast;
    closure lag undercounts recent supply."""
    remaining = max(STAGE_B_TARGET - closed_count, 0)
    rate = round(closed_count / span_days, 3) if span_days and span_days > 0 else None
    rate_ci, eta_ci = poisson_rate_eta_ci(closed_count, remaining, span_days)
    eta = (round(remaining * span_days / closed_count, 1)
           if closed_count and span_days and span_days > 0 else None)
    if remaining == 0:
        eta = 0.0
    since = None
    if last_exit_utc and last_close_utc:
        since = round((datetime.fromisoformat(last_close_utc.replace("Z", "+00:00"))
                       - datetime.fromisoformat(last_exit_utc.replace("Z", "+00:00"))
                       ).total_seconds() / 86400, 3)
    return {"closed": closed_count, "target": STAGE_B_TARGET,
            "span_days": round(span_days, 3) if span_days else None,
            "closed_per_day": rate, "rate_ci95_per_day": rate_ci,
            "remaining": remaining, "eta_days_est": eta,
            "eta_ci95_days": eta_ci,
            "last_closed_exit_utc": last_exit_utc,
            "days_since_last_close": since,
            "basis": "closed GO trades over first-to-last journal "
                     "candle_close span; same-mix observed rate, not "
                     "a forecast; closure lag undercounts recent supply"}

def main():
    prev = _load_prev_state()
    prev_closed = {t["id"] for t in prev.get("trades", []) if t["status"].startswith("CLOSED")}
    sigs, seen, closes = [], set(), []
    rows, bad = parse_signals(SIGNALS.read_text())
    if bad:
        print(f"ALERT equity_tracker: {bad} unparsable signals.jsonl line(s) skipped")
    for d in rows:
        if d.get("candle_close_utc"): closes.append(d["candle_close_utc"])
        if d.get("verdict") in ("GO", "TACTICAL GO"):
            k = (d.get("symbol"), d.get("candle_open_ms"))
            if k not in seen:
                seen.add(k); sigs.append(d)
    sigs.sort(key=lambda d: d.get("ts_utc") or "")
    now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
    balance, trades = START, []
    for sig in sigs:
        sig_ms = int(datetime.fromisoformat(sig["ts_utc"].replace("Z", "+00:00")).timestamp() * 1000)
        candles = fetch_1m(INST[sig["symbol"]], sig_ms, now_ms)
        t = simulate(sig, candles, balance)
        if t["status"].startswith("CLOSED"):
            balance = t["balance_after"]
        trades.append(t)
    closed = [t for t in trades if t["status"].startswith("CLOSED")]
    wins = [t for t in closed if t["pnl_net_usd"] > 0]
    span_days = None
    if len(closes) >= 2:
        span_days = (datetime.fromisoformat(max(closes).replace("Z", "+00:00"))
                     - datetime.fromisoformat(min(closes).replace("Z", "+00:00"))
                     ).total_seconds() / 86400
    last_exit = max((t.get("exit_ts_utc") or "" for t in closed), default="") or None
    clock = stage_b_clock(len(closed), span_days, last_exit,
                          max(closes) if closes else None)
    state = {"paper_unproven": True, "start_usd": START, "risk_pct_per_trade": RISK_PCT,
             "cost_per_side_pct": COST_SIDE, "funding_modeled": False,
             "balance_usd": round(balance, 2),
             "cumulative_pnl_usd": round(balance - START, 2),
             "closed_trades": len(closed), "wins": len(wins),
             "open_or_pending": len(trades) - len(closed),
             "unparsable_lines": bad,
             "stage_b_clock": clock,
             "updated_utc": datetime.now(timezone.utc).isoformat(), "trades": trades}
    _atomic_write(STATE, json.dumps(state, ensure_ascii=False, indent=2))
    lines = ["# محفظة MaFin الورقية — بداية $100 (PAPER / UNPROVEN)", "",
             f"- الرصيد الحالي: **${balance:.2f}** | تراكمي: **${balance-START:+.2f}**",
             f"- صفقات مقفولة: {len(closed)} (رابحة {len(wins)}) | مفتوحة/منتظرة: {len(trades)-len(closed)}",
             "- المخاطرة: 1% من الرصيد لكل صفقة | خروج: 50% عند TP1 ثم ستوب على الدخول وباقي عند TP2",
             "- التكاليف: 0.07%/جهة تقديريًا، التمويل غير محسوب. ورقي وغير مثبت، مش فلوس حقيقية.",
             f"- ساعة بوابة Stage B (MaFin الأصلي): مقفولة {clock['closed']}/{clock['target']} "
             f"بمعدل {clock['closed_per_day']}/يوم، ETA {clock['eta_days_est']} يوم "
             f"CI95 {clock['eta_ci95_days']} (نفس المزيج، مش توقع)؛ آخر إغلاق من "
             f"{clock['days_since_last_close']} يوم.", ""]
    for t in trades:
        lines.append(f"- {t['symbol']} {t['direction']} | {t['status']} | دخول {t.get('entry','-')} "
                     f"ستوب {t['stop']} TP1 {t['tp1']} TP2 {t['tp2']} | مخاطرة ${t.get('risk_usd','-')} "
                     f"حجم ${t.get('notional_usd','-')} ({t.get('leverage_x','-')}x) | "
                     f"نتيجة ${t.get('pnl_net_usd', t.get('unrealized_usd','-'))} | رصيد بعدها ${t.get('balance_after','-')}")
    _atomic_write(REPORT, "\n".join(lines) + "\n")
    for t in closed:
        if t["id"] not in prev_closed:
            print(f"ALERT_EQUITY_CLOSED {t['symbol']} {t['direction']} {t['status']} "
                  f"pnl=${t['pnl_net_usd']:+.2f} R={t['r_multiple']} balance=${t['balance_after']:.2f} "
                  f"cumulative=${t['balance_after']-START:+.2f} PAPER/UNPROVEN")
    print(json.dumps({k: state[k] for k in ("balance_usd", "cumulative_pnl_usd",
          "closed_trades", "wins", "open_or_pending")}, ensure_ascii=False))
    print(f"STAGE_B_CLOCK closed={clock['closed']}/{clock['target']} "
          f"per_day={clock['closed_per_day']} eta_days={clock['eta_days_est']} "
          f"eta_ci95={clock['eta_ci95_days']} "
          f"days_since_last_close={clock['days_since_last_close']} PAPER/UNPROVEN")
    for t in trades:
        print(t["symbol"], t["direction"], t["status"], "entry", t.get("entry"),
              "risk$", t.get("risk_usd"), "notional$", t.get("notional_usd"),
              "pnl$", t.get("pnl_net_usd", t.get("unrealized_usd")), "bal$", t.get("balance_after"))

def selftest():
    """Synthetic cache cases, no network, no file writes (cycle 58)."""
    global _fetch_1m_raw
    calls = []
    def fake_raw(inst, lo, hi):
        calls.append((inst, lo, hi))
        first = -(-lo // 60000) * 60000
        return [[t, 1.0, 2.0, 0.5, 1.5] for t in range(first, hi + 1, 60000)]
    real, _fetch_1m_raw = _fetch_1m_raw, fake_raw
    _FETCH_CACHE.clear()
    os.environ["PDCA_NO_DISK_CACHE"] = "1"  # cycle 164: old cases disk-free
    ok = []
    try:
        a = fetch_1m("BTC-USDT-SWAP", 0, 600000)
        b = fetch_1m("BTC-USDT-SWAP", 120000, 300000)  # subset: slice
        ok.append(("subset_no_refetch", len(calls) == 1))
        ok.append(("subset_exact_slice",
                   [r[0] for r in b] == [120000, 180000, 240000, 300000]
                   and b == [r for r in a if 120000 <= r[0] <= 300000]))
        c = fetch_1m("BTC-USDT-SWAP", 0, 900000)  # expansion: union
        ok.append(("expansion_union_refetch",
                   calls[-1] == ("BTC-USDT-SWAP", 0, 900000)
                   and c[-1][0] == 900000))
        d = fetch_1m("ETH-USDT-SWAP", 0, 60000)  # other inst isolated
        ok.append(("per_inst_isolation",
                   calls[-1][0] == "ETH-USDT-SWAP" and len(d) == 2))
        e = fetch_1m("BTC-USDT-SWAP", 60000, 120000)
        ok.append(("post_expansion_subset_cached", len(calls) == 3
                   and [r[0] for r in e] == [60000, 120000]))
        # Cycle 164 disk cache: temp file, fake clock, still no network.
        import tempfile
        global CANDLE_CACHE, _now_ms
        real_cache, real_now = CANDLE_CACHE, _now_ms
        CANDLE_CACHE = Path(tempfile.mkdtemp()) / "candle_cache_1m.json"
        _now_ms = lambda: 660000  # closed_hi = 600000; 660000 forming
        os.environ.pop("PDCA_NO_DISK_CACHE", None)
        try:
            _FETCH_CACHE.clear(); calls.clear()
            f1 = fetch_1m("BTC-USDT-SWAP", 0, 660000)
            saved = json.loads(CANDLE_CACHE.read_text())["BTC-USDT-SWAP"]
            ok.append(("disk_forming_not_persisted",
                       saved["hi"] == 600000
                       and max(r[0] for r in saved["rows"]) == 600000
                       and f1[-1][0] == 660000))
            _FETCH_CACHE.clear(); calls.clear()
            f2 = fetch_1m("BTC-USDT-SWAP", 120000, 300000)  # disk hit
            ok.append(("disk_hit_no_network", len(calls) == 0
                       and [r[0] for r in f2] == [120000, 180000, 240000, 300000]))
            saved2 = json.loads(CANDLE_CACHE.read_text())["BTC-USDT-SWAP"]
            ok.append(("disk_hit_no_truncate", saved2["hi"] == 600000
                       and saved2["lo"] == 0))
            _FETCH_CACHE.clear(); calls.clear()
            f3 = fetch_1m("BTC-USDT-SWAP", 0, 720000)  # tail gap only
            ok.append(("disk_tail_only_fetch",
                       calls == [("BTC-USDT-SWAP", 600001, 720000)]
                       and f3[-1][0] == 720000 and len(f3) == 13))
            # Cycle 168: interior + endpoint disk holes heal exactly.
            CANDLE_CACHE.write_text(json.dumps({"BTC-USDT-SWAP": {
                "lo": 0, "hi": 180000,
                "rows": [[t, 1.0, 2.0, 0.5, 1.5]
                         for t in (0, 60000, 180000)]}}))
            _FETCH_CACHE.clear(); calls.clear()
            f_hole = fetch_1m("BTC-USDT-SWAP", 0, 180000)
            ok.append(("disk_interior_hole_heals",
                       calls == [("BTC-USDT-SWAP", 120000, 120000)]
                       and [r[0] for r in f_hole]
                       == [0, 60000, 120000, 180000]))
            CANDLE_CACHE.write_text(json.dumps({"BTC-USDT-SWAP": {
                "lo": 0, "hi": 180000,
                "rows": [[t, 1.0, 2.0, 0.5, 1.5]
                         for t in (0, 60000, 120000)]}}))
            _FETCH_CACHE.clear(); calls.clear()
            f_end = fetch_1m("BTC-USDT-SWAP", 0, 120000)
            saved3 = json.loads(CANDLE_CACHE.read_text())["BTC-USDT-SWAP"]
            ok.append(("disk_endpoint_hole_heals",
                       calls == [("BTC-USDT-SWAP", 180000, 180000)]
                       and [r[0] for r in f_end] == [0, 60000, 120000]
                       and max(r[0] for r in saved3["rows"]) == 180000))
            CANDLE_CACHE.write_text("{corrupt")
            _FETCH_CACHE.clear(); calls.clear()
            f4 = fetch_1m("BTC-USDT-SWAP", 0, 120000)  # fallback fetch
            ok.append(("disk_corrupt_fallback",
                       calls == [("BTC-USDT-SWAP", 0, 120000)]
                       and len(f4) == 3))
        finally:
            CANDLE_CACHE, _now_ms = real_cache, real_now
            os.environ.pop("PDCA_NO_DISK_CACHE", None)
        # Cycle 168: raw fetch vs fake OKX (after-exclusive semantics).
        import io
        from urllib.parse import urlparse, parse_qs
        dataset = list(range(0, 600001, 60000))
        def fake_urlopen(req, timeout=None):
            after = int(parse_qs(urlparse(req.full_url).query)["after"][0])
            page = [t for t in dataset if t < after][-300:]
            body = json.dumps({"data": [[str(t), "1", "2", "0.5", "1.5"]
                                         for t in reversed(page)]})
            class Resp(io.BytesIO):
                def __enter__(self): return self
                def __exit__(self, *a): return False
            return Resp(body.encode())
        real_urlopen = urllib.request.urlopen
        urllib.request.urlopen = fake_urlopen
        try:
            raw = real("BTC-USDT-SWAP", 0, 600000)
            ok.append(("raw_aligned_end_included",
                       [r[0] for r in raw] == dataset))
            ok.append(("raw_empty_range", real("BTC-USDT-SWAP", 60000, 0) == []))
        finally:
            urllib.request.urlopen = real_urlopen
    finally:
        _fetch_1m_raw = real
        _FETCH_CACHE.clear()
    for name, passed in ok:
        print(f"SELFTEST {name} {'PASS' if passed else 'FAIL'}")
    c = stage_b_clock(3, 10.0, "2026-12-21T06:18:00+00:00", "2026-12-28T10:45:00Z")
    ok.append(("clock_normal", c["closed_per_day"] == 0.3 and c["remaining"] == 197
               and c["eta_days_est"] == 656.7 and c["eta_ci95_days"][0] < 656.7
               and c["days_since_last_close"] == 7.185))
    c = stage_b_clock(0, 10.0, None, "2026-12-28T10:45:00Z")
    ok.append(("clock_zero", c["eta_days_est"] is None
               and c["eta_ci95_days"][0] is not None and c["eta_ci95_days"][1] is None
               and c["days_since_last_close"] is None))
    c = stage_b_clock(200, 10.0, "2026-12-28T10:45:00Z", "2026-12-28T10:45:00Z")
    ok.append(("clock_met", c["remaining"] == 0 and c["eta_days_est"] == 0.0))
    c = stage_b_clock(3, None, None, None)
    ok.append(("clock_no_span", c["span_days"] is None and c["closed_per_day"] is None
               and c["eta_days_est"] is None))
    for name, passed in ok[-4:]:  # clock cases just appended
        print(f"SELFTEST {name} {'PASS' if passed else 'FAIL'}")
    # Cycle 170: atomic state write + corrupt-prev tolerance.
    import tempfile as _tf
    _d = Path(_tf.mkdtemp()); _p = _d / "equity_100.json"
    _atomic_write(_p, '{"a": 1}')
    ok.append(("atomic_write_content", json.loads(_p.read_text()) == {"a": 1}
               and not list(_d.glob("*.tmp"))))
    _atomic_write(_p, '{"a": 2}')
    ok.append(("atomic_write_replace", _load_prev_state(_p) == {"a": 2}))
    _p.write_text("{truncated")
    ok.append(("prev_state_corrupt_rebuilds", _load_prev_state(_p) == {}))
    ok.append(("prev_state_missing", _load_prev_state(_d / "nope.json") == {}))
    _p.write_text("[1, 2]")
    ok.append(("prev_state_nondict", _load_prev_state(_p) == {}))
    for name, passed in ok[-5:]:
        print(f"SELFTEST {name} {'PASS' if passed else 'FAIL'}")
    # Cycle 175: counted skip for unparsable / non-dict journal lines.
    _rows, _bad = parse_signals(
        '{"verdict": "GO"}\n\n{"verdict": "STAND ASIDE"}\n'
        '{"verdict": "GO", "sym\nnot json\n[1, 2]\n')
    ok.append(("parse_signals_counted_skip",
               _bad == 3 and [r["verdict"] for r in _rows] == ["GO", "STAND ASIDE"]))
    print(f"SELFTEST {ok[-1][0]} {'PASS' if ok[-1][1] else 'FAIL'}")
    print(f"SELFTEST {sum(p for _, p in ok)}/{len(ok)}")
    return 0 if all(p for _, p in ok) else 1

if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
