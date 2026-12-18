#!/usr/bin/env python3
"""Stage B forward paper — PDCA v11 champion (frozen: plan/PDCA_V11_PREFLIGHT.md,
plan/STAGE_B_V11.md). Paper only, no live money, no signal selling.

Rules (identical to Stage A sim pdca_v11_sim.py):
12 symbols, 4h Donchian 120-bar breakout close, entry next bar open,
N=ATR20 Wilder, stop 2N, opposite 60-bar channel exit, adverse-first,
gap-through stop, 45d (270-bar) time stop, cap max 2 open / max 1 per
direction / max 1 per symbol, LONG weight 0.5 R_pod, SHORT 1.0 R_pod
(1 R_pod = 0.25% equity), pod halve at DD>=15 pod-R, disable >=25.
Costs at exit: 1.5x friction = 16.5bps round trip / stop_pct, PLUS
funding identical to Stage A sim: sum(-direction*rate/stop_pct) over
OKX {SYM}-USDT-SWAP funding events with entry_time <= ft <= exit bar
(Cycle 13 parity fix, 2026-12-17, before first fill; K unchanged).
Funding fetch failure books funding_r=0 with funding_missing=true
journalled — never silent.
Cycle 14 parity fix (2026-12-18, before first fill, K unchanged):
sim candidates() consumes a breakout until its hypothetical exit even
when cap-skipped; runner previously re-signalled every bar while beyond
the channel (POC: 12/72 runner-only fills, E diff +0.137 pod-R on
Stage A cache — material). Runner now tracks cap-skipped breakouts as
shadow positions and blocks new signals for that symbol until the
shadow/real exit bar (signal bar must be > exit bar, as sim scan
resumes at exit_i+1). TIME45D ordering also aligned: bar 270 exits at
close without stop/channel check (sim checks stop/channel to bar 269).
Missed signal bars (cron downtime >4h) are journalled, never backfilled.
Cycle 25 audit (2026-12-18, 0 open/0 closed, K unchanged, journal-only,
no rule change): ATR 300-bar window vs full history max rel diff 1.9e-6
(negligible); same-bar cap order identical (SYMS sorted = sim stable
sort); pod latch order-invariant for <=2 simultaneous exits (cap=2,
brute-forced); OKX-vs-cache OHLC median diff ~0.01%, wick extremes to
1.8% on crash bars (venue truth, disclosed). Added journal records for
forming-bar-None boundary skips and position data gaps (downtime beyond
fetch window), plus entry_lag_min on signal records for timing audit.

Idempotent: state records processed signal bars + per-position
last_checked_bar; rerunning on same candle creates no duplicates.
Alerts (Arabic) printed ONLY on new entry/exit; a STATUS JSON line
always prints for the caller/journal.
"""
import json, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = Path.home() / "workspace/million-dollar-system/journal"
STATE_F = BASE / "turtle_v11_state.json"
JOURNAL_F = BASE / "turtle_v11_paper.jsonl"
SYMS = ["ADA", "AVAX", "BCH", "BTC", "DOGE", "DOT", "ETH", "LINK",
        "LTC", "NEAR", "SOL", "XRP"]
BAR_MS = 4 * 3600 * 1000
FRIC = 0.00165  # 1.5x friction round trip


def fetch_bars(sym):
    """OKX spot 4H candles, oldest->newest. Returns (closed, forming)."""
    url = (f"https://www.okx.com/api/v5/market/candles?"
           f"instId={sym}-USDT&bar=4H&limit=300")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read())
    if d.get("code") != "0":
        raise RuntimeError(f"OKX {sym}: {d.get('msg')}")
    rows = []
    for c in d["data"]:  # ts,o,h,l,close,vol,volCcy,volCcyQuote,confirm
        rows.append(dict(t=int(c[0]), o=float(c[1]), h=float(c[2]),
                         l=float(c[3]), c=float(c[4]), confirm=c[8] == "1"))
    rows.sort(key=lambda x: x["t"])
    closed = [b for b in rows if b["confirm"]]
    forming = [b for b in rows if not b["confirm"]]
    return closed, (forming[-1] if forming else None)


