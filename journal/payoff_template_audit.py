#!/usr/bin/env python3
"""Planned-RR payoff-template audit (cycle 50, non-K, read-only).

Frozen in plan/PDCA_CYCLE50_PREFLIGHT.md before scoring. Question: can a
payoff gate on journalled rr_tp2 discriminate per-trade, or is rr_tp2 a
template constant per (regime, direction) cell? Verdict rule frozen:
every cell <=2 unique rr AND within-cell stdev <0.05 -> template
constant -> rr_tp2 payoff gate REJECTED as mechanism. Changes no
gate/alert/equity/epoch. Paper only, MaFin-original edge NOT proven.

Cycle 55 guard (plan/PDCA_CYCLE55_PREFLIGHT.md): rr varying in one cell
is not enough to queue a payoff-gate K. If every threshold that kills
>=1 row also kills >=50% of BULL_TREND|LONG rows (the only positive
cell, K40), verdict is RR_VARIES_BUT_THRESHOLDS_KILL_BULL_CELL_NO_K.
Empty input -> NO_DIRECTIONAL_DATA (was QUEUE_K, bug).
"""
import collections, json, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

J = Path(__file__).resolve().parent
THRESHOLDS = (1.70, 1.80, 2.00)

def audit(rows):
    dirr = [r for r in rows if r.get("verdict") != "STAND ASIDE"
            and isinstance(r.get("rr_tp2"), (int, float)) and r["rr_tp2"] > 0]
    cells = collections.defaultdict(list)
    for r in dirr:
        cells[(r.get("regime"), r.get("direction"))].append(r)
    cell_out, template = {}, True
    for key, rs in sorted(cells.items(), key=lambda kv: str(kv[0])):
        rrs = [r["rr_tp2"] for r in rs]
        uniq = sorted(set(rrs))
        sd = statistics.pstdev(rrs) if len(rrs) > 1 else 0.0
        stops = [r["stop_atr"] for r in rs if isinstance(r.get("stop_atr"), (int, float))]
        if len(uniq) > 2 or sd >= 0.05:
            template = False
        cell_out[f"{key[0]}|{key[1]}"] = {
            "n": len(rs), "unique_rr": uniq, "rr_stdev": round(sd, 4),
            "breakeven_win_pct": round(100 / (1 + statistics.median(rrs)), 1),
            "stop_atr_min": min(stops) if stops else None,
            "stop_atr_max": max(stops) if stops else None,
            "verdicts": dict(collections.Counter(r["verdict"] for r in rs)),
        }
    thresholds = {}
    bull = [r for r in dirr if r.get("regime") == "BULL_TREND"
            and r.get("direction") == "LONG"]
    for t in THRESHOLDS:
        kept = [r for r in dirr if r["rr_tp2"] >= t]
        bull_kept = sum(1 for r in bull if r["rr_tp2"] >= t)
        thresholds[str(t)] = {
            "kept": len(kept), "killed": len(dirr) - len(kept),
            "kept_cells": sorted({f"{r.get('regime')}|{r.get('direction')}" for r in kept}),
            "bull_long_n": len(bull), "bull_long_kept": bull_kept,
            "bull_long_killed": len(bull) - bull_kept,
        }
    if not dirr:
        verdict = "NO_DIRECTIONAL_DATA"
    elif template:
        verdict = "RR_TEMPLATE_CONSTANT_PAYOFF_GATE_REJECTED"
    elif bull and all(v["bull_long_killed"] * 2 >= len(bull)
                      for v in thresholds.values() if v["killed"] >= 1) \
            and any(v["killed"] >= 1 for v in thresholds.values()):
        verdict = "RR_VARIES_BUT_THRESHOLDS_KILL_BULL_CELL_NO_K"
    else:
        verdict = "RR_DISCRIMINATES_QUEUE_K_SPEC"
    return {
        "directional_n": len(dirr),
        "unique_rr_values": dict(sorted(collections.Counter(
            r["rr_tp2"] for r in dirr).items())),
        "cells": cell_out, "thresholds": thresholds,
        "template_constant": template and bool(dirr),
        "verdict": verdict,
    }

