#!/usr/bin/env python3
"""K48 BASE-only Jayce bias eligibility shadow (cycle 49, read-only).

Spec: plan/MAFIN_K48_FROZEN_SPEC.md (frozen before scoring, K=48).
Forward-only from epoch; exact primary-branch gate conditions
(portfolio_optimizer.py:254-280) evaluated with consensus bias vs
BASE-only bias, all other journalled inputs identical. Eligibility
only: no candidate/entry/R claimed. Changes no gate/alert/equity/epoch.
Paper only, MaFin-original edge NOT proven.
"""
import collections, json, re, sys
from datetime import datetime, timezone
from pathlib import Path

J = Path(__file__).resolve().parent
EPOCH = "2026-12-20T19:00:00Z"
REVIEW_DAYS = 14
REVIEW_EPISODES = 20
K49_MIN_BULL_LONG_EPISODES = 5

def consensus(biases):
    votes = [str(biases.get(k) or "neutral").lower() for k in ("BASE", "1H", "4H")]
    votes = [v for v in votes if v in ("bullish", "bearish")]
    base = str(biases.get("BASE") or "neutral").lower()
    if votes.count("bearish") >= 2:
        return "bearish"
    if votes.count("bullish") >= 2:
        return "bullish"
    return base

def eligible_side(bias, gem):
    """Primary branch gate, exact conditions. Returns LONG/SHORT/None."""
    if str(gem.get("perm") or "NO").upper() != "GO":
        return None
    if str(gem.get("perm_mode") or "NO_EDGE").upper() not in ("TREND", "BREAKOUT"):
        return None
    ker = gem.get("ker")
    if not isinstance(ker, (int, float)) or ker < 0.32:
        return None
    direction = str(gem.get("state") or "NEUTRAL").upper()
    if direction == "UP" and (bias in ("bullish", "neutral") or ker >= 0.45):
        return "LONG"
    if direction == "DOWN" and (bias in ("bearish", "neutral") or ker >= 0.45):
        return "SHORT"
    return None

def classify(biases, gem):
    base = str(biases.get("BASE") or "neutral").lower()
    cons_side = eligible_side(consensus(biases), gem)
    base_side = eligible_side(base, gem)
    if base_side and not cons_side:
        kind = "unlocked"
    elif cons_side and not base_side:
        kind = "locked_out"
    elif base_side and cons_side:
        kind = "both"
    else:
        kind = "neither"
    return kind, base_side or cons_side

def episodes(events):
    """Episode-first: same symbol+side+kind chained within 4h = one."""
    last, count = {}, collections.Counter()
    for e in sorted(events, key=lambda x: x["candle_close_utc"]):
        key = (e["symbol"], e["side"], e["kind"])
        t = datetime.fromisoformat(e["candle_close_utc"].replace("Z", "+00:00"))
        if key not in last or (t - last[key]).total_seconds() > 4 * 3600:
            count[key] += 1
            e["episode_first"] = True
        else:
            e["episode_first"] = False
        last[key] = t
    return count

def sibling(signal_file, prefix):
    name = Path(signal_file).name
    m = re.match(r"signal_(.+)_(\d{8}-\d{4})\.json$", name)
    return J / f"{prefix}_{m.group(1)}_{m.group(2)}.json" if m else None

def run(rows, load):
    events, kinds = [], collections.Counter()
    pre_epoch = missing = forward = 0
    for r in rows:
        if (r.get("candle_close_utc") or "") < EPOCH:
            pre_epoch += 1
            continue
        forward += 1
        try:
            biases = (load(sibling(r["signal_file"], "jayce")) or {}).get("biases") or {}
            gem = (load(sibling(r["signal_file"], "gemini")) or {}).get("state") or {}
            if not biases or not gem:
                raise ValueError("empty biases/gemini state")
        except Exception:
            missing += 1
            kinds["missing_inputs"] += 1
            continue
        kind, side = classify(biases, gem)
        kinds[kind] += 1
        if kind in ("unlocked", "locked_out"):
            events.append({"candle_close_utc": r["candle_close_utc"],
                           "symbol": r.get("symbol"), "regime": r.get("regime"),
                           "kind": kind, "side": side,
                           "base_bias": str(biases.get("BASE")).lower(),
                           "consensus_bias": consensus(biases)})
    ep = episodes(events)
    bull_long_ep = sum(1 for e in events if e["episode_first"]
                       and e["kind"] == "unlocked" and e["side"] == "LONG"
                       and e["regime"] == "BULL_TREND")
    unlocked_ep = sum(v for k, v in ep.items() if k[2] == "unlocked")
    return {"pre_epoch_excluded": pre_epoch, "forward_verdicts": forward,
            "missing_inputs": missing, "kinds": dict(kinds),
            "events": events,
            "episodes": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in sorted(ep.items())},
            "unlocked_episodes": unlocked_ep,
            "unlocked_bull_long_episodes": bull_long_ep,
            "review_due": unlocked_ep >= REVIEW_EPISODES,
            "k49_supply_condition_met": bull_long_ep >= K49_MIN_BULL_LONG_EPISODES}

