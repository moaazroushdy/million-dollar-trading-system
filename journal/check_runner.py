#!/usr/bin/env python3
"""PDCA CHECK suite runner (cycle 56, non-K tooling).

One entry point for the frozen CHECK order (PDCA_LOOP.md). Order matters:
journal_integrity must precede check_status (cycle 43) or check_status
reads a cycle-old integrity file and a runner regression stays masked.
derivatives_data_audit is weekly and intentionally excluded.
Writes only CHECK_SUITE.json/.md beside itself. Paper only.
Exit nonzero if any step fails — never silent green.
"""
import argparse, json, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

STEPS = [
    "turtle_v17_paper", "journal_integrity", "check_status",
    "timing_outcomes", "wait_counterfactual", "v17_proximity",
    "stage_b_pacing", "k40_bull_cell", "k46_pivot_shadow",
    "candidate_funnel", "k48_bias_shadow", "payoff_template_audit",
    "supply_pacing", "pivot_margin_audit",
    # Cycle 162: gap_ledger (cycle 161) last — permanent slot loss must
    # be visible every CHECK, not only when run manually.
    "gap_ledger",
]
TIMEOUT_S = 300


def run_steps(steps, root: Path, runner=subprocess.run) -> list:
    results = []
    for name in steps:
        cmd = [sys.executable, str(root / f"{name}.py")]
        t0 = time.monotonic()
        try:
            p = runner(cmd, capture_output=True, text=True,
                       timeout=TIMEOUT_S)
            lines = [l for l in (p.stdout or "").splitlines() if l.strip()]
            alerts = [l[:500] for l in lines
                      if "🐢" in l or "ALERT" in l]
            # Cycle 60: check_status is the designated alert surface
            # (cycle 43) but prints JSON with lowercase "alerts" — the
            # 🐢/ALERT line filter never captured it, so the suite
            # headline read alerts=0/ALL_GREEN over real alerts.
            # Forward JSON alerts from check_status ONLY;
            # journal_integrity JSON alerts carry legacy pollution
            # (cycle 39/41) and stay unforwarded.
            if name == "check_status":
                for l in lines:
                    try:
                        obj = json.loads(l)
                    except (ValueError, TypeError):
                        continue
                    if isinstance(obj, dict):
                        alerts += [f"check_status: {a}"[:500]
                                   for a in obj.get("alerts") or []
                                   if isinstance(a, str)]
            results.append({"step": name, "exit": p.returncode,
                            "duration_s": round(time.monotonic() - t0, 2),
                            "last_line": lines[-1][:300] if lines else "",
                            "alert_lines": alerts,
                            "stderr_tail": (p.stderr or "")[-300:]})
        except subprocess.TimeoutExpired:
            results.append({"step": name, "exit": None, "last_line": "",
                            "duration_s": round(time.monotonic() - t0, 2),
                            "alert_lines": [], "stderr_tail": "TIMEOUT"})
    return results


