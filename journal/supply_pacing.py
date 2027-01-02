#!/usr/bin/env python3
"""MaFin-original supply pacing (cycle 51, non-K, read-only).

Frozen in plan/PDCA_CYCLE51_PREFLIGHT.md before scoring. Prices the
K40/K46 frozen 200-episode gates in calendar time: directional
episode rates by regime from signals.jsonl, ETA to 50/200 at the
Phase-2 portfolio bull rate (37/746d) and at journal-observed rates,
Poisson 95% upper bound (3.0/T) when a count is zero, and the
symbol-universe multiplier an accelerant would need (universe change
= new K + new epoch per K40 spec; owner decision, not taken here).
Changes no gate/alert/equity/epoch. Paper only, edge NOT proven.
"""
import collections, json, sys
from datetime import datetime, timezone
from pathlib import Path

J = Path(__file__).resolve().parent
EPOCH = "2026-12-20T11:00:00Z"          # K40 frozen epoch
PHASE2_BULL_RATE = 37 / 746             # portfolio bull trades/day
CHAIN_H = 4.0

def parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def is_candidate(r):
    if r.get("verdict") in ("GO", "TACTICAL GO"):
        return True
    return (r.get("verdict") == "WAIT"
            and r.get("verdict_original") in ("GO", "TACTICAL GO"))

def episodes(rows):
    """Episode-first rows: same symbol+direction+regime chained <=4h."""
    out, last = [], {}
    for r in sorted(rows, key=lambda x: x["candle_close_utc"]):
        key = (r.get("symbol"), r.get("direction"), r.get("regime"))
        t = parse(r["candle_close_utc"])
        if key in last and (t - last[key]).total_seconds() <= CHAIN_H * 3600:
            last[key] = t
            continue
        last[key] = t
        out.append(r)
    return out

def eta_years(n_needed, rate_per_day):
    if not rate_per_day or rate_per_day <= 0:
        return None
    return round(n_needed / rate_per_day / 365.25, 2)

