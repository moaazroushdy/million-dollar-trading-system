#!/usr/bin/env python3
"""Cycle 16 non-K audit: bootstrap/subperiod uncertainty of v11 Stage A.
Frozen spec: PDCA_CYCLE16_PREFLIGHT.md. K unchanged (31). Paper only."""
import json, math, random, statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
d = json.loads((ROOT / "PDCA_V11_STAGE_A_RESULTS.json").read_text())
trades = sorted(d["trades_1_5x"], key=lambda t: t["entry_time"])
r = [t["net_r"] for t in trades]
n = len(r); total = sum(r); E = total / n
assert n == 69 and abs(total - 29.72) < 0.01 and abs(E - 0.4307) < 1e-3, (n, total, E)
print(f"validity OK n={n} total={total:+.4f} E={E:+.4f}")

def pct(xs, q):
    xs = sorted(xs); i = min(len(xs) - 1, max(0, int(q * len(xs)))); return xs[i]

def boot_stats(means):
    return {"ci90": [round(pct(means, .05), 4), round(pct(means, .95), 4)],
            "ci95": [round(pct(means, .025), 4), round(pct(means, .975), 4)],
            "p_E_le_0": round(sum(m <= 0 for m in means) / len(means), 4),
            "p_E_lt_0.15": round(sum(m < 0.15 for m in means) / len(means), 4),
            "median_E": round(pct(means, .5), 4)}

rng = random.Random(20261218)
iid = [sum(rng.choice(r) for _ in range(n)) / n for _ in range(20000)]

weeks = defaultdict(list)
for t in trades:
    dt = datetime.fromtimestamp(t["entry_time"] / 1000, tz=timezone.utc)
    weeks[dt.isocalendar()[:2]].append(t["net_r"])
blocks = list(weeks.values())
block = []
for _ in range(20000):
    s = c = 0
    for _ in range(len(blocks)):
        b = rng.choice(blocks); s += sum(b); c += len(b)
    block.append(s / c)

def sub(k):
    out = []
    for i in range(k):
        seg = r[i * n // k:(i + 1) * n // k]
        out.append({"n": len(seg), "total": round(sum(seg), 3),
                    "E": round(sum(seg) / len(seg), 4)})
    return out

desc = sorted(r, reverse=True)
topk = {str(k): round((total - sum(desc[:k])) / (n - k), 4) for k in range(1, 6)}
loso = {}
for sym in sorted({t["symbol"] for t in trades}):
    seg = [t["net_r"] for t in trades if t["symbol"] != sym]
    loso[sym] = round(sum(seg) / len(seg), 4)
dirs = {}
for name, dd in (("long", 1), ("short", -1)):
    seg = [t["net_r"] for t in trades if t["direction"] == dd]
    dirs[name] = {"n": len(seg), "total": round(sum(seg), 3),
                  "E": round(sum(seg) / len(seg), 4)}

sd = statistics.stdev(r)
n_ci = (1.96 * sd / E) ** 2
n_pow = ((1.645 + 0.842) * sd / E) ** 2
per_year = 69 / 746 * 365.25
res = {
    "cycle": 16, "K": 31, "audit_only": True,
    "n": n, "total_pod_r": round(total, 4), "E": round(E, 4),
    "sd": round(sd, 4), "se_iid": round(sd / math.sqrt(n), 4),
    "iid_bootstrap": boot_stats(iid),
    "week_block_bootstrap": {**boot_stats(block), "weeks": len(blocks)},
    "chronological_halves": sub(2), "chronological_thirds": sub(3),
    "topk_removal_E": topk, "leave_one_symbol_out_E": loso,
    "loso_min": min(loso.values()), "loso_max": max(loso.values()),
    "direction": dirs,
    "n_for_95ci_lower_gt_0": round(n_ci), "n_for_80pct_power": round(n_pow),
    "trades_per_year_stageA": round(per_year, 1),
    "years_for_200_at_stageA_rate": round(200 / per_year, 1),
    "years_for_n_ci_at_stageA_rate": round(n_ci / per_year, 1),
}
fragile = (res["week_block_bootstrap"]["p_E_le_0"] > 0.10
           or any(s["E"] < 0 for s in res["chronological_thirds"])
           or res["loso_min"] < 0)
res["classification"] = "FRAGILE" if fragile else "STABLE-BUT-SMALL"
(ROOT / "PDCA_CYCLE16_RESULTS.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