def selftest() -> int:
    ok = []
    idx = {s: i for i, s in enumerate(STEPS)}
    ok.append(("integrity_before_check_status",
               idx["journal_integrity"] < idx["check_status"]))
    ok.append(("k40_k46_funnel_k48_chain",
               idx["k40_bull_cell"] < idx["k46_pivot_shadow"]
               < idx["candidate_funnel"] < idx["k48_bias_shadow"]
               < idx["payoff_template_audit"] < idx["supply_pacing"]
               < idx["pivot_margin_audit"]))
    ok.append(("no_duplicates", len(STEPS) == len(set(STEPS))))
    ok.append(("paper_first_and_no_shadow",
               STEPS[0] == "turtle_v17_paper"
               and "turtle_v17_shadow" not in STEPS))
    ok.append(("derivatives_weekly_excluded",
               "derivatives_data_audit" not in STEPS))
    ok.append(("gap_ledger_last_after_integrity",
               STEPS[-1] == "gap_ledger"
               and idx["journal_integrity"] < idx["gap_ledger"]
               and len(STEPS) == 15))

    class Fake:
        def __init__(self, rc, out):
            self.returncode, self.stdout, self.stderr = rc, out, ""
    seq = iter([Fake(0, "a\nOK1"), Fake(3, "boom"), Fake(0, "OK3")])
    res = run_steps(["s1", "s2", "s3"], Path("."),
                    runner=lambda *a, **k: next(seq))
    ok.append(("failure_recorded_not_masked",
               [r["exit"] for r in res] == [0, 3, 0]
               and res[0]["last_line"] == "OK1"))
    seq2 = iter([Fake(0, "🐢 دخلة PAPER v17 test\nSTATUS {}")])
    res2 = run_steps(["turtle_v17_paper"], Path("."),
                     runner=lambda *a, **k: next(seq2))
    ok.append(("alert_lines_captured",
               len(res2[0]["alert_lines"]) == 1
               and "دخلة" in res2[0]["alert_lines"][0]))

    def timeout_runner(*a, **k):
        raise subprocess.TimeoutExpired(cmd="x", timeout=1)
    res = run_steps(["s1"], Path("."), runner=timeout_runner)
    ok.append(("timeout_recorded", res[0]["exit"] is None))
    ok.append(("duration_recorded",
               all(isinstance(r.get("duration_s"), float) and r["duration_s"] >= 0
                   for r in res2 + res)))
    # Cycle 60: JSON alert forwarding, check_status only.
    seq3 = iter([Fake(0, '{"alerts": ["cov low", "lag high"]}'),
                 Fake(0, '{"alerts": ["legacy LOW_COVERAGE"]}'),
                 Fake(0, 'not json {"alerts": [}\n{"alerts": []}')])
    res3 = run_steps(["check_status", "journal_integrity", "check_status"],
                     Path("."), runner=lambda *a, **k: next(seq3))
    ok.append(("check_status_json_alerts_captured",
               res3[0]["alert_lines"] == ["check_status: cov low",
                                          "check_status: lag high"]))
    ok.append(("integrity_json_alerts_not_forwarded",
               res3[1]["alert_lines"] == []))
    ok.append(("malformed_and_empty_alerts_ignored",
               res3[2]["alert_lines"] == []))
    for name, passed in ok:
        print(f"SELFTEST {name} {'PASS' if passed else 'FAIL'}")
    print(f"SELFTEST {sum(p for _, p in ok)}/{len(ok)}")
    return 0 if all(p for _, p in ok) else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.dry_run:
        print("CHECK_SUITE_ORDER " + " -> ".join(STEPS))
        return 0
    root = Path(__file__).parent
    results = run_steps(STEPS, root)
    failed = [r["step"] for r in results if r["exit"] != 0]
    slowest = max(results, key=lambda r: r["duration_s"], default=None)
    suite = {"generated_utc": datetime.now(timezone.utc).isoformat(),
             "paper_unproven": True, "steps": results,
             "total_s": round(sum(r["duration_s"] for r in results), 2),
             "slowest_step": ({"step": slowest["step"],
                               "duration_s": slowest["duration_s"]}
                              if slowest else None),
             "failed": failed,
             "alerts": [a for r in results for a in r["alert_lines"]],
             "excluded_weekly": ["derivatives_data_audit"],
             "verdict": ("STEP_FAILURE" if failed else
                         "GREEN_WITH_ALERTS"
                         if any(r["alert_lines"] for r in results)
                         else "ALL_GREEN")}
    (root / "CHECK_SUITE.json").write_text(json.dumps(suite, indent=1))
    md = ["# مجموعة فحص PDCA — CHECK SUITE (ورقي / غير مثبت)",
          f"- توليد: {suite['generated_utc']}",
          f"- الحكم: {suite['verdict']} — فشل: {failed or 'لا شيء'}",
          f"- المدة الكلية: {suite['total_s']}s — الأبطأ: "
          f"{suite['slowest_step']['step']} {suite['slowest_step']['duration_s']}s",
          "- مستبعد أسبوعي: derivatives_data_audit"]
    md += [f"- {r['step']}: exit={r['exit']} {r['duration_s']}s {r['last_line'][:160]}"
           for r in results]
    md += [f"- تنبيه: {a}" for a in suite["alerts"]]
    (root / "CHECK_SUITE_AR.md").write_text("\n".join(md) + "\n")
    print(f"CHECK_SUITE steps={len(results)} failed={failed} "
          f"alerts={len(suite['alerts'])} verdict={suite['verdict']} "
          f"total_s={suite['total_s']} slowest="
          f"{suite['slowest_step']['step']}:{suite['slowest_step']['duration_s']}s")
    for a in suite["alerts"]:
        print(a)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