def fetch_funding(sym, t0, t1):
    """OKX SWAP funding events in [t0, t1] ms, oldest->newest.

    Paginates with after=<oldest seen> (verified 2026-12-17: returns
    records older than ts). Raises on API error — caller journals it.
    """
    events, seen, cursor = [], set(), None
    for _ in range(10):  # 10 pages x 100 = 1000 events >> 45d hold (135)
        url = (f"https://www.okx.com/api/v5/public/funding-rate-history?"
               f"instId={sym}-USDT-SWAP&limit=100"
               + (f"&after={cursor}" if cursor else ""))
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.loads(r.read())
        if d.get("code") != "0":
            raise RuntimeError(f"OKX funding {sym}: {d.get('msg')}")
        rows = [(int(x["fundingTime"]), float(x["fundingRate"]))
                for x in d["data"]]
        if not rows:
            break
        for ft, fr in rows:
            if ft not in seen:
                seen.add(ft)
                if t0 <= ft <= t1:
                    events.append((ft, fr))
        oldest = min(ft for ft, _ in rows)
        if oldest <= t0:
            break
        cursor = oldest
    return sorted(events)


def funding_r(sym, direction, stop_pct, t0, t1, fetch=fetch_funding):
    """Stage A parity: long pays positive funding. Returns (r, n, err)."""
    try:
        ev = fetch(sym, t0, t1)
    except Exception as e:
        return 0.0, 0, str(e)
    return sum(-direction * fr / stop_pct for _, fr in ev), len(ev), None


def atr_wilder(bars, n=20):
    atr = [None] * len(bars); trs = []
    for i, b in enumerate(bars):
        pc = bars[i - 1]["c"] if i else b["c"]
        tr = max(b["h"] - b["l"], abs(b["h"] - pc), abs(b["l"] - pc))
        if i < n:
            trs.append(tr)
            if i == n - 1:
                atr[i] = sum(trs) / n
        else:
            atr[i] = (atr[i - 1] * (n - 1) + tr) / n
    return atr


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat()


def load_state():
    if STATE_F.exists():
        st = json.loads(STATE_F.read_text())
        st.setdefault("shadow_positions", [])   # Cycle 14 parity
        st.setdefault("consumed_until", {})     # sym -> exit bar ms
        return st
    return dict(started_utc=datetime.now(timezone.utc).isoformat(),
                open_positions=[], shadow_positions=[], consumed_until={},
                closed_trades=0, cum_pod_r=0.0,
                hwm_pod_r=0.0, halved=False, disabled=False,
                processed_signal_bars={}, last_run_utc=None)


def check_exit(p, closed):
    """Advance position/shadow p over closed bars after last_checked_bar.
    Adverse-first, sim-identical ordering incl. TIME45D at bar 270 close
    with no stop/channel check on that bar. Returns (bar, px, reason)
    or None; mutates p['last_checked_bar']."""
    hi = [b["h"] for b in closed]; lo = [b["l"] for b in closed]
    for j, b in enumerate(closed):
        if b["t"] <= p["last_checked_bar"]:
            continue
        d, stop = p["direction"], p["stop"]
        bars_held = (b["t"] - p["entry_time"]) // BAR_MS
        px = reason = None
        if bars_held >= 270:
            px = b["c"]; reason = "TIME45D"
        elif d == 1 and b["l"] <= stop:
            px = min(stop, b["o"]); reason = "STOP_GAP" if b["o"] < stop else "STOP"
        elif d == -1 and b["h"] >= stop:
            px = max(stop, b["o"]); reason = "STOP_GAP" if b["o"] > stop else "STOP"
        elif j >= 60 and d == 1 and b["l"] <= min(lo[j - 60:j]):
            px = min(lo[j - 60:j]); reason = "CHANNEL"
        elif j >= 60 and d == -1 and b["h"] >= max(hi[j - 60:j]):
            px = max(hi[j - 60:j]); reason = "CHANNEL"
        p["last_checked_bar"] = b["t"]
        if reason:
            return b, px, reason
    return None


def journal(rec):
    with JOURNAL_F.open("a") as f:
        f.write(json.dumps(rec) + "\n")


