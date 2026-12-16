# Batch 2 — Global Macro Masters (10)

> Educational framework, not financial advice. Hedge-fund records are mostly **self-reported / press-reported, not publicly audited** — labeled as such. Principles transfer to BTC; exact trades, leverage, and market-moving size do not. SMC/ICT-style structure reading = Hypothesis until backtested.

**How to use this batch:** macro = *bias filter + sizing permission*, never a 15m entry trigger. Entry/stop/size still come from the system (Jayce structure + regime gate); macro decides *which direction is allowed and how much risk*.

---

## 1. George Soros — Quantum Fund

- **Record (Reported, High):** Quantum reportedly gained 3,365% end-1969→end-1980 vs 47% S&P 500; long-run >20%/yr for ~4 decades, ~$40B investor profits through 2013 (reported). Sources: https://finabase.io/learn/articles/george-soros-and-reflexivity · https://github.com/knucklefat/occupy-ai/blob/HEAD/06-legendary-investors/stanley-druckenmiller-and-george-soros.md
- **Famous real trade — Black Wednesday, 16 Sep 1992 (Verified mechanics):** UK defended sterling in the ERM band (floor DM 2.7780) with high rates during recession; Bundesbank would not ease. Quantum shorted ~$10B sterling (position > fund capital, leveraged), Bank of England raised rates 10%→12%→announced 15%, spent reserves, still exited ERM. Pound fell ~15% vs mark; profit reported ~$1B on sterling, ~$2B incl. related European positions. Thesis was Druckenmiller's; Soros's contribution was sizing ("go for the jugular"). Sources: https://www.investopedia.com/ask/answers/08/george-soros-bank-of-england.asp · https://bigcapital.org/articles/soros-and-the-pound/
- **Principles:** reflexivity (price ↔ fundamentals feedback loop); find unsustainable pegs/promises where loss is capped by a published band and gain is uncapped (asymmetry first); fallibility — assume your thesis is flawed, find the flaw early; survive first, then press.
- **Sizing/risk:** small probe → enormous only when asymmetry + catalyst align. The ERM band capped adverse move (~6%) before entry — size was justified by *bounded* downside, not conviction alone.
- **Mistakes:** lost ≥$350M after 1987 crash; down ~22% by Apr 2000 on tech longs (reported). Reflexivity cuts both ways when you're the crowded side.
- **Transfer to BTC:** ✅ hunt "peg-like" structures: stablecoin depeg risk, funding-rate extremes (crowded perp longs = forced sellers), liquidation clusters above/below price, ETF flow vs spot liquidity imbalance. ❌ you cannot move BTC like Quantum moved sterling; no central bank defends a BTC band, so downside is NOT capped — never copy the leverage.
- **Testable rule:** *Crowded-peg fade:* when BTC funding > +0.10%/8h for 3 consecutive periods AND price fails to make a new 7d high, allow only short/pullback-short setups (no longs) until funding normalizes; backtest vs unconditional longs.

## 2. Stanley Druckenmiller — Duquesne / Quantum

- **Record (Reported, High):** Duquesne 1981–2010 ~30%/yr average since 1986, no reported losing year, ~$12B at closure (Bloomberg/Institutional Investor via press; self-reported, never fully audited). +11% in 2008 reported. Sources: https://www.stockeducation.com/stock-market-basics/stanley-druckenmiller/ · https://tradingprimer.com/wisdom/stanley-druckenmiller
- **Famous real trade:** originated the 1992 sterling short (initial ~$1.5B), Soros pushed to ~$10B (see Soros). Mechanics: recession + peg-defense rates + hostile Bundesbank = one-way policy break.
- **Principles:** liquidity/central-bank direction > earnings; "bet big when everything lines up, tiny when unsure"; capital preservation + home runs, not batting average; exit fast when thesis breaks, ego last.
- **Sizing/risk:** extreme concentration ONLY with capped downside + catalyst; otherwise small/absent. Most of the time he was not maximally invested.
- **Mistakes:** Mar 2000 bought ~$6B tech he had called a bubble, lost ~$3B in ~6 weeks (reported) — FOMO override of own thesis. Left Soros 2000.
- **Transfer to BTC:** ✅ macro liquidity overlay: Fed path, DXY, real yields, ETF net flows, stablecoin supply growth as risk-on/off permission; size up only when macro + structure + regime agree. ❌ 30-yr no-losing-year record is not replicable at retail leverage; concentration without a capped downside = ruin path in BTC.
- **Testable rule:** *Liquidity permission:* longs allowed at full size only if (DXY 20d trend down OR flat) AND (BTC ETF 5d net flow ≥ 0 OR stablecoin supply 30d rising); else half size / shorts only. Backtest the filter on/off.

