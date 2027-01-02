#!/usr/bin/env python3
"""v17 breakout proximity — read-only visibility (PDCA cycle 36, non-K).

Stage B v17 signals ~42.6/yr across 12 symbols; between signals the
owner sees silence. This reports, per symbol, how far the last closed
4H close (and the forming bar, labelled as such) sits from the next
bar's entry channel: max high / min low of the last 120 closed bars —
the exact runner definition (turtle_v17_paper.py: close > max(hi[i-120:i]))
shifted one bar forward. Distance in ATR(20) Wilder + %. NEAR <=1 ATR
is display only: no alert, no threshold, no gate change. Paper/UNPROVEN.
Writes V17_PROXIMITY.json + V17_PROXIMITY_AR.md next to this file.
`--selftest` runs exact synthetic fixtures, no network.
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from turtle_v17_paper import SYMS, atr_wilder, fetch_bars, iso  # noqa: E402

BASE = Path(__file__).resolve().parent
HISTORY_F = BASE / "v17_proximity_history.jsonl"
NEAR_ATR = 1.0
ENTRY_N = 120


def proximity(closed, forming=None):
    """Pure: distance from last close to next-bar 120 channel."""
    if len(closed) < ENTRY_N:
        return None
    atr = atr_wilder(closed)[-1]
    if not atr:
        return None
    window = closed[-ENTRY_N:]
    hi = max(b["h"] for b in window)
    lo = min(b["l"] for b in window)
    close = closed[-1]["c"]
    d_long = (hi - close) / atr    # ATRs still to rise for a long breakout
    d_short = (close - lo) / atr   # ATRs still to fall for a short breakout
    side = "LONG" if d_long <= d_short else "SHORT"
    out = dict(last_close=close, last_bar=iso(closed[-1]["t"]), atr=atr,
               channel_hi=hi, channel_lo=lo,
               dist_long_atr=round(d_long, 3), dist_short_atr=round(d_short, 3),
               dist_long_pct=round((hi - close) / close * 100, 3),
               dist_short_pct=round((close - lo) / close * 100, 3),
               nearest_side=side,
               nearest_atr=round(min(d_long, d_short), 3),
               near=min(d_long, d_short) <= NEAR_ATR)
    if forming:
        fp = forming["c"]
        out["forming_price"] = fp
        out["forming_dist_long_atr"] = round((hi - fp) / atr, 3)
        out["forming_dist_short_atr"] = round((fp - lo) / atr, 3)
    return out


def history_rows(rows):
    """Pure: ledger rows from proximity rows (closed-bar fields only)."""
    return [dict(symbol=r["symbol"], last_bar=r["last_bar"],
                 nearest_side=r["nearest_side"],
                 nearest_atr=r["nearest_atr"], near=r["near"],
                 last_close=r["last_close"], channel_hi=r["channel_hi"],
                 channel_lo=r["channel_lo"]) for r in rows]


def parse_history(text):
    """(rows, bad): unparsable / non-dict / key-missing history lines are
    counted skips, never a CHECK crash (cycle 178, cf. signals c172-177)."""
    rows, bad = [], 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if isinstance(d, dict) and "symbol" in d and "last_bar" in d:
            rows.append(d)
        else:
            bad += 1
    return rows, bad


def merge_history(existing, new):
    """Pure: append new rows whose (symbol,last_bar) is unseen.
    Returns (merged, appended_count). Idempotent on re-run."""
    seen = {(r["symbol"], r["last_bar"]) for r in existing}
    fresh = [r for r in new if (r["symbol"], r["last_bar"]) not in seen]
    return existing + fresh, len(fresh)


def history_summary(hist):
    """Pure: NEAR denominator. Episode = maximal run of consecutive 4H
    bars (same symbol+side) with near=True; a gap, side flip, or
    non-near bar breaks it."""
    from datetime import datetime as _dt
    episodes, near_rows = 0, 0
    by = {}
    for r in hist:
        by.setdefault(r["symbol"], []).append(r)
    for rows in by.values():
        rows.sort(key=lambda r: r["last_bar"])
        prev = None
        for r in rows:
            if r["near"]:
                near_rows += 1
                contiguous = (
                    prev is not None and prev["near"]
                    and prev["nearest_side"] == r["nearest_side"]
                    and (_dt.fromisoformat(r["last_bar"])
                         - _dt.fromisoformat(prev["last_bar"])
                         ).total_seconds() == 4 * 3600)
                if not contiguous:
                    episodes += 1
            prev = r
    return dict(rows=len(hist),
                bars_covered=len({r["last_bar"] for r in hist}),
                near_rows=near_rows, near_episodes=episodes,
                min_nearest_atr=(min(r["nearest_atr"] for r in hist)
                                 if hist else None))


def selftest():
    # 130 flat bars h=110 l=90 c=100 -> ATR=20 exactly (TR=20 every bar),
    # channel hi=110 lo=90, close 100 -> 0.5 ATR each side, LONG tie-break.
    bars = [dict(t=i * 14400000, o=100, h=110, l=90, c=100) for i in range(130)]
    p = proximity(bars, dict(c=108))
    assert p["atr"] == 20 and p["channel_hi"] == 110 and p["channel_lo"] == 90, p
    assert p["dist_long_atr"] == 0.5 and p["dist_short_atr"] == 0.5, p
    assert p["nearest_side"] == "LONG" and p["near"] is True, p
    assert p["forming_dist_long_atr"] == 0.1, p
    # close pinned at low: short distance 0, long distance full range/ATR
    bars[-1] = dict(t=bars[-1]["t"], o=95, h=110, l=90, c=90)
    p = proximity(bars)
    assert p["dist_short_atr"] == 0.0 and p["nearest_side"] == "SHORT", p
    assert proximity(bars[:100]) is None
    # history: dedup idempotent, episodes break on gap/side-flip/non-near
    def hr(sym, bar, side, atr, near):
        return dict(symbol=sym, last_bar=bar, nearest_side=side,
                    nearest_atr=atr, near=near, last_close=1.0,
                    channel_hi=2.0, channel_lo=0.5)
    h = [hr("LTC", "2026-12-20T00:00:00+00:00", "LONG", 0.5, True),
         hr("LTC", "2026-12-20T04:00:00+00:00", "LONG", 0.8, True),
         hr("LTC", "2026-12-20T12:00:00+00:00", "LONG", 0.9, True),
         hr("LTC", "2026-12-20T16:00:00+00:00", "SHORT", 0.7, True),
         hr("LTC", "2026-12-20T20:00:00+00:00", "SHORT", 2.0, False),
         hr("ETH", "2026-12-20T00:00:00+00:00", "LONG", 4.0, False)]
    merged, added = merge_history(h, h)
    assert added == 0 and merged == h, added
    merged, added = merge_history(
        h, [hr("ETH", "2026-12-20T04:00:00+00:00", "LONG", 0.3, True)])
    assert added == 1 and len(merged) == 7
    summ = history_summary(merged)
    assert summ == dict(rows=7, bars_covered=5, near_rows=5,
                        near_episodes=4, min_nearest_atr=0.3), summ
    assert history_summary([]) == dict(rows=0, bars_covered=0, near_rows=0,
                                       near_episodes=0,
                                       min_nearest_atr=None)
    # cycle 178: bad history lines counted, never crash
    rows, bad = parse_history(
        '{"symbol":"LTC","last_bar":"2027-01-02T00:00:00+00:00"}\n'
        '{"symbol":"ETH","last_b\n42\n"x"\n{"foo":1}\n\n')
    assert len(rows) == 1 and bad == 4, (rows, bad)
    print("SELFTEST OK 7/7")


def main():
    if "--selftest" in sys.argv:
        selftest(); return 0
    rows, errors = [], {}
    for sym in SYMS:
        try:
            closed, forming = fetch_bars(sym)
            p = proximity(closed, forming)
            if p is None:
                errors[sym] = f"only {len(closed)} closed bars"
            else:
                rows.append(dict(symbol=sym, **p))
        except Exception as e:  # never silent
            errors[sym] = str(e)
    rows.sort(key=lambda r: r["nearest_atr"])
    existing, bad = [], 0
    if HISTORY_F.exists():
        existing, bad = parse_history(HISTORY_F.read_text())
    if bad:
        print(f"ALERT v17_proximity_history.jsonl: {bad} unparsable "
              f"line(s) skipped (counted, cycle 178)")
    merged, appended = merge_history(existing, history_rows(rows))
    if appended:
        with HISTORY_F.open("a") as f:
            for r in merged[len(existing):]:
                f.write(json.dumps(r) + "\n")
    doc = dict(generated_utc=datetime.now(timezone.utc).isoformat(),
               paper_unproven=True, entry_channel_bars=ENTRY_N,
               near_atr_display_only=NEAR_ATR, symbols=rows, errors=errors,
               history=dict(**history_summary(merged),
                            appended_this_run=appended,
                            unparsable_lines=bad))
    (BASE / "V17_PROXIMITY.json").write_text(json.dumps(doc, indent=1))
    lines = ["# قرب اختراق v17 (Stage B — ورقي/غير مثبت)", "",
             f"اتولد: {doc['generated_utc']} — قناة دخول 120 شمعة 4H، "
             "المسافة بـ ATR(20). عرض فقط، مش إشارة.", "",
             "| الرمز | الأقرب | المسافة ATR | % | إغلاق | قناة عليا | قناة دنيا |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        pct = r["dist_long_pct"] if r["nearest_side"] == "LONG" else r["dist_short_pct"]
        lines.append(f"| {r['symbol']} | {r['nearest_side']}"
                     f"{' ⚠ NEAR' if r['near'] else ''} | {r['nearest_atr']} "
                     f"| {pct} | {r['last_close']} | {r['channel_hi']} "
                     f"| {r['channel_lo']} |")
    if errors:
        lines += ["", f"أخطاء جلب: {errors}"]
    (BASE / "V17_PROXIMITY_AR.md").write_text("\n".join(lines) + "\n")
    print(json.dumps(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
