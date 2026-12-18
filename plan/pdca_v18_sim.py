#!/usr/bin/env python3
"""PDCA Cycle 23 — v18 = v11 + ADX(14)>=25 participation filter (K=36),
frozen PDCA_CYCLE23_PREFLIGHT.md. Validity: filter OFF must reproduce
69/+27.918/E+0.4046 exactly or run is void. Zero lookahead: ADX at
signal bar i uses bars <= i only."""
import json, statistics as st, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11
import pdca_v17_sim as v17mod

OUT = Path(__file__).parent


def adx_wilder(bars, n=14):
    """Standard Wilder ADX. Returns list, None until warmed up."""
    m = len(bars)
    tr = [0.0] * m; pdm = [0.0] * m; mdm = [0.0] * m
    for i in range(1, m):
        h, l, pc = bars[i][2], bars[i][3], bars[i - 1][4]
        tr[i] = max(h - l, abs(h - pc), abs(l - pc))
        up = h - bars[i - 1][2]; dn = bars[i - 1][3] - l
        pdm[i] = up if (up > dn and up > 0) else 0.0
        mdm[i] = dn if (dn > up and dn > 0) else 0.0
    adx = [None] * m
    if m <= 2 * n:
        return adx
    s_tr = sum(tr[1:n + 1]); s_p = sum(pdm[1:n + 1]); s_m = sum(mdm[1:n + 1])
    dxs = []
    for i in range(n + 1, m):
        s_tr = s_tr - s_tr / n + tr[i]
        s_p = s_p - s_p / n + pdm[i]
        s_m = s_m - s_m / n + mdm[i]
        if s_tr <= 0:
            dx = 0.0
        else:
            pdi = 100 * s_p / s_tr; mdi = 100 * s_m / s_tr
            dx = 100 * abs(pdi - mdi) / (pdi + mdi) if (pdi + mdi) > 0 else 0.0
        dxs.append(dx)
        if len(dxs) == n:
            adx[i] = sum(dxs) / n
        elif len(dxs) > n:
            adx[i] = (adx[i - 1] * (n - 1) + dx) / n
    return adx


def candidates(sym, bars, funding, adx_min=None):
    atr = v11.atr_wilder(bars)
    adx = adx_wilder(bars) if adx_min is not None else [None] * len(bars)
    hi = [b[2] for b in bars]; lo = [b[3] for b in bars]
    out = []; skipped_adx = 0; signals = 0; i = 120
    while i < len(bars) - 1:
        if atr[i] is None or atr[i] <= 0:
            i += 1; continue
        direction = 0
        if bars[i][4] > max(hi[i - 120:i]): direction = 1
        elif bars[i][4] < min(lo[i - 120:i]): direction = -1
        if not direction:
            i += 1; continue
        signals += 1
        if adx_min is not None and (adx[i] is None or adx[i] < adx_min):
            skipped_adx += 1; i += 1; continue
        entry_i = i + 1
        entry = bars[entry_i][1]; R = 2 * atr[i]
        stop = entry - direction * R
        exit_i = exit_px = reason = None
        mae = mfe = 0.0; j = entry_i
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
            if j >= 60:
                if direction == 1 and b[3] <= min(lo[j - 60:j]):
                    exit_px = min(lo[j - 60:j]); reason = "CHANNEL"; exit_i = j; break
                if direction == -1 and b[2] >= max(hi[j - 60:j]):
                    exit_px = max(hi[j - 60:j]); reason = "CHANNEL"; exit_i = j; break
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
                        mae_r=round(mae, 3), mfe_r=round(mfe, 3),
                        adx_at_signal=round(adx[i], 2) if adx[i] is not None else None))
        i = exit_i + 1
    return out, signals, skipped_adx