def selftest():
    gem_up = {"perm": "GO", "perm_mode": "TREND", "state": "UP", "ker": 0.35}
    eth = {"BASE": "bullish", "1H": "bearish", "4H": "bearish"}
    assert consensus(eth) == "bearish"
    assert classify(eth, gem_up) == ("unlocked", "LONG")          # BASE unlocks
    assert classify(eth, {**gem_up, "ker": 0.50}) == ("both", "LONG")  # KER escape
    assert classify(eth, {**gem_up, "perm": "NO"}) == ("neither", None)
    btc = {"BASE": "bearish", "1H": "bearish", "4H": "bearish"}
    assert classify(btc, gem_up) == ("neither", None)             # no unlock
    rev = {"BASE": "bearish", "1H": "bullish", "4H": "bullish"}
    assert classify(rev, gem_up) == ("locked_out", "LONG")
    assert classify(eth, {**gem_up, "ker": 0.31}) == ("neither", None)
    rows = [{"candle_close_utc": "2026-12-20T18:45:00Z", "symbol": "ETHUSDT",
             "regime": "BULL_TREND", "signal_file": "signal_ETHUSDT_20261220-1846.json"},
            {"candle_close_utc": "2026-12-20T19:00:00Z", "symbol": "ETHUSDT",
             "regime": "BULL_TREND", "signal_file": "signal_ETHUSDT_20261220-1901.json"},
            {"candle_close_utc": "2026-12-20T19:15:00Z", "symbol": "ETHUSDT",
             "regime": "BULL_TREND", "signal_file": "signal_ETHUSDT_20261220-1916.json"},
            {"candle_close_utc": "2026-12-21T00:00:00Z", "symbol": "ETHUSDT",
             "regime": "BULL_TREND", "signal_file": "signal_ETHUSDT_20261221-0001.json"}]
    load = lambda p: {"biases": eth} if "jayce" in p.name else {"state": gem_up}
    out = run(rows, load)
    assert out["pre_epoch_excluded"] == 1 and out["forward_verdicts"] == 3
    assert out["unlocked_episodes"] == 2 and out["unlocked_bull_long_episodes"] == 2
    print("SELFTEST 10/10 PASS")

def main():
    if "--selftest" in sys.argv:
        return selftest()
    rows = [json.loads(l) for l in (J / "signals.jsonl").read_text().splitlines() if l.strip()]
    out = run(rows, lambda p: json.loads(p.read_text()))
    payload = {"generated_utc": datetime.now(timezone.utc).isoformat(),
               "paper_unproven": True, "system": "MaFin-original", "k": 48,
               "epoch_candle_close_gte": EPOCH,
               "spec": "plan/MAFIN_K48_FROZEN_SPEC.md", **out,
               "verdict": "MONITORING_ONLY_EDGE_NOT_PROVEN"}
    (J / "K48_BIAS_SHADOW.json").write_text(json.dumps(payload, indent=1))
    lines = ["# K48 BASE-only bias shadow — MaFin-original (paper, edge NOT proven)", "",
             f"- Epoch candle_close >= {EPOCH}; forward verdicts {out['forward_verdicts']}, "
             f"pre-epoch excluded {out['pre_epoch_excluded']}, missing inputs {out['missing_inputs']}",
             f"- Kinds {out['kinds']}; episodes {out['episodes']}",
             f"- Unlocked episodes {out['unlocked_episodes']} (review at {REVIEW_EPISODES} "
             f"or {REVIEW_DAYS}d); unlocked BULL LONG episodes "
             f"{out['unlocked_bull_long_episodes']} (K49 supply condition "
             f">= {K49_MIN_BULL_LONG_EPISODES}: {out['k49_supply_condition_met']})",
             "- Eligibility only, not candidates/trades/R. Monitoring only."]
    (J / "K48_BIAS_SHADOW_AR.md").write_text("\n".join(lines) + "\n")
    print(f"K48_BIAS_SHADOW forward={out['forward_verdicts']} "
          f"unlocked_episodes={out['unlocked_episodes']} "
          f"bull_long_episodes={out['unlocked_bull_long_episodes']} "
          f"verdict=MONITORING_ONLY_EDGE_NOT_PROVEN")

if __name__ == "__main__":
    main()
