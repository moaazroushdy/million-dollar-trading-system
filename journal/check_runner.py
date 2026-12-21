#!/usr/bin/env python3
"""PDCA CHECK suite runner (cycle 56, non-K tooling).

One entry point for the frozen CHECK order (PDCA_LOOP.md). Order matters:
journal_integrity must precede check_status (cycle 43) or check_status
reads a cycle-old integrity file and a runner regression stays masked.
derivatives_data_audit is weekly and intentionally excluded.
Writes only CHECK_SUITE.json/.md beside itself. Paper only.
Exit nonzero if any step fails — never silent green.
"""
import argparse, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

STEPS = [
    "turtle_v17_shadow", "journal_integrity", "check_status",
    "timing_outcomes", "wait_counterfactual", "v17_proximity",
    "stage_b_pacing", "k40_bull_cell", "k46_pivot_shadow",
    "candidate_funnel", "k48_bias_shadow", "payoff_template_audit",
    "supply_pacing", "pivot_margin_audit",
]
TIMEOUT_S = 300


def run_steps(steps, root: Path, runner=subprocess.run) -> list:
    results = []
    for name in steps:
        cmd = [sys.executable, str(root / f"{name}.py")]
        try:
            p = runner(cmd, capture_output=True, text=True,
                       timeout=TIMEOUT_S)
            lines = [l for l in (p.stdout or "").splitlines() if l.strip()]
            results.append({"step": name, "exit": p.returncode,
                            "last_line": lines[-1][:300] if lines else "",
                            "stderr_tail": (p.stderr or "")[-300:]})
        except subprocess.TimeoutExpired:
            results.append({"step": name, "exit": None,
                            "last_line": "", "stderr_tail": "TIMEOUT"})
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
    ok.append(("derivatives_weekly_excluded",
               "derivatives_data_audit" not in STEPS))

    class Fake:
        def __init__(self, rc, out):
            self.returncode, self.stdout, self.stderr = rc, out, ""
    seq = iter([Fake(0, "a\nOK1"), Fake(3, "boom"), Fake(0, "OK3")])
    res = run_steps(["s1", "s2", "s3"], Path("."),
                    runner=lambda *a, **k: next(seq))
    ok.append(("failure_recorded_not_masked",
               [r["exit"] for r in res] == [0, 3, 0]
               and res[0]["last_line"] == "OK1"))

    def timeout_runner(*a, **k):
        raise subprocess.TimeoutExpired(cmd="x", timeout=1)
    res = run_steps(["s1"], Path("."), runner=timeout_runner)
    ok.append(("timeout_recorded", res[0]["exit"] is None))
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
    suite = {"generated_utc": datetime.now(timezone.utc).isoformat(),
             "paper_unproven": True, "steps": results,
             "failed": failed,
             "excluded_weekly": ["derivatives_data_audit"],
             "verdict": "ALL_GREEN" if not failed else "STEP_FAILURE"}
    (root / "CHECK_SUITE.json").write_text(json.dumps(suite, indent=1))
    md = ["# مجموعة فحص PDCA — CHECK SUITE (ورقي / غير مثبت)",
          f"- توليد: {suite['generated_utc']}",
          f"- الحكم: {suite['verdict']} — فشل: {failed or 'لا شيء'}",
          "- مستبعد أسبوعي: derivatives_data_audit"]
    md += [f"- {r['step']}: exit={r['exit']} {r['last_line'][:160]}"
           for r in results]
    (root / "CHECK_SUITE_AR.md").write_text("\n".join(md) + "\n")
    print(f"CHECK_SUITE steps={len(results)} failed={failed} "
          f"verdict={suite['verdict']}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