## 3. Paul Tudor Jones — Tudor Investment

- **Record (Reported, High):** Tudor BVI ~19.5%/yr to 2013, one losing year 2008 (−4.9%) per NYT-reported investor materials; 1987 +125.9% net after fees (NYT) / +62% in Oct 1987 (Market Wizards); 1990 Japan puts +87.4%. Later decay: ~5%/yr 2010–12. Sources: https://en.wikipedia.org/wiki/Tudor_Investment_Corporation · https://www.equationseries.com/books/trading/companies/tudor-investment-corp/
- **Famous real trade — Black Monday 1987:** research director Peter Borish overlaid 1987 vs 1929 pre-crash path; Tudor short equities/puts into 19 Oct 1987 (Dow −22.6%). Mechanics: analog + overextension + defined-risk puts, not prophecy.
- **Principles:** defense first ("think about what can go wrong"); 5:1 reward:risk target; never average losers; 200-day MA as regime line; losers averaged down = account death (1979 cotton: added to loser, clients lost 60–70%).
- **Sizing/risk:** risk defined before entry; asymmetric options when crash convexity is cheap.
- **Mistakes:** 1979 cotton averaging; 1994 short-sale SEC settlement ($800k penalty, 1996); macro drought 2010s fee cuts/redemptions.
- **Transfer to BTC:** ✅ 5:1 or skip, hard stop, no averaging down, daily/200DMA regime filter, buy convexity (options) only when IV cheap vs realized. ❌ 1929-analog pattern matching is Hypothesis (Low) — survivorship in analog selection.
- **Testable rule:** *Asymmetry gate:* take only setups with planned TP2 ≥ 3R and stop ≤ 1.5×ATR(14,15m); measure expectancy vs all GO signals. (MaFin already caps TP1 ≤1.2R — test whether 3R runner improves total R.)

## 4. Bruce Kovner — Caxton Associates

- **Record (Reported, High):** Caxton 1983–2011 ~21%/yr net average; first decade 55.6%/yr gross (own 2003 speech), Sharpe 1.68; one losing year 1994 (−2.5%); >$12B cumulative investor gains (LCH). Sources: https://www.edgechat.ai/bruce-kovner. · https://whynext.co/master/kovner-en.html
- **Famous real trade — 1977 soybeans (the anti-trade):** $3,000 borrowed on credit card → spread position (long Jul / short Nov, $400 margin vs $2,000 outright) grew account to ~$45k; broker talked him into lifting the short hedge at record highs; limit-down same day → $22–25k. Lesson: hedge removal = unplanned risk doubling.
- **Principles:** form multiple mental pictures of the world, wait for market to confirm one; technicals for timing/stops, fundamentals for direction; position size set so a normal adverse move doesn't impair judgment ("long gamma" mindset).
- **Sizing/risk:** stops placed where thesis is wrong (below consolidation), add only after pullbacks; risk per idea small enough to sleep.
- **Mistakes:** soybean hedge-lift; 1994 bond rout −2.5% then returned 60% of capital rather than push (discipline, not mistake).
- **Transfer to BTC:** ✅ scenario tree before entry (bull/base/bear + invalidation each), spread thinking (BTC vs ETH relative strength instead of outright), never remove a hedge/stop mid-trade to "make more". ❌ interbank FX size/liquidity access doesn't transfer.
- **Testable rule:** *Confirmation rule:* macro bias alone never enters; require 15m BOS/CHoCH in bias direction within last 8 bars + PAC candle aligned. Compare vs bias-only entries.

## 5. Michael Marcus — Commodities Corporation

- **Record (Reported, Medium — single-source lineage):** $30k company account Aug 1974 (+$100k later, withdrawals + ~30%/yr internal expense charge) → ~$80M in ~10 years per his Market Wizards interview; no public audited series. Sources: https://en.wikipedia.org/wiki/Michael_Marcus_(trader) · http://catalogimages.wiley.com/images/db/pdf/9781118858691.excerpt.pdf
- **Famous real trade — corn blight 1970/71:** $3,000 → $30,000 riding 1970 corn blight; 1971 repeated thesis with borrowed $20k, lost his $30k + $12k of the loan. "Blight never strikes twice" — last year's catalyst is not this year's edge.
- **Principles:** three confirmations — fundamentals, technicals, market tone; bet bigger when all three align; cut losses, let winners run; mentored by Ed Seykota (systematic trend).
- **Sizing/risk:** scale with confirmation count; borrowed-money concentration after a win = ruin setup.
- **Mistakes:** 1971 corn repeat; early adviser-following wipeouts.
- **Transfer to BTC:** ✅ 3-confirmation stack maps cleanly: Jayce structure (technical) + Gemini regime (tone) + macro/derivatives (fundamental) — trade only 3/3, half size 2/3. ❌ 2,500× decade required 1970s commodity trends + leverage; do not extrapolate.
- **Testable rule:** score every signal 0–3 confirmations; report expectancy by score bucket in Phase 2 ledger; require monotone improvement or drop the stack.

