# Calibration: 50 Real Trades of a Profitable Hyperliquid Trader (2026-12-15)

Trader: wallet `0x1116b5fcc070945062e8879841c29807db373d0d` (Hyperdash). Account ~$3.71M, all-time PnL +$3.32M, 218 trades, win rate 62.8% overall. Sample: 50 most recent closed trades, Nov 22–Dec 14 2026 (raw data `trades50_0x1116.json`). Caveat: survivorship bias (chosen because profitable), one trader, one regime (mostly falling BTC 63k→44k then bounce), possible small gap in consecutive rows behind page gate. Hypothesis calibration, not proof.

## Measured (Verified from sample)
- Net +$2,188,935 · 34W/16L · win rate 68% · profit factor 14.3
- Avg win +$69,215 vs avg loss −$10,274 → **payoff 6.7×** (median 5.1×)
- **Top 5 trades = 81% of net profit**; top 3 = 68%. Best: BTC short $8.5M notional, 48,308→44,095, +$740k in 16h.
- Loss control: median loss = **0.088% of account**, worst loss 0.88% — **zero losses above 1%**. Median win 0.45% of account.
- Exit move: winners exited at median **+1.89%** price move; losers cut at median **−0.40%** adverse move.
- Hold: median 5.9h (winners 5.7h, losers 7.8h); mean 11.4h. Several 3–10 minute instant invalidations.
- Sizing: median notional 0.36× account; only 7/50 trades >1× account, 4/50 >2× — and the >2× trades are the profit engine (pressing).
- Direction: shorts 18/50 trades but **72% of profit**, 78% win rate vs longs 62% — regime-aligned side paid.
- Concentration: BTC+ANT+HYPE = 35/50 trades, ~94% of profit. Specialization, not alt diversification.
- Funding negligible vs PnL (largest −$3.8k on +$439k trade).

## Skill fine-tuning applied (what changed)
1. **Payoff gate raised:** target ≥4× stop distance (was RR ≥1.5–2.5). Sample payoff 6.7× avg / 5.1× median; MaFin's +0.63R/−0.91R shape is the opposite and must invert.
2. **Realized-loss cap:** hard cap 1% account per trade, typical planned risk 0.1–0.5% (median realized loss 0.088%). 0.5–1% risk is the ceiling for A+ setups only, not default.
3. **Tiered pressing:** base notional ~0.3–0.4× account; >1× only when macro+structure+regime stack aligns (Marcus 3-confirmation); >2× rare (4/50) and only trend-aligned.
4. **Time stop:** median hold ~6h, review at 12h, exit by 24h if no progress toward target — losers held longer than winners (7.8h vs 5.7h) is the leak to plug. MaFin 90-min eval window is too short for this style; evaluate 6–24h horizons.
5. **Adverse-move invalidation:** cut at ~0.4–0.5% adverse move on majors (scaled by ATR), including instant exit when thesis breaks in minutes — no waiting for candle close on invalidation.
6. **Direction permission:** size the regime-aligned side 2–3× the counter side; counter-trend trades smaller and faster (shorts paid 72% in a down regime).
7. **Specialize:** 2–3 instruments you know deeply > 12 correlated alts. Diversify by signal family, not by ticker.
8. **Optimize payoff, not win rate:** top-5 concentration means missing the 5 big press trades = missing the month. Journal must track "did we press the A+ setup?" separately.
