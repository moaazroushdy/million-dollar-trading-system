# PDCA Cycle 16 — Bootstrap/Subperiod Audit of v11 (2026-12-18, K=31 unchanged)

Skills: quant-strategy-audit + btc-trading-masters + thinking-project-pipeline.
Audit only (pre-listed Cycle 15 candidate C, frozen in
`PDCA_CYCLE16_PREFLIGHT.md` before execution; script
`pdca_cycle16_bootstrap_audit.py`, results `PDCA_CYCLE16_RESULTS.json`,
seed 20261218, 20,000 resamples). No new hypothesis, K stays 31,
champion/Stage B/gate untouched by design.

## Verdict: FRAGILE (both frozen triggers fired)
v11's E=+0.431 pod-R at n=69 is **not distinguishable from luck** at
any conventional confidence level. Gate verdict unchanged: NOT passed,
paper only, no live money, no signal selling. Stage B 0/200.

## Evidence (1.5x friction + funding, pod-R; validity n=69, +29.72, E+0.4307 exact)
- sd of net_r = **3.381** (payoff-5.6 variance), SE = 0.407 — the
  standard error is ~94% of the point estimate itself.
- IID bootstrap: 95% CI **[-0.238, +1.341]**, P(E<=0)=**13.5%**,
  P(E<0.15 gate)=25.8%.
- Week-block bootstrap (49 weeks, respects clustering): 95% CI
  [-0.227, +1.366], P(E<=0)=**13.5%**, P(E<0.15)=26.2%. Clustering
  barely widens it — variance is tail-driven, not week-driven.
- Chronological halves: E **+0.137** (n=34) -> **+0.716** (n=35).
  Thirds: **-0.011 / +0.271 / +1.032** — the last third alone is
  +23.72 of +29.72 total (80%). The "edge" is concentrated in the
  most recent regime of the mined window; the first 23 trades netted
  ~zero. This is exactly the shape regime-fitted sizing produces.
- Concentration: removing top-1 winner E=+0.104, **top-2 flips E to
  -0.042**, top-3 -0.158 (known). Leave-one-symbol-out stays positive
  (min +0.123 without AVAX, max +0.555 without DOT) — not one symbol,
  but two trades.
- Direction: long E=-0.060 (36), short E=+0.966 (33) — unchanged story.
- Sample-size math: at observed E/sd, n=**237** trades for a 95% CI
  lower bound >0, n=**381** for 80% power. At Stage A rate 33.8/yr
  that is **7.0 / 11.3 years**; even the frozen 200-trade gate
  (~5.9y) is slightly underpowered if forward E/sd matches Stage A.
  The gate stays frozen regardless — this quantifies, not relaxes, it.

## ACT / decision (per frozen rule)
- Classification FRAGILE => **K=32 must attack frequency/universe,
  not exit-tuning and never selection** (selection falsified 4 ways;
  exit-tuning on 69 tail-driven trades re-mines the same 2 winners).
  More independent trades is the only lever that shrinks a CI whose
  width is the binding constraint. Universe expansion with a
  data-quality gate on the v11 base is now the top K=32 candidate;
  exit-side 120/30 demoted behind it.
- v11 remains champion, Stage B forward journal continues untouched
  (0 open / 0 closed). Nothing here authorizes live money or selling;
  if anything it hardens the paper-only line with numbers.
- Lesson -> GEMINI_STUDIO_INSTRUCTIONS v1.5: report SE/CI and
  chronological thirds beside every Stage A E; an E smaller than its
  own SE is a hypothesis, not a result.