def pacing(rows):
    # Cycle 130: FAILURE rows may lack candle_close_utc; exclude
    # from close-based pacing, keep verdicts_total honest.
    total_rows = len(rows)
    rows = [r for r in rows if r.get("candle_close_utc")]
    closes = [parse(r["candle_close_utc"]) for r in rows]
    span_d = max((max(closes) - min(closes)).total_seconds() / 86400, 1e-9)
    fwd = [r for r in rows if r["candle_close_utc"] >= EPOCH]
    fwd_span_d = max((max(closes) - parse(EPOCH)).total_seconds() / 86400, 1e-9)
    cand = [r for r in rows if is_candidate(r)]
    eps = episodes(cand)
    fwd_eps = episodes([r for r in cand if r["candle_close_utc"] >= EPOCH])
    by_regime = collections.Counter(r.get("regime") for r in eps)
    fwd_by_regime = collections.Counter(r.get("regime") for r in fwd_eps)
    regime_share = {k: round(v / len(rows), 4) for k, v in
                    collections.Counter(r.get("regime") for r in rows).items()}
    bull_eps, bull_fwd = by_regime.get("BULL_TREND", 0), fwd_by_regime.get("BULL_TREND", 0)
    passed_eps = episodes([r for r in cand if r.get("verdict") in ("GO", "TACTICAL GO")])
    bull_passed = sum(1 for r in passed_eps if r.get("regime") == "BULL_TREND")
    bull_rate = bull_eps / span_d
    # Cycle 74: K40 gate counts only PASSED bull episodes. The all-bull
    # journal rate includes timing-blocked episodes, so its ETA is a
    # ceiling (100% pass assumed), never the gate ETA. Passed=0 => None.
    bull_passed_rate = bull_passed / span_d
    bull_fwd_upper = 3.0 / fwd_span_d if bull_fwd == 0 else None  # Poisson 95%
    eta200_phase2 = eta_years(200, PHASE2_BULL_RATE)
    verdict = ("SUPPLY_IS_BINDING_ACCELERANT_IS_OWNER_DECISION"
               if eta200_phase2 > 3 and bull_fwd == 0
               else "PACING_ACCEPTABLE_MONITOR")
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "paper_unproven": True, "system": "MaFin-original",
        "verdicts_total": total_rows, "journal_span_days": round(span_d, 3),
        "verdicts_per_day": round(len(rows) / span_d, 1),
        "regime_share": regime_share,
        "directional_candidates": len(cand),
        "episodes_all_history": len(eps),
        "episodes_by_regime": dict(by_regime),
        "episodes_per_day_all": round(len(eps) / span_d, 3),
        "k40_epoch_forward_days": round(fwd_span_d, 3),
        "forward_verdicts": len(fwd),
        "forward_episodes_by_regime": dict(fwd_by_regime),
        "bull_episodes_all_history": bull_eps,
        "bull_passed_gate_episodes_all_history": bull_passed,
        "bull_blocked_episodes_all_history": bull_eps - bull_passed,
        "bull_episodes_forward": bull_fwd,
        "bull_rate_per_day_journal": round(bull_rate, 4),
        "bull_forward_rate_95pct_upper_per_day":
            round(bull_fwd_upper, 3) if bull_fwd_upper else None,
        "phase2_bull_rate_per_day": round(PHASE2_BULL_RATE, 4),
        "eta_years_bull_50_phase2": eta_years(50, PHASE2_BULL_RATE),
        "eta_years_bull_200_phase2": eta200_phase2,
        "eta_years_bull_200_journal_rate": eta_years(200, bull_rate),
        "eta_journal_rate_basis": "all bull episodes incl. timing-blocked; "
                                  "ceiling assuming 100% pass, NOT gate ETA",
        "bull_passed_rate_per_day_journal": round(bull_passed_rate, 4),
        "eta_years_bull_200_passed_rate": eta_years(200, bull_passed_rate),
        "eta_years_bull_200_forward_upper_bound":
            eta_years(200, bull_fwd_upper) if bull_fwd_upper else None,
        "universe_multiplier_for_200_in_1y":
            round(200 / (PHASE2_BULL_RATE * 365.25), 1),
        "universe_multiplier_for_200_in_2y":
            round(200 / (PHASE2_BULL_RATE * 730.5), 1),
        "accelerant_cost": "universe is frozen in K40 spec; changing it "
                           "= new K + new epoch, owner decision only",
        "verdict": verdict,
    }

def selftest():
    base = {"symbol": "BTCUSDT", "direction": "LONG", "regime": "BULL_TREND",
            "verdict": "TACTICAL GO"}
    rows = [dict(base, candle_close_utc="2026-12-20T12:00:00Z"),
            dict(base, candle_close_utc="2026-12-20T13:00:00Z"),   # chained
            dict(base, candle_close_utc="2026-12-20T20:00:00Z"),   # new ep
            {"symbol": "ETHUSDT", "direction": "SHORT",
             "regime": "SIDEWAYS_RANGE", "verdict": "WAIT",
             "verdict_original": "TACTICAL GO",
             "candle_close_utc": "2026-12-20T21:00:00Z"},
            {"symbol": "ETHUSDT", "direction": "NEUTRAL",
             "regime": "SIDEWAYS_RANGE", "verdict": "STAND ASIDE",
             "candle_close_utc": "2026-12-21T12:00:00Z"}]
    d = pacing(rows)
    assert d["directional_candidates"] == 4, d
    assert d["episodes_all_history"] == 3, d
    assert d["bull_episodes_forward"] == 2, d
    assert d["eta_years_bull_200_phase2"] > 3, d
    assert d["verdict"] == "PACING_ACCEPTABLE_MONITOR", d  # bull_fwd != 0
    assert d["eta_years_bull_200_passed_rate"] is not None, d  # 2 passed eps
    blocked = [dict(base, verdict="WAIT", verdict_original="TACTICAL GO",
                    candle_close_utc="2026-12-20T12:00:00Z"),
               dict(base, verdict="STAND ASIDE", direction="NEUTRAL",
                    candle_close_utc="2026-12-21T12:00:00Z")]
    b = pacing(blocked)
    assert b["bull_passed_gate_episodes_all_history"] == 0, b
    assert b["eta_years_bull_200_passed_rate"] is None, b  # 0/day, undefined
    assert b["eta_years_bull_200_journal_rate"] is not None, b  # ceiling only
    print("SELFTEST 8/8 PASS")

