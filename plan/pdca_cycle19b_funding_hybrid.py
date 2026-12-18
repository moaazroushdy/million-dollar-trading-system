#!/usr/bin/env python3
"""PDCA Cycle 19b — funding-complete re-score, hybrid source (non-K, K=33).
OKX history only ~94d (Cycle 19 first pass) -> Binance Vision monthly
funding Nov2024..Nov2026 as historical proxy + OKX override from
2026-09-15. Frozen in PDCA_CYCLE19_PREFLIGHT.md addendum before running.
Validity: original bundle path must reproduce v11 69/E+0.4307/+29.716."""
import csv, io, json, sys, time, urllib.request, urllib.error, zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11

OUT = Path(__file__).parent
CACHE = OUT / "funding_cache"
MONTHS = [(y, m) for y in (2024, 2025, 2026) for m in range(1, 13)
          if (2024, 11) <= (y, m) <= (2026, 11)]


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def fetch_vision(sym):
    cf = CACHE / f"{sym}_binance_vision.json"
    if cf.exists():
        d = json.loads(cf.read_text())
        return [(int(t), float(r)) for t, r in d["rows"]], d["missing_months"]
    rows, missing = {}, []
    for y, m in MONTHS:
        url = (f"https://data.binance.vision/data/futures/um/monthly/fundingRate/"
               f"{sym}USDT/{sym}USDT-fundingRate-{y}-{m:02d}.zip")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
        except urllib.error.HTTPError as ex:
            if ex.code == 404:
                missing.append(f"{y}-{m:02d}"); continue
            raise
        z = zipfile.ZipFile(io.BytesIO(data))
        txt = z.read(z.namelist()[0]).decode()
        for row in csv.DictReader(io.StringIO(txt)):
            rows[int(row["calc_time"])] = float(row["last_funding_rate"])
        time.sleep(0.05)
    out = sorted(rows.items())
    cf.write_text(json.dumps({"symbol": sym, "source": "binance_vision_monthly",
                              "missing_months": missing,
                              "fetched_utc": datetime.now(timezone.utc).isoformat(),
                              "rows": out}))
    return out, missing


