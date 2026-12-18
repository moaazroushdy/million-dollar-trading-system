#!/usr/bin/env python3
"""PDCA Cycle 21 — v17 direction-asymmetric exit long30/short60 (K=35),
frozen PDCA_CYCLE21_PREFLIGHT.md. v11 identical + hybrid funding.
Validity: exit=60 hybrid must reproduce 69/+27.918/E+0.4046."""
import json, statistics as st, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11

OUT = Path(__file__).parent
CACHE = OUT / "funding_cache"


def hybrid_funding(sym):
    vis = [(int(t), float(r)) for t, r in
           json.loads((CACHE / f"{sym}_binance_vision.json").read_text())["rows"]]
    okx = [(int(t), float(r)) for t, r in
           json.loads((CACHE / f"{sym}.json").read_text())["rows"]]
    seam = okx[0][0]
    merged = dict((t, r) for t, r in vis if t < seam)
    merged.update(dict(okx))
    return sorted(merged.items())


def candidates(sym, bars, funding, exit_n):
    atr = v11.atr_wilder(bars)
    hi = [b[2] for b in bars]; lo = [b[3] for b in bars]
    out = []; i = 120
    while i < len(bars) - 1:
        if atr[i] is None or atr[i] <= 0:
            i += 1; continue
        direction = 0
        if bars[i][4] > max(hi[i-120:i]): direction = 1
        elif bars[i][4] < min(lo[i-120:i]): direction = -1
        if not direction:
            i += 1; continue
        entry_i = i + 1
        entry = bars[entry_i][1]; R = 2 * atr[i]
        stop = entry - direction * R
        exit_i = exit_px = reason = None
        mae = mfe = 0.0
        j = entry_i
        while j < len(bars) and j < entry_i + 270:
            b = bars[j]
            fav = direction * ((b[2] if direction == 1 else b[3]) - entry) / R
            adv = direction * ((b[3] if direction == 1 else b[2]) - entry) / R
            mfe = max(mfe, fav); mae = min(mae, adv)
            if direction == 1 and b[3] <= stop:
                exit_px = min(stop, b[1]) if b[1] < stop else stop
                reason = "STOP_GAP" if b[1] < stop else "STOP"; exit_i = j; break
            if direction == -1 and b[2] >= stop:
                exit_px = max(stop, b[1]) if b[1] > stop else stop
                reason = "STOP_GAP" if b[1] > stop else "STOP"; exit_i = j; break
            en = exit_n[direction] if isinstance(exit_n, dict) else exit_n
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
        fund_r = sum(-direction * fr / stop_pct
                     for ft, fr in funding if t0 <= ft <= t1)
        out.append(dict(symbol=sym, direction=direction, entry_time=t0,
                        exit_time=t1, entry=entry, stop=stop, exit=exit_px,
                        reason=reason, gross_r=gross_r, stop_pct=stop_pct,
                        funding_r=fund_r, bars_held=exit_i - entry_i,
                        mae_r=round(mae, 3), mfe_r=round(mfe, 3)))
        i = exit_i + 1
    return out


def timing(trades):
    return dict(
        bars_held_median=st.median(t["bars_held"] for t in trades),
        bars_held_mean=round(st.mean(t["bars_held"] for t in trades), 1),
        mae_r_median=round(st.median(t["mae_r"] for t in trades), 3),
        mfe_r_median=round(st.median(t["mfe_r"] for t in trades), 3),
        stop_exit_pct=round(100 * sum(1 for t in trades
                            if t["reason"].startswith("STOP")) / len(trades), 1),
        giveback_median_r=round(st.median(
            t["mfe_r"] - t["gross_r"] for t in trades if t["mfe_r"] > 0), 3))


def run(exit_n, bars_by, fund_by):
    cands = []
    for sym in v11.SYMS:
        cands += candidates(sym, bars_by[sym], fund_by[sym], exit_n)
    out = {}
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = v11.run_portfolio(cands, mult)
        s = v11.stats(trades)
        s["dsr_k35"] = v11.dsr(trades, K=35)
        s.update(skipped_correlation=sk_c, pod_disabled=dis, pod_halved=halv,
                 timing=timing(trades),
                 timing_long=timing([t for t in trades if t["direction"]==1]) if any(t["direction"]==1 for t in trades) else None,
                 timing_short=timing([t for t in trades if t["direction"]==-1]) if any(t["direction"]==-1 for t in trades) else None)
        weeks = Counter(datetime.fromtimestamp(t["entry_time"] / 1000, timezone.utc)
                        .strftime("%G-W%V") for t in trades)
        s["effective_sample_week"] = round(len(trades) ** 2 /
                                           sum(v * v for v in weeks.values()), 2)
        out[str(mult)] = s
        if mult == 1.5:
            out["trades_1_5x"] = trades
    return out


def main():
    bars_by, fund_by = {}, {}
    for sym in v11.SYMS:
        bars_by[sym], _ = v11.load_bars(sym)
        fund_by[sym] = hybrid_funding(sym)
    base = run(60, bars_by, fund_by)
    b = base["1.5"]
    print("validity exit60 hybrid:", b["trades"], b["e_r"], b["total_r"], flush=True)
    assert b["trades"] == 69 and abs(b["total_r"] - 27.918) < 0.01, b
    v16 = run({1:30,-1:60}, bars_by, fund_by)
    s = v16["1.5"]
    print(json.dumps({k: v for k, v in s.items()}, indent=1), flush=True)
    print("base timing:", json.dumps(b["timing"]), flush=True)
    checks = dict(total_ge_27_918=s["total_r"] >= 27.918,
                  e_ge_0_4046=s["e_r"] >= 0.4046,
                  pf_ge_1_5=(s["pf"] or 0) >= 1.5,
                  payoff_ge_4=(s["payoff"] or 0) >= 4.0,
                  maxdd_le_6_709=s["max_dd_r"] <= 6.709,
                  top3_ge_m0_169=s["top3_removal_e"] >= -0.169,
                  fills_ge_60=s["trades"] >= 60)
    adopted = all(checks.values())
    result = dict(cycle=21, k=35, variant="v17 asymmetric exit long30/short60",
                  validity_exit60=dict(trades=b["trades"], e_r=b["e_r"],
                                       total_r=b["total_r"], timing=b["timing"]),
                  v17={k: v for k, v in v16.items() if k != "trades_1_5x"},
                  checks=checks, adopted=adopted)
    (OUT / "PDCA_V17_STAGE_A_RESULTS.json").write_text(json.dumps(result, indent=1))
    print("CHECKS", checks, "ADOPTED" if adopted else "REJECTED", flush=True)


if __name__ == "__main__":
    main()