def thirds(trades, t_start, t_end):
    out = []
    for k in range(3):
        lo = t_start + k * (t_end - t_start) / 3
        hi = t_start + (k + 1) * (t_end - t_start) / 3
        seg = [t for t in trades if lo <= t["entry_time"] < hi
               or (k == 2 and t["entry_time"] == hi)]
        out.append(dict(third=k + 1,
                        from_utc=datetime.fromtimestamp(lo / 1000, timezone.utc).strftime("%Y-%m-%d"),
                        to_utc=datetime.fromtimestamp(hi / 1000, timezone.utc).strftime("%Y-%m-%d"),
                        n=len(seg), total_r=round(sum(t["net_r"] for t in seg), 3),
                        e_r=round(st.mean([t["net_r"] for t in seg]), 4) if seg else None))
    return out


def run(adx_min, bars_by, fund_by):
    cands = []; sig = skip = 0
    for sym in v11.SYMS:
        c, s, k = candidates(sym, bars_by[sym], fund_by[sym], adx_min)
        cands += c; sig += s; skip += k
    out = {}
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = v11.run_portfolio(cands, mult)
        s = v11.stats(trades)
        s["dsr_k36"] = v11.dsr(trades, K=36)
        s.update(skipped_correlation=sk_c, pod_disabled=dis, pod_halved=halv,
                 timing=v17mod.timing(trades))
        out[str(mult)] = s
        if mult == 1.5:
            out["trades_1_5x"] = trades
    out["funnel"] = dict(signals=sig, skipped_adx=skip, candidates=len(cands))
    return out


def main():
    bars_by, fund_by = {}, {}
    for sym in v11.SYMS:
        bars_by[sym], _ = v11.load_bars(sym)
        fund_by[sym] = v17mod.hybrid_funding(sym)
    base = run(None, bars_by, fund_by)
    b = base["1.5"]
    print("validity filter-off:", b["trades"], b["e_r"], b["total_r"], base["funnel"], flush=True)
    assert b["trades"] == 69 and abs(b["total_r"] - 27.918) < 0.01, b
    v18 = run(25.0, bars_by, fund_by)
    s = v18["1.5"]
    print(json.dumps({k: v for k, v in s.items()}, indent=1), flush=True)
    print("funnel v18:", v18["funnel"], flush=True)
    bt, vt = base["trades_1_5x"], v18["trades_1_5x"]
    t_start = min(t["entry_time"] for t in bt + vt)
    t_end = max(t["exit_time"] for t in bt + vt)
    th_b, th_v = thirds(bt, t_start, t_end), thirds(vt, t_start, t_end)
    print("thirds v11:", th_b); print("thirds v18:", th_v)
    first_mid = round(th_v[0]["total_r"] + th_v[1]["total_r"], 3)
    checks = dict(
        e_ge_0_4046=s["e_r"] >= 0.4046,
        total_ge_27_918=s["total_r"] >= 27.918,
        pf_ge_1_5=(s["pf"] or 0) >= 1.5,
        payoff_ge_4=(s["payoff"] or 0) >= 4.0,
        maxdd_le_6_709=s["max_dd_r"] <= 6.709,
        top3_ge_m0_169=s["top3_removal_e"] >= -0.169,
        fills_ge_40=s["trades"] >= 40,
        first_mid_thirds_gt_4_721=first_mid > 4.721)
    adopted = all(checks.values())
    result = dict(cycle=23, k=36,
                  variant="v18 = v11 + ADX(14)>=25 participation filter",
                  validity_filter_off=dict(trades=b["trades"], e_r=b["e_r"],
                                           total_r=b["total_r"], funnel=base["funnel"],
                                           thirds=th_b),
                  v18={k: v for k, v in v18.items() if k != "trades_1_5x"},
                  v18_thirds=th_v, v18_first_mid_thirds_r=first_mid,
                  checks=checks, adopted_screen=adopted)
    (OUT / "PDCA_V18_STAGE_A_RESULTS.json").write_text(json.dumps(result, indent=1))
    print("CHECKS", checks, "SCREEN PASS" if adopted else "REJECTED", flush=True)


if __name__ == "__main__":
    main()
