#!/usr/bin/env python3
"""Cycle 35: v17 reproduction + robustness + K38/K39 frozen POCs.
Preflight: plan/PDCA_CYCLE35_PREFLIGHT.md (frozen before run).
Mined 746d window: kill/validation only, never edge proof."""
import json, random, statistics as st, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11
import pdca_v17_sim as v17

OUT = Path(__file__).parent


def candidates_general(sym, bars, funding, entry_n, exit_n, partial_2r=False):
    atr = v11.atr_wilder(bars)
    hi = [b[2] for b in bars]; lo = [b[3] for b in bars]
    out = []; i = entry_n
    while i < len(bars) - 1:
        if atr[i] is None or atr[i] <= 0:
            i += 1; continue
        direction = 0
        if bars[i][4] > max(hi[i-entry_n:i]): direction = 1
        elif bars[i][4] < min(lo[i-entry_n:i]): direction = -1
        if not direction:
            i += 1; continue
        entry_i = i + 1
        entry = bars[entry_i][1]; R = 2 * atr[i]
        stop = entry - direction * R
        be = entry  # breakeven after partial
        partial_i = None
        exit_i = exit_px = reason = None
        mae = mfe = 0.0
        j = entry_i
        while j < len(bars) and j < entry_i + 270:
            b = bars[j]
            fav = direction * ((b[2] if direction == 1 else b[3]) - entry) / R
            adv = direction * ((b[3] if direction == 1 else b[2]) - entry) / R
            mfe = max(mfe, fav); mae = min(mae, adv)
            cur_stop = be if partial_i is not None else stop
            # adverse-first: stop checked before partial/channel
            if direction == 1 and b[3] <= cur_stop:
                exit_px = min(cur_stop, b[1]) if b[1] < cur_stop else cur_stop
                reason = "STOP_GAP" if b[1] < cur_stop else ("BE_STOP" if partial_i is not None else "STOP")
                exit_i = j; break
            if direction == -1 and b[2] >= cur_stop:
                exit_px = max(cur_stop, b[1]) if b[1] > cur_stop else cur_stop
                reason = "STOP_GAP" if b[1] > cur_stop else ("BE_STOP" if partial_i is not None else "STOP")
                exit_i = j; break
            if partial_2r and partial_i is None and fav >= 2.0:
                partial_i = j
            en = exit_n[direction]
            if j >= en:
                if direction == 1 and b[3] <= min(lo[j-en:j]):
                    exit_px = min(lo[j-en:j]); reason = "CHANNEL"; exit_i = j; break
                if direction == -1 and b[2] >= max(hi[j-en:j]):
                    exit_px = max(hi[j-en:j]); reason = "CHANNEL"; exit_i = j; break
            j += 1
        if exit_i is None:
            exit_i = min(entry_i + 270, len(bars) - 1)
            exit_px = bars[exit_i][4]
            reason = "TIME45D" if exit_i == entry_i + 270 else "END_DATA"
        gross_r = direction * (exit_px - entry) / R
        stop_pct = R / entry
        t0, t1 = bars[entry_i][0], bars[exit_i][0]
        if partial_i is not None:
            # 50% banked at +2R, 50% remainder; funding split by leg time
            tp = bars[partial_i][0]
            gross_r = 0.5 * 2.0 + 0.5 * gross_r
            fund_r = 0.5 * sum(-direction * fr / stop_pct for ft, fr in funding if t0 <= ft <= tp) \
                   + 0.5 * sum(-direction * fr / stop_pct for ft, fr in funding if t0 <= ft <= t1)
            reason = reason + "+PARTIAL2R"
        else:
            fund_r = sum(-direction * fr / stop_pct for ft, fr in funding if t0 <= ft <= t1)
        out.append(dict(symbol=sym, direction=direction, entry_time=t0,
                        exit_time=t1, entry=entry, stop=stop, exit=exit_px,
                        reason=reason, gross_r=gross_r, stop_pct=stop_pct,
                        funding_r=fund_r, bars_held=exit_i - entry_i,
                        mae_r=round(mae, 3), mfe_r=round(mfe, 3)))
        i = exit_i + 1
    return out


def evaluate(cands, K):
    out = {}
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = v11.run_portfolio(cands, mult)
        s = v11.stats(trades)
        s["dsr_true_k"] = v11.dsr(trades, K=K)
        s.update(skipped_correlation=sk_c, pod_disabled=dis, pod_halved=halv)
        if mult == 1.5:
            out["trades"] = trades
        out[str(mult)] = s
    return out


