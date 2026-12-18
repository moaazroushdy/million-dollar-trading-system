#!/usr/bin/env python3
"""PDCA Cycle 22 — non-K audit v17 vs corrected v11 (K stays 35).
Frozen: PDCA_CYCLE22_PREFLIGHT.md. Validity gates abort on mismatch."""
import json, math, statistics as st, sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11
import pdca_v17_sim as v17mod

OUT = Path(__file__).parent


def trades_for(exit_n, bars_by, fund_by):
    cands = []
    for sym in v11.SYMS:
        cands += v17mod.candidates(sym, bars_by[sym], fund_by[sym], exit_n)
    trades, *_ = v11.run_portfolio(cands, 1.5)
    return sorted(trades, key=lambda t: t["entry_time"])


def cluster_se(trades):
    # cluster-robust SE of mean, clusters = ISO entry week
    rs = [t["net_r"] for t in trades]; n = len(rs); m = st.mean(rs)
    cl = defaultdict(float)
    for t in trades:
        wk = datetime.fromtimestamp(t["entry_time"] / 1000, timezone.utc).strftime("%G-W%V")
        cl[wk] += t["net_r"] - m
    g = len(cl)
    var = (g / (g - 1)) * sum(v * v for v in cl.values()) / (n * n)
    return math.sqrt(var), g


def summarize(trades, t_start, t_end):
    rs = [t["net_r"] for t in trades]; n = len(rs)
    total = sum(rs); e = st.mean(rs); sd = st.stdev(rs)
    se_naive = sd / math.sqrt(n)
    se_cl, weeks = cluster_se(trades)
    span_y = (t_end - t_start) / 1000 / (365.25 * 86400)
    thirds = []
    for k in range(3):
        lo = t_start + k * (t_end - t_start) / 3
        hi = t_start + (k + 1) * (t_end - t_start) / 3
        seg = [t for t in trades if lo <= t["entry_time"] < hi or (k == 2 and t["entry_time"] == hi)]
        thirds.append(dict(
            third=k + 1,
            from_utc=datetime.fromtimestamp(lo / 1000, timezone.utc).strftime("%Y-%m-%d"),
            to_utc=datetime.fromtimestamp(hi / 1000, timezone.utc).strftime("%Y-%m-%d"),
            n=len(seg), total_r=round(sum(t["net_r"] for t in seg), 3),
            e_r=round(st.mean([t["net_r"] for t in seg]), 4) if seg else None,
            long_r=round(sum(t["net_r"] for t in seg if t["direction"] == 1), 3),
            short_r=round(sum(t["net_r"] for t in seg if t["direction"] == -1), 3)))
    return dict(
        n=n, total_r=round(total, 3), e_r=round(e, 4), sd_r=round(sd, 4),
        se_naive=round(se_naive, 4), se_week_cluster=round(se_cl, 4),
        entry_weeks=weeks, e_over_se_cluster=round(e / se_cl, 3),
        ci95_cluster=[round(e - 1.96 * se_cl, 4), round(e + 1.96 * se_cl, 4)],
        span_years=round(span_y, 3), trades_per_year=round(n / span_y, 2),
        total_r_per_year=round(total / span_y, 3),
        long_n=sum(1 for t in trades if t["direction"] == 1),
        long_r=round(sum(t["net_r"] for t in trades if t["direction"] == 1), 3),
        short_n=sum(1 for t in trades if t["direction"] == -1),
        short_r=round(sum(t["net_r"] for t in trades if t["direction"] == -1), 3),
        thirds=thirds)


def main():
    bars_by, fund_by = {}, {}
    for sym in v11.SYMS:
        bars_by[sym], _ = v11.load_bars(sym)
        fund_by[sym] = v17mod.hybrid_funding(sym)
    base = trades_for(60, bars_by, fund_by)
    asym = trades_for({1: 30, -1: 60}, bars_by, fund_by)
    bt, at = sum(t["net_r"] for t in base), sum(t["net_r"] for t in asym)
    print("validity v11", len(base), round(bt, 3), round(bt / len(base), 4))
    print("validity v17", len(asym), round(at, 3), round(at / len(asym), 4))
    assert len(base) == 69 and abs(bt - 27.918) < 0.01
    assert len(asym) == 87 and abs(at - 33.841) < 0.01
    t_start = min(t["entry_time"] for t in base + asym)
    t_end = max(t["exit_time"] for t in base + asym)
    s_base, s_asym = summarize(base, t_start, t_end), summarize(asym, t_start, t_end)
    e_diff = s_asym["e_r"] - s_base["e_r"]
    se_diff = math.sqrt(s_base["se_week_cluster"] ** 2 + s_asym["se_week_cluster"] ** 2)
    checks = dict(
        a_total_per_year_higher=s_asym["total_r_per_year"] > s_base["total_r_per_year"],
        b_positive_thirds_ge2=sum(1 for x in s_asym["thirds"] if x["total_r"] > 0) >= 2,
        c_e_diff_within_1se=abs(e_diff) < se_diff)
    result = dict(cycle=22, k=35, kind="non-K audit, no adoption",
                  sample_from_utc=datetime.fromtimestamp(t_start / 1000, timezone.utc).isoformat(),
                  sample_to_utc=datetime.fromtimestamp(t_end / 1000, timezone.utc).isoformat(),
                  v11_champion=s_base, v17_rejected=s_asym,
                  e_diff=round(e_diff, 4), se_diff_indep_approx=round(se_diff, 4),
                  frozen_checks=checks,
                  support_total_per_year_co_primary=all(checks.values()))
    (OUT / "PDCA_CYCLE22_RESULTS.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