## 6. Michael Steinhardt — Steinhardt Partners

- **Record (Reported, High):** 1967–1995, 24.5%/yr after fees (1% + 20% performance), $10k → ~$4.8M vs ~$190k S&P (Forbes). Sources: https://en.wikipedia.org/wiki/Michael_Steinhardt · https://stg.forbesindia.com/printcontent/37524
- **Famous real trade — 1994 foreign-bond carry (the killer):** borrow short ~3%, own long European bonds ~6%+, reportedly ~$30B bonds vs $4.6B capital (~6.5×); Fed hiked 25bp 4 Feb 1994 → global bond rout → fund −31% in 1994. Recovered +26% in 1995, then closed voluntarily.
- **Principles:** "variant perception" — researched view different from consensus; high turnover, long+short, block trading; know consensus positioning before fading it.
- **Sizing/risk:** aggressive leverage on carry = hidden short-volatility; a ~5% bond move erased a third of the fund.
- **Mistakes:** 1994 leverage; early-90s Treasury-note settlement ($70M total fine, firm had made $600M on positions, settled).
- **Transfer to BTC:** ✅ variant perception checklist: what is consensus (funding/OI/positioning), what do I know differently, what proves me wrong. ❌ funding-rate carry harvesting at leverage = Steinhardt 1994 with faster liquidation; basis trades need margin buffer ≥3× worst historical move.
- **Testable rule:** *Carry stress cap:* any funding/basis position sized so a 3× 99th-percentile 24h BTC move loses ≤1% equity; simulate on 2y data before live.

## 7. Julian Robertson — Tiger Management

- **Record (Reported, High):** 1980 $8.8M → ~$21B peak 1998; 31.7%/yr after fees 1980–98 vs 12.7% S&P (own closing letter); lost money in only 4 of 21 years. Sources: https://www.edgepedia.org/tiger-management · https://world-live-iota.vercel.app/master/julian-robertson-en.html
- **Famous real trade — Oct 1998 yen:** large short yen position; yen spiked during LTCM/Asian-crisis unwind; reported ~$2B lost in hours/days (press estimates vary). Then 1999: refused/shorted tech bubble, −~19% vs S&P +21%, redemptions $21B→~$6B, closed Mar 2000 — weeks before Nasdaq peak. Right thesis, fatal timing/size.
- **Principles:** buy best 20 / short worst 20 (fundamental stock selection); deep research, verify physically (bought cars to test short thesis); risk rule: ≤5% capital on one bet (reported).
- **Sizing/risk:** concentration in researched names, but macro overlay positions grew beyond equity-book risk discipline.
- **Mistakes:** yen size vs stressed liquidity; shorting momentum bubble without timing catalyst; investor-base mismatch.
- **Transfer to BTC:** ✅ long strongest / short weakest relative-strength basket (BTC vs alts) instead of single-coin hero trades; verify claims with data, not narrative. ❌ shorting a BTC mania on valuation alone = Tiger 1999; need regime/catalyst trigger.
- **Testable rule:** *Relative strength pair:* long top-3 30d RS coins / short bottom-3, dollar-neutral, rebalance weekly, stop basket at −2R; compare vs BTC-only trend.

## 8. Jim Rogers — Quantum co-founder, commodities

- **Record (Reported, Medium):** Quantum first decade ~4,200% (or 3,365% end-1969→1980 by company history) vs ~47% S&P; attribution Soros vs Rogers unresolved. Retired 1980 at 37; no comparable public record since. RICI index (1998) +240% Jul 1998→early 2007 reported. Sources: https://www.edgechat.ai/jim-rogers. · https://whynext.co/master/jim-rogers-en.html
- **Famous real trade — 1998 commodities bull:** after ~2 decades of depressed prices/underinvestment, launched RICI Aug 1998; commodities supercycle followed (index ~+194% by 2004 per Fortune). Mechanics: supply destruction → shortage → multi-year price rise.
- **Principles:** buy value after long bear markets, wait for catalyst; supply/demand extremes; think in decades; do your own field research; "wait until money is lying in the corner, then pick it up."
- **Sizing/risk:** patience as risk control — few trades, long holds, no leverage heroics in public record.
- **Mistakes:** perpetual crash/bubble calls with poor timing (Hypothesis, Medium — commentator record unaudited); China/commodity bullishness held through deep drawdowns.
- **Transfer to BTC:** ✅ cycle thinking: post-capitulation accumulation zones (MVRV/realized price extremes) for spot, sized to hold years; supply schedule (halving) as known catalyst calendar. ❌ decade-horizon commodity logic gives zero 15m timing edge; never use it to override stops.
- **Testable rule:** *Cycle accumulation:* spot DCA only when BTC < realized price OR MVRV < 1.0, pause when MVRV > 3.0; backtest vs calendar DCA on full history.

