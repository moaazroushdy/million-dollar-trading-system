# MaFin-original — planned-RR payoff-template audit (cycle 50, non-K)
Directional verdicts: 14; unique rr_tp2: {1.65: 4, 1.77: 8, 1.87: 1, 1.88: 1}; verdict: **RR_DISCRIMINATES_QUEUE_K_SPEC**

- BEAR_TREND|SHORT: n=1 rr=[1.87] stdev=0.0 breakeven win%=34.8 stop_atr None..None
- BULL_TREND|LONG: n=5 rr=[1.65, 1.88] stdev=0.092 breakeven win%=37.7 stop_atr 1.9997..2.8658
- CHOP_HAZARD|SHORT: n=1 rr=[1.77] stdev=0.0 breakeven win%=36.1 stop_atr 4.1868..4.1868
- SIDEWAYS_RANGE|SHORT: n=7 rr=[1.77] stdev=0.0 breakeven win%=36.1 stop_atr 2.9247..3.6601
- RR>=1.7: kept 10 killed 4 cells ['BEAR_TREND|SHORT', 'BULL_TREND|LONG', 'CHOP_HAZARD|SHORT', 'SIDEWAYS_RANGE|SHORT']
- RR>=1.8: kept 2 killed 12 cells ['BEAR_TREND|SHORT', 'BULL_TREND|LONG']
- RR>=2.0: kept 0 killed 14 cells []

Paper only. MaFin-original edge NOT proven. No gate changed.
