#!/usr/bin/env python3
"""Candidate funnel ledger (cycle 47, non-K diagnostic, read-only).

Per-regime supply funnel for MaFin-original: how many verdicts reach the
optimizer with candidates, which sources/sides generate, what binds.
Serves K40 (bull cell) / K46 supply diagnosis. Changes no gate, alert,
equity or strategy. Paper only, edge NOT proven.
"""
import collections, json, statistics, sys
from datetime import datetime, timezone
from pathlib import Path

J = Path(__file__).resolve().parent

def funnel(rows, load_signal):
    regimes = {}
    for r in rows:
        reg = r.get("regime") or "UNKNOWN"
        d = regimes.setdefault(reg, {
            "verdicts": 0, "cand_zero": 0, "cand_pos": 0, "cand_missing_telemetry": 0,
            "vetoes": collections.Counter(), "binding": collections.Counter(),
            "sources": collections.Counter(), "sides": collections.Counter(),
            "jayce_bias": collections.Counter(), "gemini_mode": collections.Counter(),
            "ker": []})
        d["verdicts"] += 1
        try:
            cons = (load_signal(r) or {}).get("consensus") or {}
        except Exception:
            cons = {}
        tel = cons.get("optimizer_telemetry") or {}
        k = tel.get("candidates_evaluated")
        if k is None:
            d["cand_missing_telemetry"] += 1
        elif k == 0:
            d["cand_zero"] += 1
        else:
            d["cand_pos"] += 1
        for v in tel.get("vetoes") or []:
            d["vetoes"][str(v).split("(")[0].strip()] += 1
        for b in tel.get("binding_constraints") or []:
            d["binding"][str(b)] += 1
        for a in tel.get("candidate_audit") or []:
            d["sources"][str(a.get("source"))] += 1
            d["sides"][str(a.get("side"))] += 1
        if cons.get("jayce_bias"):
            d["jayce_bias"][str(cons["jayce_bias"])] += 1
        if cons.get("gemini_mode"):
            d["gemini_mode"][str(cons["gemini_mode"])] += 1
        if isinstance(cons.get("gemini_ker"), (int, float)):
            d["ker"].append(float(cons["gemini_ker"]))
    out = {}
    for reg, d in sorted(regimes.items()):
        ker = d.pop("ker")
        out[reg] = {
            "verdicts": d["verdicts"], "cand_zero": d["cand_zero"],
            "cand_pos": d["cand_pos"],
            "cand_pos_pct": round(100.0 * d["cand_pos"] / d["verdicts"], 1) if d["verdicts"] else None,
            "cand_missing_telemetry": d["cand_missing_telemetry"],
            "vetoes": dict(d["vetoes"]), "binding": dict(d["binding"]),
            "sources": dict(d["sources"]), "sides": dict(d["sides"]),
            "jayce_bias": dict(d["jayce_bias"]), "gemini_mode": dict(d["gemini_mode"]),
            "ker_median": round(statistics.median(ker), 3) if ker else None,
            "ker_ge_032": sum(1 for x in ker if x >= 0.32),
            "ker_ge_045": sum(1 for x in ker if x >= 0.45),
            "ker_n": len(ker)}
    return out

def selftest():
    sig = {
        "a": {"consensus": {"jayce_bias": "bearish", "gemini_mode": "TREND", "gemini_ker": 0.5,
              "optimizer_telemetry": {"candidates_evaluated": 0, "vetoes": [],
              "binding_constraints": ["NO_ELIGIBLE_CANDIDATES_OR_BUDGET"], "candidate_audit": []}}},
        "b": {"consensus": {"jayce_bias": "bearish", "gemini_mode": "WATCH", "gemini_ker": 0.1,
              "optimizer_telemetry": {"candidates_evaluated": 2, "vetoes": ["X(1)"],
              "binding_constraints": ["BELOW_MIN_NET_LCB"],
              "candidate_audit": [{"source": "squeeze_brk", "side": "SHORT"}]}}},
        "c": {"consensus": {}}}
    rows = [{"regime": "BULL_TREND", "signal_file": "a"},
            {"regime": "SIDEWAYS_RANGE", "signal_file": "b"},
            {"regime": "BULL_TREND", "signal_file": "c"}]
    f = funnel(rows, lambda r: sig[r["signal_file"]])
    assert f["BULL_TREND"]["verdicts"] == 2 and f["BULL_TREND"]["cand_zero"] == 1
    assert f["BULL_TREND"]["cand_missing_telemetry"] == 1
    assert f["BULL_TREND"]["ker_ge_045"] == 1 and f["BULL_TREND"]["jayce_bias"] == {"bearish": 1}
    assert f["SIDEWAYS_RANGE"]["cand_pos"] == 1 and f["SIDEWAYS_RANGE"]["cand_pos_pct"] == 100.0
    assert f["SIDEWAYS_RANGE"]["sources"] == {"squeeze_brk": 1}
    assert f["SIDEWAYS_RANGE"]["vetoes"] == {"X": 1}
    print("SELFTEST 6/6 PASS")

def main():
    if "--selftest" in sys.argv:
        return selftest()
    rows = [json.loads(l) for l in (J / "signals.jsonl").read_text().splitlines() if l.strip()]
    f = funnel(rows, lambda r: json.loads(Path(r["signal_file"]).read_text()))
    payload = {"generated_utc": datetime.now(timezone.utc).isoformat(),
               "paper_unproven": True, "system": "MaFin-original",
               "verdicts_total": len(rows), "regimes": f,
               "verdict": "DIAGNOSTIC_ONLY_EDGE_NOT_PROVEN"}
    (J / "CANDIDATE_FUNNEL.json").write_text(json.dumps(payload, indent=1))
    lines = ["# Candidate funnel — MaFin-original (diagnostic, paper, edge NOT proven)", ""]
    for reg, d in f.items():
        lines.append(f"- {reg}: {d['verdicts']} verdicts, candidates>0 in {d['cand_pos']} "
                     f"({d['cand_pos_pct']}%), zero in {d['cand_zero']}; sources {d['sources']}; "
                     f"jayce {d['jayce_bias']}; KER med {d['ker_median']} "
                     f"(>=0.45: {d['ker_ge_045']}/{d['ker_n']})")
    (J / "CANDIDATE_FUNNEL_AR.md").write_text("\n".join(lines) + "\n")
    bull = f.get("BULL_TREND", {})
    print(f"CANDIDATE_FUNNEL bull_cand_pos={bull.get('cand_pos')}/{bull.get('verdicts')} "
          f"verdict=DIAGNOSTIC_ONLY_EDGE_NOT_PROVEN")

if __name__ == "__main__":
    main()