def main():
    bars_by, bundle_funding = {}, {}
    for sym in v11.SYMS:
        bars, funding = v11.load_bars(sym)
        bars_by[sym] = bars; bundle_funding[sym] = funding
    win_start = min(b[0][0] for b in bars_by.values())
    win_end = max(b[-1][0] for b in bars_by.values())

    orig_cands = []
    for sym in v11.SYMS:
        _, c = v11.candidates(sym, bars_by[sym], bundle_funding[sym])
        orig_cands += c
    orig_trades, *_ = v11.run_portfolio(orig_cands, 1.5)
    os_ = v11.stats(orig_trades)
    print("validity orig:", os_["trades"], os_["e_r"], os_["total_r"], flush=True)
    assert os_["trades"] == 69 and abs(os_["total_r"] - 29.716) < 0.01

    hybrid, coverage, proxy = {}, {}, {}
    for sym in v11.SYMS:
        vis, missing = fetch_vision(sym)
        okx_d = json.loads((CACHE / f"{sym}.json").read_text())
        okx = [(int(t), float(r)) for t, r in okx_d["rows"]]
        seam = okx[0][0]
        merged = dict((t, r) for t, r in vis if t < seam)
        merged.update(dict(okx))
        rows = sorted(merged.items())
        hybrid[sym] = rows
        gaps = [rows[i + 1][0] - rows[i][0] for i in range(len(rows) - 1)]
        coverage[sym] = dict(rows=len(rows), vision_rows=len(vis),
                             okx_rows=len(okx), missing_months=missing,
                             first=iso(rows[0][0]), last=iso(rows[-1][0]),
                             covers_window_start=bool(rows[0][0] <= win_start + 8 * 3600000),
                             max_gap_h=round(max(gaps) / 3600000, 1))
        # proxy validation: binance vs okx on overlap, matched to nearest 8h grid
        vmap = {round(t / 28800000): r for t, r in vis}
        pairs = [(vmap[round(t / 28800000)], r) for t, r in okx
                 if round(t / 28800000) in vmap]
        if pairs:
            proxy[sym] = dict(
                pairs=len(pairs),
                mean_binance=round(sum(p[0] for p in pairs) / len(pairs), 6),
                mean_okx=round(sum(p[1] for p in pairs) / len(pairs), 6),
                mean_abs_diff=round(sum(abs(p[0] - p[1]) for p in pairs) / len(pairs), 6),
                sign_agree_pct=round(100 * sum(1 for p in pairs
                                               if (p[0] >= 0) == (p[1] >= 0)) / len(pairs), 1))
        print(sym, coverage[sym], proxy.get(sym), flush=True)

    full_cands = []
    for sym in v11.SYMS:
        _, c = v11.candidates(sym, bars_by[sym], hybrid[sym])
        full_cands += c
    variants = {}
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = v11.run_portfolio(full_cands, mult)
        s = v11.stats(trades)
        s["dsr_k33"] = v11.dsr(trades, K=33)
        s.update(skipped_correlation=sk_c, pod_disabled=dis, pod_halved=halv)
        per = {}
        for sym in v11.SYMS:
            tt = [t for t in trades if t["symbol"] == sym]
            if tt:
                per[sym] = dict(trades=len(tt),
                                total_r=round(sum(t["net_r"] for t in tt), 3))
        s["per_symbol"] = per
        weeks = Counter(datetime.fromtimestamp(t["entry_time"] / 1000, timezone.utc)
                        .strftime("%G-W%V") for t in trades)
        s["effective_sample_week"] = round(len(trades) ** 2 / sum(v * v for v in weeks.values()), 2)
        variants[str(mult)] = s
    f15 = variants["1.5"]
    print(json.dumps(f15, indent=1), flush=True)

    full_by_key = {(c["symbol"], c["entry_time"]): c for c in full_cands}
    attr_sym, attr_dir = defaultdict(float), defaultdict(float)
    flips = 0; delta = 0.0
    for t in orig_trades:
        fc = full_by_key[(t["symbol"], t["entry_time"])]
        d = t["weight"] * (fc["funding_r"] - t["funding_r"])
        delta += d; attr_sym[t["symbol"]] += d
        attr_dir["long" if t["direction"] == 1 else "short"] += d
        if (t["net_r"] > 0) != (t["net_r"] + d > 0):
            flips += 1
    same69 = dict(delta_total_pod_r=round(delta, 3),
                  new_total_pod_r=round(os_["total_r"] + delta, 3),
                  new_e_r=round((os_["total_r"] + delta) / 69, 4),
                  sign_flips=flips,
                  by_symbol={k: round(v, 3) for k, v in sorted(attr_sym.items())},
                  by_direction={k: round(v, 3) for k, v in attr_dir.items()})
    print("same69", json.dumps(same69, indent=1), flush=True)

    material = (abs(f15["total_r"] - os_["total_r"]) >= 2.0
                or (os_["e_r"] >= 0.15) != (f15["e_r"] >= 0.15)
                or f15["trades"] != 69)
    result = dict(cycle="19b", k=33, audit_only=True,
                  source="binance_vision_monthly Nov2024-Nov2026 + OKX override >=2026-09-15",
                  window=dict(start=iso(win_start), end=iso(win_end)),
                  validity_orig=dict(trades=os_["trades"], e_r=os_["e_r"],
                                     total_r=os_["total_r"]),
                  coverage=coverage, proxy_validation=proxy,
                  orig_1_5x=os_, full_variants=variants,
                  same69_attribution=same69, material=material,
                  e_full_below_gate_line=bool(f15["e_r"] < 0.15))
    (OUT / "PDCA_CYCLE19B_RESULTS.json").write_text(json.dumps(result, indent=1))
    print("MATERIAL" if material else "NOT MATERIAL", "| E_full", f15["e_r"],
          "| total_full", f15["total_r"], "| fills", f15["trades"],
          "| delta_same69", same69["delta_total_pod_r"], flush=True)


if __name__ == "__main__":
    main()
