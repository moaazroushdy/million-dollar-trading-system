#!/usr/bin/env python3
"""PDCA Cycle 19 — funding-complete Stage A re-score (non-K audit, K=33).
Frozen spec: PDCA_CYCLE19_PREFLIGHT.md. Reuses pdca_v11_sim code paths
verbatim; only the funding series changes (bundle BTC-only -> OKX all 12).
Validity: original path must reproduce v11 69 / E+0.4307 / +29.716 first."""
import json, sys, time, urllib.request, urllib.error
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pdca_v11_sim as v11

OUT = Path(__file__).parent
CACHE = OUT / "funding_cache"
CACHE.mkdir(exist_ok=True)


def fetch_funding_full(sym, t_start):
    """All OKX SWAP funding events from t_start (ms) to now, oldest->newest.
    Same endpoint/pagination as journal/turtle_v11_paper.py."""
    cf = CACHE / f"{sym}.json"
    if cf.exists():
        d = json.loads(cf.read_text())
        if d["t_start"] <= t_start:
            return [(int(t), float(r)) for t, r in d["rows"]], d["fetched_utc"], True
    events, seen, cursor = {}, set(), None
    for page in range(60):  # 60x100=6000 events >> 746d x 3/day
        url = (f"https://www.okx.com/api/v5/public/funding-rate-history?"
               f"instId={sym}-USDT-SWAP&limit=100"
               + (f"&after={cursor}" if cursor else ""))
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    d = json.loads(r.read())
                break
            except urllib.error.HTTPError as ex:
                if ex.code in (429, 500, 502, 503) and attempt < 3:
                    time.sleep(2 * (attempt + 1)); continue
                raise
        if d.get("code") != "0":
            raise RuntimeError(f"OKX funding {sym}: {d.get('msg')}")
        rows = [(int(x["fundingTime"]), float(x["fundingRate"])) for x in d["data"]]
        if not rows:
            break
        for ft, fr in rows:
            if ft not in seen:
                seen.add(ft); events[ft] = fr
        oldest = min(ft for ft, _ in rows)
        if oldest <= t_start:
            break
        cursor = oldest
        time.sleep(0.15)
    rows = sorted(events.items())
    fetched = datetime.now(timezone.utc).isoformat()
    cf.write_text(json.dumps({"symbol": sym, "t_start": t_start,
                              "fetched_utc": fetched, "rows": rows}))
    return rows, fetched, False


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def main():
    bars_by, bundle_funding = {}, {}
    for sym in v11.SYMS:
        bars, funding = v11.load_bars(sym)
        bars_by[sym] = bars; bundle_funding[sym] = funding
    win_start = min(b[0][0] for b in bars_by.values())
    win_end = max(b[-1][0] for b in bars_by.values())
    print(f"window {iso(win_start)} .. {iso(win_end)}", flush=True)

    # --- validity: original funding path reproduces v11 exactly ---
    orig_cands = []
    for sym in v11.SYMS:
        _, c = v11.candidates(sym, bars_by[sym], bundle_funding[sym])
        orig_cands += c
    orig_trades, *_ = v11.run_portfolio(orig_cands, 1.5)
    os_ = v11.stats(orig_trades)
    print("validity orig:", os_["trades"], os_["e_r"], os_["total_r"], flush=True)
    assert os_["trades"] == 69 and abs(os_["e_r"] - 0.4307) < 0.0005 \
        and abs(os_["total_r"] - 29.716) < 0.01, "VALIDITY FAIL — stop"

    # --- fetch full funding ---
    full_funding, coverage = {}, {}
    for sym in v11.SYMS:
        rows, fetched, cached = fetch_funding_full(sym, win_start)
        full_funding[sym] = rows
        gaps = [rows[i + 1][0] - rows[i][0] for i in range(len(rows) - 1)]
        coverage[sym] = dict(
            rows=len(rows), bundle_rows=len(bundle_funding[sym]),
            first=iso(rows[0][0]) if rows else None,
            last=iso(rows[-1][0]) if rows else None,
            covers_window_start=bool(rows and rows[0][0] <= win_start),
            max_gap_h=round(max(gaps) / 3600000, 1) if gaps else None,
            fetched_utc=fetched, from_cache=cached)
        print(sym, coverage[sym], flush=True)

    # --- BTC cross-check fetched vs bundle ---
    bmap = dict(bundle_funding["BTC"]); fmap = dict(full_funding["BTC"])
    overlap = sorted(set(bmap) & set(fmap))
    btc_x = dict(bundle_rows=len(bmap), fetched_rows=len(fmap),
                 overlap=len(overlap),
                 max_abs_rate_diff=max((abs(bmap[t] - fmap[t]) for t in overlap), default=None),
                 bundle_only=len(set(bmap) - set(fmap)))
    print("btc_xcheck", btc_x, flush=True)

    # --- full re-score: identical sim, funding all 12 ---
    full_cands = []
    for sym in v11.SYMS:
        _, c = v11.candidates(sym, bars_by[sym], full_funding[sym])
        full_cands += c
    variants = {}
    for mult in (1.0, 1.5, 2.0):
        trades, sk_c, sk_p, dis, halv = v11.run_portfolio(full_cands, mult)
        s = v11.stats(trades)
        s["dsr_k33"] = v11.dsr(trades, K=33)
        s.update(skipped_correlation=sk_c, skipped_pod_disabled=sk_p,
                 pod_disabled=dis, pod_halved=halv)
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
        if mult == 1.5:
            full_trades = trades
    print(json.dumps(variants["1.5"], indent=1), flush=True)

    # --- attribution on original 69 fills ---
    full_by_key = {(c["symbol"], c["entry_time"]): c for c in full_cands}
    attr_sym, attr_dir = defaultdict(float), defaultdict(float)
    flips = 0; delta_total = 0.0
    for t in orig_trades:
        fc = full_by_key[(t["symbol"], t["entry_time"])]
        d_pod = t["weight"] * (fc["funding_r"] - t["funding_r"])
        delta_total += d_pod
        attr_sym[t["symbol"]] += d_pod
        attr_dir["long" if t["direction"] == 1 else "short"] += d_pod
        if (t["net_r"] > 0) != (t["net_r"] + d_pod > 0):
            flips += 1
    same69 = dict(delta_total_pod_r=round(delta_total, 3),
                  new_total_pod_r=round(os_["total_r"] + delta_total, 3),
                  new_e_r=round((os_["total_r"] + delta_total) / 69, 4),
                  sign_flips=flips,
                  by_symbol={k: round(v, 3) for k, v in sorted(attr_sym.items())},
                  by_direction={k: round(v, 3) for k, v in attr_dir.items()})
    print("same69", json.dumps(same69, indent=1), flush=True)

    f15 = variants["1.5"]
    material = (abs(f15["total_r"] - os_["total_r"]) >= 2.0
                or (os_["e_r"] >= 0.15) != (f15["e_r"] >= 0.15)
                or f15["trades"] != 69)
    result = dict(cycle=19, k=33, audit_only=True,
                  window=dict(start=iso(win_start), end=iso(win_end)),
                  validity_orig=dict(trades=os_["trades"], e_r=os_["e_r"],
                                     total_r=os_["total_r"]),
                  coverage=coverage, btc_xcheck=btc_x,
                  orig_1_5x=os_, full_variants=variants,
                  same69_attribution=same69,
                  material=material,
                  e_full_below_gate_line=bool(f15["e_r"] < 0.15))
    (OUT / "PDCA_CYCLE19_RESULTS.json").write_text(json.dumps(result, indent=1))
    print("MATERIAL" if material else "NOT MATERIAL",
          "| E_full", f15["e_r"], "| total_full", f15["total_r"],
          "| fills", f15["trades"], flush=True)


if __name__ == "__main__":
    main()