def robustness(trades):
    rs = [t["net_r"] for t in trades]
    # week-block bootstrap
    by_week = defaultdict(list)
    for t in trades:
        wk = datetime.fromtimestamp(t["entry_time"] / 1000, timezone.utc).strftime("%G-W%V")
        by_week[wk].append(t["net_r"])
    weeks = list(by_week.values())
    rng = random.Random(35)
    n = len(trades); means = []
    for _ in range(20000):
        sample = []
        while len(sample) < n:
            sample += rng.choice(weeks)
        means.append(st.mean(sample[:n]))
    means.sort()
    thirds = []
    ordered = sorted(trades, key=lambda x: x["entry_time"])
    for k in range(3):
        part = ordered[k * len(ordered) // 3:(k + 1) * len(ordered) // 3]
        thirds.append(dict(trades=len(part), total_r=round(sum(t["net_r"] for t in part), 3),
                           e_r=round(st.mean(t["net_r"] for t in part), 4)))
    per = {}
    for sym in v11.SYMS:
        tt = [t for t in trades if t["symbol"] == sym]
        if tt:
            per[sym] = dict(trades=len(tt), total_r=round(sum(t["net_r"] for t in tt), 3))
    return dict(
        bootstrap_week_block=dict(p_e_le_0=round(sum(1 for m in means if m <= 0) / len(means), 4),
                                  ci95=[round(means[int(0.025 * len(means))], 4),
                                        round(means[int(0.975 * len(means))], 4)],
                                  weeks=len(weeks)),
        thirds=thirds, per_symbol=per,
        worst_cell=min((v["total_r"] for v in per.values()), default=None),
        top1_share_of_total=round(max(rs) / sum(rs), 4) if sum(rs) > 0 else None)


def main():
    bars_by, fund_by = {}, {}
    for sym in v11.SYMS:
        bars_by[sym], _ = v11.load_bars(sym)
        fund_by[sym] = v17.hybrid_funding(sym)

    def cands(entry_n, exit_n, partial=False):
        c = []
        for sym in v11.SYMS:
            c += candidates_general(sym, bars_by[sym], fund_by[sym], entry_n, exit_n, partial)
        return c

    # validity: general engine at v11 params must reproduce 69/+27.918
    val = evaluate(cands(120, {1: 60, -1: 60}), K=37)["1.5"]
    print("validity v11 params:", val["trades"], val["total_r"], val["e_r"], flush=True)
    assert val["trades"] == 69 and abs(val["total_r"] - 27.918) < 0.01, val

    base = evaluate(cands(120, {1: 30, -1: 60}), K=37)
    b = base["1.5"]
    print("v17 reproduction:", b["trades"], b["total_r"], b["e_r"], b["pf"], b["payoff"], b["max_dd_r"], flush=True)
    repro_ok = (b["trades"] == 87 and abs(b["total_r"] - 33.841) < 0.01
                and abs(b["e_r"] - 0.389) < 0.001 and abs(b["max_dd_r"] - 6.036) < 0.01)

    sens = {}
    for label, en in [("long25_short60", {1: 25, -1: 60}), ("long35_short60", {1: 35, -1: 60}),
                      ("long30_short50", {1: 30, -1: 50}), ("long30_short70", {1: 30, -1: 70})]:
        s = evaluate(cands(120, en), K=37)["1.5"]
        sens[label] = {k: s[k] for k in ("trades", "total_r", "e_r", "pf", "payoff", "max_dd_r", "top3_removal_e")}
        print("sensitivity", label, sens[label], flush=True)

    k38 = evaluate(cands(60, {1: 15, -1: 30}), K=38)
    k39 = evaluate(cands(120, {1: 30, -1: 60}, partial=True), K=39)
    for name, ev, min_fills in [("K38", k38, 120), ("K39", k39, 60)]:
        s = ev["1.5"]
        print(name, s["trades"], s["total_r"], s["e_r"], s["pf"], s["payoff"], s["max_dd_r"], s["top3_removal_e"], flush=True)

    def bars(ev, min_fills):
        s = ev["1.5"]
        checks = dict(total_ge_33_841=s["total_r"] >= 33.841, e_ge_0_389=s["e_r"] >= 0.389,
                      pf_ge_1_5=(s["pf"] or 0) >= 1.5, payoff_ge_4=(s["payoff"] or 0) >= 4.0,
                      maxdd_le_6_036=s["max_dd_r"] <= 6.036,
                      top3_ge_m0_169=s["top3_removal_e"] >= -0.169,
                      fills_ge_min=s["trades"] >= min_fills)
        return checks, all(checks.values())

    c38, a38 = bars(k38, 120)
    c39, a39 = bars(k39, 60)
    result = dict(
        cycle=35, k_after=39,
        validity_v11=dict(trades=val["trades"], total_r=val["total_r"], e_r=val["e_r"]),
        v17_reproduction_ok=repro_ok,
        v17={k: v for k, v in base.items() if k != "trades"},
        v17_robustness=robustness(base["trades"]),
        sensitivity_only=sens,
        k38_faster_donchian60=dict(stats={k: v for k, v in k38.items() if k != "trades"},
                                   robustness=robustness(k38["trades"]),
                                   checks=c38, poc_passed=a38),
        k39_partial2r=dict(stats={k: v for k, v in k39.items() if k != "trades"},
                           robustness=robustness(k39["trades"]),
                           checks=c39, poc_passed=a39),
        verdict="backtest-positive is NOT edge-proven; forward Stage B v17 0/200 decides")
    (OUT / "PDCA_CYCLE35_RESULTS.json").write_text(json.dumps(result, indent=1))
    print("K38 checks", c38, "POC", a38)
    print("K39 checks", c39, "POC", a39)
    print(json.dumps(result["v17_robustness"], indent=1))


if __name__ == "__main__":
    main()