def parse_signals(text):
    # Cycle 173: one truncated tail line (kill mid-append) must degrade
    # to a counted skip, never crash CHECK; count stays visible.
    rows, bad = [], 0
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            d = json.loads(line)
            # Cycle 177: non-dict JSON counts as bad too
            # (would crash r.get() downstream, cf. equity c175).
            if isinstance(d, dict):
                rows.append(d)
            else:
                bad += 1
        except Exception:
            bad += 1
    return rows, bad

def main():
    if "--selftest" in sys.argv:
        selftest(); return
    rows, bad = parse_signals(open(J / "signals.jsonl").read())
    if bad:
        print(f"ALERT supply_pacing: {bad} unparsable signals.jsonl line(s) skipped")
    d = pacing(rows)
    d["unparsable_lines"] = bad
    (J / "SUPPLY_PACING.json").write_text(json.dumps(d, indent=1))
    ar = ["# إيقاع الإمداد — MaFin الأصلي (دورة 51، تشخيصي، ورقي/غير مثبت)",
          f"- verdicts: {d['verdicts_total']} في {d['journal_span_days']} يوم "
          f"({d['verdicts_per_day']}/يوم)",
          f"- حلقات اتجاهية: {d['episodes_all_history']} "
          f"({d['episodes_per_day_all']}/يوم) حسب النظام: {d['episodes_by_regime']}",
          f"- BULL_TREND: حلقات تاريخية {d['bull_episodes_all_history']}، "
          f"forward منذ epoch ‏K40: {d['bull_episodes_forward']} "
          f"في {d['k40_epoch_forward_days']} يوم",
          f"- ETA ‏200 حلقة BULL بمعدل Phase 2 ‏(37/746يوم): "
          f"{d['eta_years_bull_200_phase2']} سنة؛ 50 حلقة: "
          f"{d['eta_years_bull_50_phase2']} سنة",
          f"- ETA بمعدل كل حلقات BULL في الجورنال (شامل المحجوبة بالتوقيت، "
          f"سقف بافتراض مرور 100%، مش ETA البوابة): "
          f"{d['eta_years_bull_200_journal_rate']} سنة",
          f"- حلقات BULL عدّت البوابة فعليًا: "
          f"{d['bull_passed_gate_episodes_all_history']} تاريخيًا؛ "
          f"ETA ‏200 بالمعدل المرصود للمرور: "
          f"{d['eta_years_bull_200_passed_rate'] if d['eta_years_bull_200_passed_rate'] is not None else 'غير معرّف (المعدل صفر)'}",
          f"- مضاعف الكون اللازم لـ200 في سنة: x{d['universe_multiplier_for_200_in_1y']}"
          f" / سنتين: x{d['universe_multiplier_for_200_in_2y']} "
          f"(تغيير الكون = K جديد + epoch جديد، قرار مالك)",
          f"- الحكم: {d['verdict']} — MaFin-original edge NOT proven, paper only."]
    (J / "SUPPLY_PACING_AR.md").write_text("\n".join(ar) + "\n")
    print(f"SUPPLY_PACING bull_fwd={d['bull_episodes_forward']} "
          f"eta200_phase2_y={d['eta_years_bull_200_phase2']} "
          f"eta200_journal_y={d['eta_years_bull_200_journal_rate']} "
          f"verdict={d['verdict']}")

if __name__ == "__main__":
    main()
