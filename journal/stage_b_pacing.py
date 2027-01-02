#!/usr/bin/env python3
"""Stage B pacing — calendar denominator for the 200-trade gate
(PDCA cycle 44, non-K). Read-only vs v17 state; no network.

STAGE_B_V17.md states the Stage A rate (87 fills / 746d = 42.6/yr,
200 in ~4.7y) as static prose; this measures live pacing against it:
elapsed since owner adoption, expected fills lambda = rate x elapsed,
Poisson P(fills <= actual), projected milestone dates (30/50/100/200
closed) at the Stage A rate. Stage-A-derived projection, NOT a
promise; backtest-positive != edge-proven. Display only, no alert,
no gate/threshold change. Paper/UNPROVEN.
Writes STAGE_B_PACING.json + STAGE_B_PACING_AR.md next to this file.
`--selftest` runs exact synthetic fixtures, no network.
"""
import json, math, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
STATE_F = BASE / "turtle_v17_state.json"
STAGE_A_FILLS, STAGE_A_DAYS = 87, 746          # STAGE_B_V17.md
RATE_PER_DAY = STAGE_A_FILLS / STAGE_A_DAYS    # 0.11662...
GATE_CLOSED = 200
MILESTONES = (30, 50, 100, 200)


def poisson_cdf(k, lam):
    """P(X <= k) for Poisson(lam); exact series, k small here."""
    if lam <= 0:
        return 1.0
    term, total = math.exp(-lam), math.exp(-lam)
    for i in range(1, k + 1):
        term *= lam / i
        total += term
    return min(total, 1.0)


def pacing(adopted, now, closed, open_n):
    """Pure: pacing dict from adoption time + fill counts.
    Fills = closed + open (shadow cap-skips are not fills)."""
    elapsed_d = max((now - adopted).total_seconds() / 86400.0, 0.0)
    lam = RATE_PER_DAY * elapsed_d
    fills = closed + open_n
    p_le = poisson_cdf(fills, lam)
    if lam < 5:
        verdict = "TOO_EARLY_TO_JUDGE"
    elif p_le <= 0.05:
        verdict = "BEHIND_STAGE_A_PACE"
    elif p_le >= 0.95:
        verdict = "AHEAD_OF_STAGE_A_PACE"
    else:
        verdict = "ON_PACE"
    milestones = {str(m): (adopted + timedelta(days=m / RATE_PER_DAY)
                           ).date().isoformat() for m in MILESTONES}
    remaining = max(GATE_CLOSED - closed, 0)
    eta_days = remaining / RATE_PER_DAY
    observed = (round(closed / elapsed_d * 365.25, 2)
                if elapsed_d >= 30 and closed > 0 else None)
    return dict(
        adopted_primary_utc=adopted.isoformat(),
        elapsed_days=round(elapsed_d, 3),
        stage_a_rate_per_day=round(RATE_PER_DAY, 5),
        stage_a_rate_per_year=round(RATE_PER_DAY * 365.25, 1),
        closed=closed, open=open_n, fills_closed_plus_open=fills,
        gate_closed=GATE_CLOSED, gate_distance=remaining,
        expected_fills_lambda=round(lam, 3),
        poisson_p_fills_le_actual=round(p_le, 4),
        verdict=verdict,
        milestone_dates_at_stage_a_rate=milestones,
        remaining_days_at_stage_a_rate=round(eta_days, 1),
        gate_eta_date_at_stage_a_rate=(now + timedelta(days=eta_days)
                                       ).date().isoformat(),
        observed_closed_per_year=observed,
        observed_note=("estimable" if observed is not None else
                       "not estimable yet (needs >=30d and >0 closed)"))


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_state(path):
    """Cycle 181: truncated/non-dict/malformed v17 state must degrade
    to counted NO_DATA + ALERT, never crash the CHECK step (cycles
    172-180 pattern). Returns (state|None, adopted|None, error|None)."""
    try:
        state = json.loads(Path(path).read_text())
    except Exception as e:
        return None, None, f"unreadable_state:{type(e).__name__}"
    if not isinstance(state, dict):
        return None, None, "state_not_dict"
    ts = state.get("adopted_primary_utc") or state.get("started_utc")
    if not isinstance(ts, str):
        return None, None, "missing_adoption_ts"
    try:
        adopted = parse_ts(ts)
    except Exception:
        return None, None, "bad_adoption_ts"
    closed = state.get("closed_trades", 0)
    if not isinstance(closed, int) or isinstance(closed, bool) \
            or closed < 0:
        return None, None, "bad_closed_trades"
    for key in ("open_positions", "shadow_positions"):
        if not isinstance(state.get(key, []), list):
            return None, None, f"bad_{key}"
    return state, adopted, None


