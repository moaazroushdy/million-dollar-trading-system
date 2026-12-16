# Mathematics of $1M

Expectancy E[R] = p·W − (1−p)·L. Monthly growth g ≈ n·E·risk. Months to +$1M from capital C: ln(1+1e6/C)/ln(1+g).

| Capital | 0.1R,0.5%,50/mo | 0.2R,0.5%,50/mo | 0.1R,1%,100/mo | 0.3R,1%,50/mo |
|---|---|---|---|---|
| $1k | 23.3y | 11.8y | 6.0y | 4.1y |
| $10k | 15.6y | 7.9y | 4.0y | 2.8y |
| $50k | 10.3y | 5.2y | 2.7y | 1.8y |
| $100k | 8.1y | 4.1y | 2.1y | 1.4y |

Win rate needed: payoff 1× → 60% for 0.2R; payoff 2× → 40%; payoff 4× → 24%; payoff 6.7× → 15.6%.

Kelly f* = p − (1−p)/payoff. Trade ¼–½ Kelly max, cap risk 1% pre-proof. Ruin: risking 2%+ with E≤0.1R gives drawdowns >50% with high probability over 500 trades; leverage does not change expectancy, only variance/ruin speed.

Sample size: to distinguish E=0.1R from 0 at payoff 4 (σ≈2.2R) needs n≈(1.96·2.2/0.1)²≈1,860 trades for tight CI; 200 trades only detects E≳0.3R. Hence DSR + CI gates, and why Phase 2's 84 optimizer trades cannot prove edge either way — but negative point estimate + DSR 0 = no scaling.