def main():
    BASE.mkdir(parents=True, exist_ok=True)
    st = load_state()
    now = datetime.now(timezone.utc).isoformat()
    alerts = []
    data, errors = {}, {}
    for sym in SYMS:
        try:
            data[sym] = fetch_bars(sym)
        except Exception as e:  # disclosed, never fabricated
            errors[sym] = str(e)

    # ---- EXITS first (adverse-first, as sim) ----
    still_open = []
    for p in st["open_positions"]:
        sym = p["symbol"]
        if sym not in data:
            still_open.append(p); continue
        closed, _ = data[sym]
        if closed and p["last_checked_bar"] < closed[0]["t"] - BAR_MS:
            journal(dict(type="position_data_gap", ts_utc=now, symbol=sym,
                         last_checked_bar=p["last_checked_bar"],
                         first_fetched_bar=closed[0]["t"],
                         note="downtime beyond fetch window; intra-gap "
                              "stop/channel touches unobservable, TIME45D "
                              "still bounds exit (Cycle 25 audit)",
                         paper=True))
        hit = check_exit(p, closed)
        exit_rec = None
        if hit:
            b, px, reason = hit
            d, stop = p["direction"], p["stop"]
            bars_held = (b["t"] - p["entry_time"]) // BAR_MS
            gross_r = d * (px - p["entry"]) / p["R"]
            fric_r = FRIC / p["stop_pct"]
            fund_r, fund_n, fund_err = funding_r(
                sym, d, p["stop_pct"], p["entry_time"], b["t"])
            net_trade_r = gross_r + fund_r - fric_r  # Stage A parity
            pod_r = p["weight"] * net_trade_r
            exit_rec = dict(type="exit", ts_utc=now, symbol=sym,
                            direction=d, entry_time=p["entry_time"],
                            entry_time_iso=iso(p["entry_time"]),
                            exit_time=b["t"], exit_time_iso=iso(b["t"]),
                            entry=p["entry"], stop=stop, exit=px,
                            reason=reason, weight=p["weight"],
                            gross_r=round(gross_r, 4),
                            friction_r=round(fric_r, 4),
                            funding_r=round(fund_r, 4),
                            funding_events=fund_n,
                            funding_missing=fund_err is not None,
                            funding_error=fund_err,
                            net_trade_r=round(net_trade_r, 4),
                            pod_r=round(pod_r, 4),
                            equity_pct=round(pod_r * 0.25, 4),
                            bars_held=int(bars_held), paper=True)
        if exit_rec:
            journal(exit_rec)
            st["consumed_until"][sym] = exit_rec["exit_time"]
            st["closed_trades"] += 1
            st["cum_pod_r"] = round(st["cum_pod_r"] + exit_rec["pod_r"], 4)
            st["hwm_pod_r"] = max(st["hwm_pod_r"], st["cum_pod_r"])
            dd = st["hwm_pod_r"] - st["cum_pod_r"]
            if dd >= 25:
                st["disabled"] = True
            elif dd >= 15:
                st["halved"] = True
            alerts.append(
                f"🚪 خروج PAPER v11: {sym} {'لونج' if p['direction']==1 else 'شورت'} "
                f"@ {exit_rec['exit']:.6g} ({reason}) | pod-R {exit_rec['pod_r']:+.3f} "
                f"({exit_rec['equity_pct']:+.3f}% equity) | إجمالي {st['cum_pod_r']:+.3f} pod-R "
                f"| صفقات مقفولة {st['closed_trades']}/200")
        else:
            still_open.append(p)
    st["open_positions"] = still_open

    # ---- SHADOWS: cap-skipped candidates consumed until hypothetical
    # exit (Cycle 14 sim parity; no P&L, only signal blocking) ----
    still_shadow = []
    for p in st["shadow_positions"]:
        sym = p["symbol"]
        if sym not in data:
            still_shadow.append(p); continue
        hit = check_exit(p, data[sym][0])
        if hit:
            b, px, reason = hit
            st["consumed_until"][sym] = b["t"]
            journal(dict(type="shadow_exit", ts_utc=now, symbol=sym,
                         direction=p["direction"], signal_bar=p["signal_bar"],
                         exit_time=b["t"], exit_time_iso=iso(b["t"]),
                         exit=px, reason=reason, paper=True))
        else:
            still_shadow.append(p)
    st["shadow_positions"] = still_shadow

    # ---- ENTRIES: breakout on last closed bar, fill = forming bar open ----
    signals = []
    for sym in SYMS:
        if sym not in data:
            continue
        closed, forming = data[sym]
        if len(closed) < 121:
            continue
        if forming is None:
            # exact-boundary run: no forming bar to fill at; journal so the
            # unevaluated signal bar is never silent (Cycle 25 audit)
            if closed and st["processed_signal_bars"].get(sym, 0) < closed[-1]["t"]:
                journal(dict(type="boundary_skip_no_forming_bar", ts_utc=now,
                             symbol=sym, sig_bar=closed[-1]["t"],
                             note="run at exact 4h boundary; breakout on this "
                                  "bar unevaluated, not backfilled",
                             paper=True))
            continue
        i = len(closed) - 1
        sig_bar = closed[i]["t"]
        prev = st["processed_signal_bars"].get(sym, 0)
        if prev >= sig_bar:
            continue  # idempotent: this candle already evaluated
        if prev and sig_bar - prev > BAR_MS:
            journal(dict(type="missed_signal_bars", ts_utc=now, symbol=sym,
                         prev_processed=prev, sig_bar=sig_bar,
                         missed=int((sig_bar - prev) // BAR_MS) - 1,
                         note="cron downtime; not backfilled (forward honesty)",
                         paper=True))
        st["processed_signal_bars"][sym] = sig_bar
        if sig_bar <= st["consumed_until"].get(sym, 0):
            continue  # sim scan resumes at exit_i+1 (Cycle 14)
        if any(p["symbol"] == sym for p in st["shadow_positions"]):
            continue  # cap-skipped candidate still consumed (Cycle 14)
        atr = atr_wilder(closed)
        if not atr[i]:
            continue
        hi = [b["h"] for b in closed]; lo = [b["l"] for b in closed]
        d = 0
        if closed[i]["c"] > max(hi[i - 120:i]):
            d = 1
        elif closed[i]["c"] < min(lo[i - 120:i]):
            d = -1
        if not d:
            continue
        signals.append((sym, d, sig_bar, atr[i], forming))

    for sym, d, sig_bar, N, forming in sorted(signals):
        entry = forming["o"]; R = 2 * N; stop = entry - d * R
        lag_min = round((datetime.now(timezone.utc).timestamp()
                         - forming["t"] / 1000) / 60, 1)
        base = dict(type="signal", ts_utc=now, symbol=sym, direction=d,
                    signal_bar=sig_bar, signal_bar_iso=iso(sig_bar),
                    entry_candidate=entry, stop_candidate=stop, N=N,
                    entry_lag_min=lag_min, paper=True)
        def shadow(action):
            st["shadow_positions"].append(dict(
                symbol=sym, direction=d, entry_time=forming["t"],
                entry=entry, stop=stop, signal_bar=sig_bar,
                last_checked_bar=sig_bar))
            journal({**base, "action": action, "shadow": True,
                     "note": "candidate consumed until hypothetical exit (sim parity)"})
        if st["disabled"]:
            shadow("SKIP_POD_DISABLED"); continue
        if len(st["open_positions"]) >= 2:
            shadow("SKIP_CAP_MAX2"); continue
        if any(p["direction"] == d for p in st["open_positions"]):
            shadow("SKIP_CAP_DIRECTION"); continue
        if any(p["symbol"] == sym for p in st["open_positions"]):
            journal({**base, "action": "SKIP_SYMBOL_OPEN"}); continue
        w = 0.5 if d == 1 else 1.0
        if st["halved"]:
            w *= 0.5
        pos = dict(symbol=sym, direction=d, entry_time=forming["t"],
                   entry=entry, stop=stop, N=N, R=R, weight=w,
                   risk_pct=w * 0.25, stop_pct=R / entry,
                   signal_bar=sig_bar, last_checked_bar=sig_bar)
        st["open_positions"].append(pos)
        journal({**base, "action": "ENTRY", "entry_time": forming["t"],
                 "entry_time_iso": iso(forming["t"]), "entry": entry,
                 "stop": stop, "weight": w, "risk_pct_equity": w * 0.25,
                 "funding_note": "funding charged at exit, OKX SWAP, Stage A parity"})
        alerts.append(
            f"🐢 دخلة PAPER v11 (Stage B، غير مثبت — ممنوع فلوس حقيقية): "
            f"{sym} {'لونج' if d==1 else 'شورت'} دخول {entry:.6g} | ستوب {stop:.6g} "
            f"(2N، N={N:.6g}) | مخاطرة {w*0.25:.3f}% equity | خروج: قناة 60 عكسية "
            f"أو ستوب أو 45 يوم | مراكز مفتوحة {len(st['open_positions'])}/2")

    # ---- MARK TO MARKET ----
    mtm = []
    for p in st["open_positions"]:
        sym = p["symbol"]
        if sym in data and data[sym][0]:
            last = data[sym][0][-1]["c"]
            unreal_trade_r = p["direction"] * (last - p["entry"]) / p["R"]
            mtm.append(dict(symbol=sym, direction=p["direction"],
                            entry=p["entry"], stop=p["stop"], last=last,
                            weight=p["weight"],
                            unreal_pod_r=round(p["weight"] * unreal_trade_r, 4),
                            bars_held=int((data[sym][0][-1]["t"] - p["entry_time"]) // BAR_MS)))
    st["last_run_utc"] = now
    STATE_F.write_text(json.dumps(st, indent=1))

    for a in alerts:
        print(a)
    print("STATUS " + json.dumps(dict(
        run_utc=now, alerts=len(alerts), signals=len(signals),
        open_positions=mtm, closed_trades=st["closed_trades"],
        cum_pod_r=st["cum_pod_r"], hwm_pod_r=st["hwm_pod_r"],
        halved=st["halved"], disabled=st["disabled"],
        shadow_positions=len(st["shadow_positions"]),
        fetch_errors=errors,
        last_closed_bar={s: iso(data[s][0][-1]["t"]) for s in data if data[s][0]},
    )))
    return 0


if __name__ == "__main__":
    sys.exit(main())