def selftest():
    base = {"verdict": "WAIT", "regime": "SIDEWAYS_RANGE", "direction": "SHORT"}
    rows = [dict(base, rr_tp2=1.77, stop_atr=3.0), dict(base, rr_tp2=1.77, stop_atr=3.5),
            dict(base, regime="BULL_TREND", direction="LONG", rr_tp2=1.65, stop_atr=2.0),
            {"verdict": "STAND ASIDE", "rr_tp2": 0.0}]
    a = audit(rows)
    assert a["directional_n"] == 3 and a["template_constant"], a
    rows2 = [dict(base, rr_tp2=v) for v in (1.2, 1.9, 2.6)]
    assert not audit(rows2)["template_constant"]
    assert audit(rows2)["verdict"] == "RR_DISCRIMINATES_QUEUE_K_SPEC"
    assert audit([])["verdict"] == "NO_DIRECTIONAL_DATA"
    # cycle 55: rr varies in BEAR but thresholds kill most BULL longs
    rows3 = [dict(base, regime="BEAR_TREND", rr_tp2=v) for v in (1.79, 1.88, 2.63)]
    rows3 += [dict(base, regime="BULL_TREND", direction="LONG", rr_tp2=1.65)] * 4
    rows3 += [dict(base, regime="BULL_TREND", direction="LONG", rr_tp2=1.88)]
    a3 = audit(rows3)
    assert a3["verdict"] == "RR_VARIES_BUT_THRESHOLDS_KILL_BULL_CELL_NO_K", a3
    assert a3["thresholds"]["1.7"]["bull_long_killed"] == 4
    # bull rr high enough to survive thresholds -> queue verdict returns
    rows4 = [dict(base, regime="BEAR_TREND", rr_tp2=v) for v in (1.2, 1.9, 2.6)]
    rows4 += [dict(base, regime="BULL_TREND", direction="LONG", rr_tp2=2.1)] * 3
    assert audit(rows4)["verdict"] == "RR_DISCRIMINATES_QUEUE_K_SPEC"
    print("SELFTEST 6/6 PASS")

def parse_signals(text):
    # Cycle 173: one truncated tail line (kill mid-append) must degrade
    # to a counted skip, never crash CHECK; count stays visible.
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

def main():
    if "--selftest" in sys.argv:
        return selftest()
    rows, bad = parse_signals((J / "signals.jsonl").read_text())
    if bad:
        print(f"ALERT payoff_template_audit: {bad} unparsable signals.jsonl line(s) skipped")
    out = {"generated_utc": datetime.now(timezone.utc).isoformat(),
           "paper_unproven": True, "system": "MaFin-original", "k": 48,
           "spec": "plan/PDCA_CYCLE50_PREFLIGHT.md", "unparsable_lines": bad, **audit(rows)}
    (J / "PAYOFF_TEMPLATE_AUDIT.json").write_text(json.dumps(out, indent=1))
    lines = ["# MaFin-original — planned-RR payoff-template audit (cycle 50, non-K)",
             f"Directional verdicts: {out['directional_n']}; unique rr_tp2: "
             f"{out['unique_rr_values']}; verdict: **{out['verdict']}**", ""]
    for name, c in out["cells"].items():
        lines.append(f"- {name}: n={c['n']} rr={c['unique_rr']} stdev={c['rr_stdev']} "
                     f"breakeven win%={c['breakeven_win_pct']} "
                     f"stop_atr {c['stop_atr_min']}..{c['stop_atr_max']}")
    for t, v in out["thresholds"].items():
        lines.append(f"- RR>={t}: kept {v['kept']} killed {v['killed']} cells {v['kept_cells']} "
                     f"bull_long kept {v['bull_long_kept']}/{v['bull_long_n']}")
    lines.append("\nPaper only. MaFin-original edge NOT proven. No gate changed.")
    (J / "PAYOFF_TEMPLATE_AUDIT_AR.md").write_text("\n".join(lines) + "\n")
    print(f"PAYOFF_AUDIT n={out['directional_n']} unique_rr={list(out['unique_rr_values'])} "
          f"verdict={out['verdict']}")

if __name__ == "__main__":
    main()
