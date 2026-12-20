#!/usr/bin/env python3
"""K47 Jayce bias recompute audit (cycle 48, read-only).

Spec: plan/MAFIN_K47_FROZEN_SPEC.md (frozen before scoring). Recomputes
BASE/1H/4H biases from each sampled jayce file's own journalled 15m
candles via imported enrich/resample_closed/execute_pure_jayce_nci
unchanged; compares vs journalled biases; flip distance + window-start
sensitivity on latest files. Changes no gate/strategy/alert/epoch.
Paper only, MaFin-original edge NOT proven.
"""
import glob, json, sys
from datetime import datetime, timezone
from pathlib import Path

J = Path(__file__).resolve().parent
REPO = Path.home() / "workspace/ai-forecast-audit/repo"
sys.path.insert(0, str(REPO))

def load_frames(candles):
    import pandas as pd
    from jayce_market_structure_SMC_pro_entries import Config, enrich, resample_closed
    base0 = pd.DataFrame({
        "dt": pd.to_datetime(candles["t"], utc=True),
        "open": candles["o"], "high": candles["h"],
        "low": candles["l"], "close": candles["c"],
        "volume": [1.0] * len(candles["t"])})  # volume not journalled; disclosed in spec
    base0 = base0.sort_values("dt").drop_duplicates("dt").reset_index(drop=True)
    cfg = Config()
    frames = {"BASE": enrich(base0, cfg)}
    for label, rule in (("1H", "1h"), ("4H", "4h")):
        x = resample_closed(base0, rule)
        if len(x) >= 14:
            frames[label] = enrich(x, cfg)
    return frames, cfg

def recompute(candles):
    from jayce_market_structure_SMC_pro_entries import execute_pure_jayce_nci
    frames, cfg = load_frames(candles)
    out, detail = {}, {}
    for label, d in frames.items():
        swings, sells, buys, evs, rbs, trend = execute_pure_jayce_nci(d, label, cfg)
        out[label] = trend
        active = [z for z in (sells + buys) if z.status == "ACTIVE"]
        detail[label] = {
            "bars": len(d), "trend": trend,
            "active_zones": [{"name": z.name, "direction": z.direction,
                              "proximal": z.proximal, "distal": z.distal,
                              "peak_trough_time": z.peak_trough_time} for z in active],
            "last_swing": swings[-1] if swings else None,
            "last_close": float(d["close"].iloc[-1]),
            "atr": float(d["atr"].iloc[-1])}
    return out, detail

def flip_distance(detail_label):
    """Distance from last close to the distal that would flip the trend."""
    trend, close, atr = detail_label["trend"], detail_label["last_close"], detail_label["atr"]
    want = "supply" if trend == "bearish" else "demand" if trend == "bullish" else None
    cands = [z for z in detail_label["active_zones"] if z["direction"] == want]
    if not cands or atr <= 0:
        return None
    z = cands[-1]
    return {"zone": z["name"], "distal": z["distal"], "close": close,
            "dist_pct": round(100.0 * (z["distal"] - close) / close, 3),
            "dist_atr": round(abs(z["distal"] - close) / atr, 2)}

def selftest():
    # Synthetic: steady downtrend then flat; recompute must be deterministic,
    # resample must exclude the forming HTF bar, flip distance sign correct.
    n = 800
    t = [f"2026-01-{(1 + i // 96):02d} {(i % 96) // 4:02d}:{(i % 4) * 15:02d}:00+00:00" for i in range(n)]
    c = [100.0 - 0.05 * i for i in range(n)]
    candles = {"t": t, "o": c, "h": [x + 0.1 for x in c], "l": [x - 0.1 for x in c], "c": c}
    b1, d1 = recompute(candles)
    b2, _ = recompute(candles)
    assert b1 == b2, "recompute not deterministic"
    assert set(b1) == {"BASE", "1H", "4H"}, b1
    assert d1["4H"]["bars"] <= n // 16, d1["4H"]["bars"]  # closed bars only
    fd = flip_distance({"trend": "bearish", "last_close": 90.0, "atr": 2.0,
                        "active_zones": [{"name": "Down Key level [1]", "direction": "supply",
                                          "proximal": 99.0, "distal": 100.0,
                                          "peak_trough_time": "x"}]})
    assert fd["dist_pct"] == round(100.0 * 10.0 / 90.0, 3) and fd["dist_atr"] == 5.0, fd
    assert flip_distance({"trend": "neutral", "last_close": 1.0, "atr": 1.0,
                          "active_zones": []}) is None
    print("SELFTEST 5/5 PASS")

def main():
    if "--selftest" in sys.argv:
        return selftest()
    rows, mismatches, latest = [], [], {}
    for sym in ("BTCUSDT", "ETHUSDT"):
        files = sorted(glob.glob(str(J / f"jayce_{sym}_*.json")))
        sample = files[::24]
        if files[-1] not in sample:
            sample.append(files[-1])
        for f in sample:
            d = json.loads(Path(f).read_text())
            rec, detail = recompute(d["candles"])
            ok = all(rec.get(k) == v for k, v in (d.get("biases") or {}).items())
            rows.append({"file": Path(f).name, "symbol": sym,
                         "journalled": d.get("biases"), "recomputed": rec, "match": ok})
            if not ok:
                mismatches.append(rows[-1])
            if f == files[-1]:
                sens = {}
                for days in (1, 3, 7):
                    cut = days * 96
                    sub = {k: v[cut:] for k, v in d["candles"].items()}
                    sens[f"drop_{days}d"], _ = recompute(sub)
                latest[sym] = {
                    "file": Path(f).name, "biases": d.get("biases"),
                    "flip_distance": {k: flip_distance(v) for k, v in detail.items()},
                    "last_swing": {k: v["last_swing"] for k, v in detail.items()},
                    "bars": {k: v["bars"] for k, v in detail.items()},
                    "window_start_sensitivity": sens}
    verdict = ("B_BUG_OR_STALE" if mismatches else "A_GENUINE_SLOW_STRUCTURE")
    payload = {"generated_utc": datetime.now(timezone.utc).isoformat(),
               "paper_unproven": True, "system": "MaFin-original", "k": 47,
               "sampled_files": len(rows), "mismatches": mismatches,
               "rows": rows, "latest": latest, "verdict": verdict}
    (J / "K47_JAYCE_BIAS_AUDIT.json").write_text(json.dumps(payload, indent=1, default=str))
    lines = ["# K47 Jayce bias audit — MaFin-original (paper, edge NOT proven)", "",
             f"- Sampled {len(rows)} jayce files, mismatches {len(mismatches)} -> {verdict}"]
    for sym, L in latest.items():
        lines.append(f"- {sym} biases {L['biases']}; flip distance {L['flip_distance']}; "
                     f"window-start sensitivity {L['window_start_sensitivity']}")
    (J / "K47_JAYCE_BIAS_AUDIT_AR.md").write_text("\n".join(lines) + "\n")
    print(f"K47_JAYCE_BIAS_AUDIT sampled={len(rows)} mismatches={len(mismatches)} verdict={verdict}")
    for sym, L in latest.items():
        print(sym, L["biases"], "flip", L["flip_distance"], "sens", L["window_start_sensitivity"])

if __name__ == "__main__":
    main()
