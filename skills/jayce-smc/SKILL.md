---
name: jayce-smc
description: Jayce SMC market-structure method (key levels, supply/demand zones, BOS/CHoCH, liquidity sweeps, PAC confirmation, HTF POI confluence) merged with masters' risk/validation discipline. Use for SMC/structure analysis of BTC/crypto and MaFin Jayce engine work. SMC/ICT edge = Hypothesis (Low) until OOS-backtested per quant-strategy-audit.
---

# Jayce SMC — Structure Map + Masters Discipline

References in `references/`: rulebook, zones, execution SOP, quant models, evidence & validation, source video notes, full compendium.

## Core method (from user's Jayce compendium)
- **Key level** = peak/trough that created the extreme move (downtrend: peak that made lowest low). Range-internal peaks are NOT key levels. Level flips on clear break (>30% body closed outside); wick poke = sweep, not breakout.
- **Market cycle:** LTF trend ends at HTF key level/POI. High-probability setup = LTF cycle completion + reversal confirmation aligned with HTF direction. Never trade ambiguous mid-range.
- **Zones:** supply/demand shelves at pre-break extremes, quality tiers, breaker flips, EQH/EQL liquidity pools, FVG with 5-gate filter, OTE 0.5–0.786.
- **Confirmation (PAC):** direction-aware marubozu/pinbar at location (bearish candle never confirms a long — fixed 2026-12-14), 2-candle hold, volume surge, sweep+reclaim. DOJI = no trade.
- **Plan:** entry at zone, stop beyond distal + ATR buffer, targets at opposing liquidity/magnets, RR ≥ 1.5–2.5 or skip.

## Masters overlay (non-negotiable)
- Livermore/Darvas/Wyckoff ≈ Jayce location logic — and all three show location without sizing = ruin (Livermore bankrupt twice). Risk 0.5–1%/trade, hard stop, daily/weekly caps (see btc-trading-masters).
- Simons/Renaissance: structure labels are retrospective until proven causal + OOS. Every Jayce rule is a hypothesis with a test: ≥200 non-overlapping OOS trades, costs+funding, DSR ≥ 0.65 before scaling.
- Millennium pod stops per signal family: −5R halve size, −7.5R disable family until revalidated.
- Buffett/Marks: cash/STAND ASIDE is the default position; trade only forced-seller / high-asymmetry locations.
- Dennis/Turtles: if the rule can't be written exactly and followed mechanically, it isn't a system yet.
