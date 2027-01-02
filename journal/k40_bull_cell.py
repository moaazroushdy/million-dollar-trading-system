#!/usr/bin/env python3
"""K40 forward ledger — MaFin original BULL_TREND-only cell (cycle 45).

Frozen spec: plan/MAFIN_K40_FROZEN_SPEC.md (epoch candle_close >=
2026-12-20T11:00:00Z). Read-only vs signals/equity/v17: derives in-cell
(BULL_TREND) vs counterfactual (other regimes) aggregates from
signals.jsonl; outcomes via equity_tracker.simulate() imported unchanged,
fixed $100 independent balance. Candidate = post-timing-gate GO/TACTICAL
GO; timing-blocked WAIT counted separately, never scored. Unit =
episode-first (same symbol+direction+cell chained within 4h).
Ledger R is monitoring parity (0.07%/side, funding not modeled);
adoption repricing at 1.5x+funding+gap is required by the spec.
Outputs journal/K40_BULL_CELL.json + K40_BULL_CELL_AR.md; one-line stdout.
--selftest: synthetic exact cases, no network, no file writes.
Paper/unproven; changes no alert, gate, or equity behaviour.
"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from equity_tracker import INST, fetch_1m, simulate
from candidate_funnel import poisson_rate_eta_ci

J = Path("/home/hatch/workspace/million-dollar-system/journal")
SIGNALS = J / "signals.jsonl"
OUT_JSON = J / "K40_BULL_CELL.json"
OUT_AR = J / "K40_BULL_CELL_AR.md"
EPOCH_CLOSE = "2026-12-20T11:00:00Z"
EPISODE_GAP_MS = 4 * 3600_000
GATE_TRADES = 200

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


def _ms(iso):
    return int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp() * 1000)


def classify(row):
    """Pure. Returns dict or None for non-candidate rows."""
    verdict = row.get("verdict")
    if verdict == "WAIT" and row.get("verdict_original") in ("GO", "TACTICAL GO"):
        kind = "blocked"
    elif verdict in ("GO", "TACTICAL GO"):
        kind = "candidate"
    else:
        return None
    close = row.get("candle_close_utc") or ""
    return {
        "kind": kind,
        "epoch": "forward" if close >= EPOCH_CLOSE else "pre_spec",
        "cell": "BULL_TREND" if row.get("regime") == "BULL_TREND" else "OTHER",
        "symbol": row.get("symbol"),
        "direction": (row.get("direction") or "").upper(),
        "candle_close_utc": close,
        "ts_utc": row.get("ts_utc"),
    }


def assign_episodes(cands):
    """cands sorted by ts; chain same symbol+direction+cell within 4h. Pure."""
    ep, last = -1, {}
    for c in cands:
        key = (c["symbol"], c["direction"], c["cell"])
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


def accrual_clock(closed, span_days, target=GATE_TRADES):
    """Pure (cycle 138). Clock for the K40 gate distance: bull
    episode-first CLOSED accrual per day over the forward span,
    ETA to the remaining count, Garwood exact Poisson 95% CI
    (candidate_funnel machinery, cycle 136; same shape as K46
    cycle 137). Closed 0 => ETA None (rate 0, undefined), but
    eta_ci95_days[0] still bounds the fastest plausible arrival
    at the CI upper rate; remaining 0 => ETA [0, 0]. Same-mix
    observed rate, not a forecast; closure lag undercounts."""
    remaining = max(target - closed, 0)
    rate = round(closed / span_days, 3) if span_days and span_days > 0 else None
    rate_ci, eta_ci = poisson_rate_eta_ci(closed, remaining, span_days)
    eta = (round(remaining * span_days / closed, 1)
           if closed and span_days and span_days > 0 else None)
    if remaining == 0:
        eta = 0.0
    return {
        "span_days": round(span_days, 3) if span_days else None,
        "closed_per_day": rate,
        "rate_ci95_per_day": rate_ci,
        "remaining": remaining,
        "eta_days_est": eta,
        "eta_ci95_days": eta_ci,
        "basis": "bull episode-first CLOSED only over epoch-to-last-"
                 "journal-close span; same-mix observed rate, not a "
                 "forecast; closure lag undercounts slightly",
    }


def selftest():
    base = {"symbol": "BTCUSDT", "direction": "LONG",
            "candle_close_utc": "2026-12-20T11:00:00Z",
            "ts_utc": "2026-12-20T11:01:00Z", "regime": "BULL_TREND",
            "verdict": "TACTICAL GO"}
    cases = []
    _r, _b = parse_signals('{"a": 1}\n\nnot json\n{"b": 2}\n{"c":')
    cases.append(("parse_signals counted skip",
                  _r == [{"a": 1}, {"b": 2}] and _b == 2))
    c = classify(base)
    cases.append(("bull forward candidate",
                  c["kind"] == "candidate" and c["cell"] == "BULL_TREND"
                  and c["epoch"] == "forward"))
    c = classify({**base, "candle_close_utc": "2026-12-20T10:45:00Z"})
    cases.append(("pre-epoch excluded", c["epoch"] == "pre_spec"))
    c = classify({**base, "regime": "SIDEWAYS_RANGE"})
    cases.append(("other cell", c["cell"] == "OTHER"))
    c = classify({**base, "verdict": "WAIT", "verdict_original": "GO"})
    cases.append(("timing-blocked not candidate", c["kind"] == "blocked"))
    cases.append(("stand aside ignored",
                  classify({**base, "verdict": "STAND ASIDE"}) is None))
    mk = lambda ts, sym="BTCUSDT", cell="BULL_TREND": {
        "symbol": sym, "direction": "LONG", "cell": cell, "ts_utc": ts}
    eps = assign_episodes([mk("2026-12-20T11:01:00Z"),
                           mk("2026-12-20T12:01:00Z"),
                           mk("2026-12-20T17:01:00Z"),
                           mk("2026-12-20T17:02:00Z", sym="ETHUSDT")])
    cases.append(("episode chain 4h",
                  [e["episode_first"] for e in eps] == [True, False, True, True]))
    agg = aggregate([{"status": "CLOSED_TP2", "r_multiple": 1.5},
                     {"status": "CLOSED_STOP", "r_multiple": -1.0},
                     {"status": "EXPIRED_NO_FILL", "r_multiple": None},
                     {"status": "OPEN", "r_multiple": None}])
    cases.append(("aggregate maths",
                  agg == {"n": 4, "closed": 2, "wins": 1, "sum_r": 0.5,
                          "e_r": 0.25, "pf": 1.5, "expired_no_fill": 1,
                          "provisional": 1}))
    zero = accrual_clock(0, 7.74)
    cases.append(("accrual clock zero closed eta None, floor bound",
                  zero["closed_per_day"] == 0.0
                  and zero["eta_days_est"] is None
                  and zero["eta_ci95_days"] == [419.6, None]
                  and zero["remaining"] == 200))
    clock = accrual_clock(10, 10.0)
    cases.append(("accrual clock rate/eta",
                  clock["closed_per_day"] == 1.0
                  and clock["eta_days_est"] == 190.0
                  and clock["eta_ci95_days"][0] <= 190.0
                  <= clock["eta_ci95_days"][1]))
    done = accrual_clock(200, 7.74)
    cases.append(("accrual clock gate met eta zero",
                  done["remaining"] == 0 and done["eta_days_est"] == 0.0
                  and done["eta_ci95_days"] == [0.0, 0.0]))
    cases.append(("accrual clock no span",
                  accrual_clock(0, 0)["rate_ci95_per_day"] is None))
    for name, ok in cases:
        print(("PASS " if ok else "FAIL ") + name)
    print(f"selftest {sum(ok for _, ok in cases)}/{len(cases)}")
    return 0 if all(ok for _, ok in cases) else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    raw, bad = parse_signals(SIGNALS.read_text())
    if bad:
        print(f"ALERT k40_bull_cell: {bad} unparsable signals.jsonl line(s) skipped")
    classified = [(r, classify(r)) for r in raw]
    classified = [(r, c) for r, c in classified if c]
    counts = {
        "pre_spec_candidates": sum(1 for _, c in classified
                                   if c["kind"] == "candidate" and c["epoch"] == "pre_spec"),
        "pre_spec_blocked": sum(1 for _, c in classified
                                if c["kind"] == "blocked" and c["epoch"] == "pre_spec"),
        "forward_blocked": sum(1 for _, c in classified
                               if c["kind"] == "blocked" and c["epoch"] == "forward"),
    }
    fwd = [(r, c) for r, c in classified
           if c["kind"] == "candidate" and c["epoch"] == "forward"]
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
    cells = {}
    for cell in ("BULL_TREND", "OTHER"):
        cell_rows = [r for r in rows if r["cell"] == cell]
        cells[cell] = {
            "per_signal": aggregate(cell_rows),
            "episode_first": aggregate([r for r in cell_rows if r["episode_first"]]),
            "episodes": sum(1 for r in cell_rows if r["episode_first"]),
        }
    bull_closed = cells["BULL_TREND"]["episode_first"]["closed"]
    last_close = max((r.get("candle_close_utc") or "" for r in raw),
                     default="")
    span_days = ((_ms(last_close) - _ms(EPOCH_CLOSE)) / 86_400_000
                 if last_close > EPOCH_CLOSE else None)
    bull_fwd = [c for _, c in classified
                if c["epoch"] == "forward" and c["cell"] == "BULL_TREND"]
    out = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "paper_unproven": True, "system": "MaFin-original", "k": 40,
        "spec": "plan/MAFIN_K40_FROZEN_SPEC.md", "epoch_close_gte": EPOCH_CLOSE,
        "counts": counts, "cells": cells, "unparsable_lines": bad,
        "gate": {"target_closed_episodes": GATE_TRADES,
                 "bull_closed_episodes": bull_closed,
                 "distance": GATE_TRADES - bull_closed,
                 "bull_forward_candidates":
                     sum(1 for c in bull_fwd if c["kind"] == "candidate"),
                 "bull_forward_blocked":
                     sum(1 for c in bull_fwd if c["kind"] == "blocked"),
                 "accrual_clock": accrual_clock(bull_closed, span_days),
                 "verdict": "MONITORING_ONLY_EDGE_NOT_PROVEN"},
        "rows": rows,
    }
    OUT_JSON.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    b = cells["BULL_TREND"]["episode_first"]
    o = cells["OTHER"]["episode_first"]
    lines = [
        "# دفتر K40 — MaFin الأصلي، خلية BULL_TREND فقط (ورقي / غير مثبت)",
        f"- توليد: {out['generated_utc']} | epoch من إغلاق {EPOCH_CLOSE} | "
        f"مواصفة مجمّدة: plan/MAFIN_K40_FROZEN_SPEC.md",
        f"- قبل المواصفة (لا يُحسب): مرشحين {counts['pre_spec_candidates']}، "
        f"محجوبين بالتوقيت {counts['pre_spec_blocked']} | محجوبين forward: "
        f"{counts['forward_blocked']}",
        f"- خلية BULL (حلقة-أولى): مقفولة {b['closed']}/{GATE_TRADES}، "
        f"E[R]={b['e_r']}، PF={b['pf']}، مجموع {b['sum_r']:+.3f}R",
        f"- خلايا أخرى مضادة للواقع (حلقة-أولى): مقفولة {o['closed']}، "
        f"E[R]={o['e_r']}، PF={o['pf']}، مجموع {o['sum_r']:+.3f}R",
        f"- ساعة الوصول: مقفولة/يوم {out['gate']['accrual_clock']['closed_per_day']} "
        f"(CI95 {out['gate']['accrual_clock']['rate_ci95_per_day']})، "
        f"ETA {out['gate']['accrual_clock']['eta_days_est']} يوم "
        f"(CI95 {out['gate']['accrual_clock']['eta_ci95_days']}) على مدى "
        f"{out['gate']['accrual_clock']['span_days']} يوم — معدل ملاحظ "
        f"بنفس المزيج، مش تنبؤ",
        "- قياس فقط؛ لا تبنّي ولا فلوس حقيقية قبل بوابة 200 صفقة forward "
        "وإعادة تسعير 1.5x تكاليف + تمويل + فجوة. الحافة غير مثبتة.",
    ]
    OUT_AR.write_text("\n".join(lines) + "\n")
    print(f"K40_BULL_CELL bull_closed_episodes={b['closed']}/{GATE_TRADES} "
          f"bull_e_r={b['e_r']} other_closed_episodes={o['closed']} "
          f"forward_blocked={counts['forward_blocked']} "
          f"pre_spec_candidates={counts['pre_spec_candidates']} "
          f"bull_fwd_blocked={out['gate']['bull_forward_blocked']} "
          f"eta_days={out['gate']['accrual_clock']['eta_days_est']} "
          f"eta_ci95={out['gate']['accrual_clock']['eta_ci95_days']} "
          f"verdict=MONITORING_ONLY_EDGE_NOT_PROVEN")
    return 0


if __name__ == "__main__":
    sys.exit(main())