def main():
    if "--selftest" in sys.argv:
        return selftest()
    now = datetime.now(timezone.utc)
    state, adopted, error = load_state(STATE_F)
    if error:
        print(f"ALERT stage_b_pacing upstream state: {error}")
        out = dict(generated_utc=now.isoformat(), paper_unproven=True,
                   verdict="NO_DATA", upstream_state_error=error)
        (BASE / "STAGE_B_PACING.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=1))
        (BASE / "STAGE_B_PACING_AR.md").write_text(
            "# إيقاع Stage B — v17 (ورقي / غير مثبت)\n"
            f"- مفيش بيانات: حالة v17 غير مقروءة ({error})\n")
        print(json.dumps(out, ensure_ascii=False))
        return 0
    out = dict(generated_utc=now.isoformat(), paper_unproven=True,
               upstream_state_error=None,
               shadow_positions=len(state.get("shadow_positions", [])),
               **pacing(adopted, now, int(state.get("closed_trades", 0)),
                        len(state.get("open_positions", []))))
    (BASE / "STAGE_B_PACING.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1))
    ms = out["milestone_dates_at_stage_a_rate"]
    ar = f"""# إيقاع Stage B — v17 (ورقي / غير مثبت)
- الاعتماد: {out['adopted_primary_utc']} | عدى {out['elapsed_days']} يوم
- مقفول {out['closed']} + مفتوح {out['open']} من بوابة {out['gate_closed']} (باقي {out['gate_distance']})
- معدل Stage A: {out['stage_a_rate_per_year']}/سنة (87 صفقة/746 يوم، توقّع مش وعد)
- المتوقع لحد دلوقتي λ={out['expected_fills_lambda']} صفقة | P(الفعلي أو أقل)={out['poisson_p_fills_le_actual']}
- الحكم: {out['verdict']} (عرض فقط، مفيش تنبيه ولا تغيير بوابة)
- تواريخ متوقعة بمعدل Stage A: 30→{ms['30']} | 50→{ms['50']} | 100→{ms['100']} | 200→{ms['200']}
- الوصول للبوابة من دلوقتي: ~{out['remaining_days_at_stage_a_rate']} يوم ({out['gate_eta_date_at_stage_a_rate']})
- المعدل الفعلي: {out['observed_closed_per_year']} ({out['observed_note']})
"""
    (BASE / "STAGE_B_PACING_AR.md").write_text(ar)
    print(json.dumps(out, ensure_ascii=False))
    return 0


def selftest():
    t0 = datetime(2026, 12, 19, 16, 21, tzinfo=timezone.utc)
    cases = []
    # 1: ~0.69d in, 0 fills -> lambda 0.080, P(0)=e^-lam, too early
    r = pacing(t0, t0 + timedelta(hours=16.57), 0, 0)
    cases.append(("early", r["verdict"] == "TOO_EARLY_TO_JUDGE"
                  and abs(r["expected_fills_lambda"] - 0.080) < 0.002
                  and abs(r["poisson_p_fills_le_actual"]
                          - math.exp(-0.0805)) < 0.002
                  and r["observed_closed_per_year"] is None
                  and r["gate_distance"] == 200))
    # 2: milestone 200 = adoption + 200/rate days (1714.9d)
    expect = (t0 + timedelta(days=200 / RATE_PER_DAY)).date().isoformat()
    cases.append(("milestone200",
                  r["milestone_dates_at_stage_a_rate"]["200"] == expect
                  and abs(r["remaining_days_at_stage_a_rate"]
                          - 200 / RATE_PER_DAY) < 0.2))
    # 3: 365d, 0 fills -> lambda 42.6, P(0)~0 -> BEHIND
    r = pacing(t0, t0 + timedelta(days=365), 0, 0)
    cases.append(("behind", r["verdict"] == "BEHIND_STAGE_A_PACE"
                  and r["poisson_p_fills_le_actual"] < 0.001))
    # 4: 365d, 43 closed -> ON_PACE, observed ~43/yr
    r = pacing(t0, t0 + timedelta(days=365), 43, 0)
    cases.append(("onpace", r["verdict"] == "ON_PACE"
                  and abs(r["observed_closed_per_year"] - 43.0) < 0.1
                  and r["gate_distance"] == 157))
    # 5: 365d, 70 fills (60 closed + 10 open) -> AHEAD; fills incl open
    r = pacing(t0, t0 + timedelta(days=365), 60, 10)
    cases.append(("ahead", r["verdict"] == "AHEAD_OF_STAGE_A_PACE"
                  and r["fills_closed_plus_open"] == 70))
    # 6: poisson exact small values
    cases.append(("poisson", abs(poisson_cdf(0, 1.0) - math.e ** -1) < 1e-9
                  and abs(poisson_cdf(1, 1.0) - 2 / math.e) < 1e-9))
    # 7: load_state crash modes (cycle 181) degrade, never raise
    import tempfile
    bad = ['{"started_utc": "2026-12-19', '[1,2]', '{"closed_trades":2}',
           '{"started_utc":"not-a-date"}',
           '{"started_utc":"2026-12-19T16:21:00Z","closed_trades":"x"}',
           '{"started_utc":"2026-12-19T16:21:00Z","open_positions":5}',
           '{"started_utc":"2026-12-19T16:21:00Z","closed_trades":-1}']
    ok7 = True
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.json"
        for raw in bad:
            p.write_text(raw)
            st, ad, err = load_state(p)
            ok7 = ok7 and st is None and err is not None
        st, ad, err = load_state(Path(td) / "missing.json")
        ok7 = ok7 and st is None and err is not None
        p.write_text('{"started_utc":"2026-12-19T16:21:00Z",'
                     '"closed_trades":2,"open_positions":[{}]}')
        st, ad, err = load_state(p)
        ok7 = ok7 and err is None and ad == t0.replace(minute=21)
    cases.append(("load_state", ok7))
    for name, ok in cases:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    print(f"{sum(ok for _, ok in cases)}/{len(cases)} PASS")
    return 0 if all(ok for _, ok in cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