## 9. Louis Bacon — Moore Capital

- **Record (Reported, High):** Moore Global ~31%/yr after fees 1990–2000 (Institutional Investor), 86% in 1990; Remington ~17.6%/yr net long-run, >21,000% cumulative (reported); Sharpe 1.77 (1995–99) vs Quantum 0.69. Returned outside capital 2019. Sources: https://www.edgepedia.org/louis-bacon · https://www.turtletrader.com/bacon/
- **Famous real trade — 1990 Nikkei short + Kuwait:** short Nikkei into Japan collapse + positioned for Iraq invasion of Kuwait (short stocks / long oil) → +86% first full year (attribution split varies by source).
- **Principles:** top-down rate-cycle macro; trade around long-term themes actively (add/trim); cut losers fast, don't wait for fundamentals to rescue; best risk control at size (PTJ quote).
- **Sizing/risk:** low volatility for macro, low equity correlation; returned $1.5B in 1999 to restrain size — capacity discipline.
- **Mistakes:** 2010s macro drought, disappointing late returns → closed to outsiders 2019; secrecy makes trade-level audit impossible.
- **Transfer to BTC:** ✅ theme + active trading around it (core bias, tactical 15m entries/exits), volatility targeting: size inversely to ATR percentile. ❌ geopolitical anticipation is not a repeatable retail edge (Hypothesis).
- **Testable rule:** *Vol targeting:* position risk% × (median 90d ATR / current ATR), capped [0.5×, 1.5×]; compare drawdown/return vs fixed risk in Phase 2.

## 10. Paul Singer — Elliott Management

- **Record (Reported, High):** founded 1977 with $1.3M; ~13–14%/yr net since 1977, only 2 losing years in ~48 (reported); ~$80B AUM 2026. Sources: https://www.edgepedia.org/elliott-management · https://freenance.io/funds/elliott-investment-management/
- **Famous real trade — Argentina holdout 2001–2016:** bought defaulted Argentine bonds at ~15–30¢ (Elliott held ~$630M face; cost estimates ~$48M for NML position — figures vary by source), refused restructurings, won pari passu ruling (2012), seized ARA Libertad in Ghana (2012), settled 2016: ~$4.65B to holdouts, ~$2.4B to Elliott/NML. Mechanics: legal claim + patience + catalyst (new government), not price prediction.
- **Principles:** buy distressed claims with legal/structural edge; hedge tail risk always (portfolio volatility protection); asymmetric payoff, controlled downside; never depend on market mood.
- **Sizing/risk:** position sized to survive 15 years of illiquidity/litigation; hedges bleed small to avoid ruin.
- **Mistakes:** reputational/political cost; activist campaigns sometimes fail; return figures are firm-reported.
- **Transfer to BTC:** ✅ distressed-entry mindset: buy forced-liquidation dislocations only with predefined exit and survival sizing; always budget hedge cost. ❌ no legal claim exists in BTC perps — no court will make price pay you; patience without edge = bag-holding.
- **Testable rule:** *Liquidation dislocation:* after >$500M long liquidations in 24h AND price reclaims 15m VWAP, long with stop below liquidation low, target 2R; backtest event study vs random entries.

---

## Batch synthesis — macro overlay for MaFin (Recommendation)

1. **Permission layer (Druckenmiller/Bacon):** liquidity regime (DXY, real yields, ETF flows, stablecoin supply) sets max risk: full / half / flat.
2. **Asymmetry gate (Soros/PTJ):** no trade without bounded loss + ≥3R path; crowded funding = peg about to break — fade only with catalyst.
3. **Confirmation stack (Marcus/Kovner):** macro + Jayce structure + Gemini regime must align; 2/3 = half size, ≤1/3 = STAND ASIDE.
4. **Anti-ruin rules (Steinhardt/Robertson/Jones):** no averaging losers, no leveraged carry without stress cap, no valuation shorts into momentum, ≤1% risk/trade until 200-trade OOS gate passes.
5. **Cycle layer (Rogers/Singer):** spot accumulation/distress rules separate from 15m perp system; never mix horizons in one position.
