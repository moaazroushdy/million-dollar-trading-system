# Jayce — Tools Roadmap

Build detail for `jayce-smc-compined.md`: 14 proposed tools in 4 tiers (confluence scorer, PAC classifier, zone-freshness tracker, sweep detector, MTF alignment matrix, cycle detector, structure-break validator, risk calculator, hybrid AI assistant, pattern trainer, repainting detector, PDCA journal, semi-auto execution, news filter), recommended build order, and tech stack. Proposals, not built or validated systems. Open when planning tooling.

---

## TIER 1: QUICK WINS (Build This Week)

### 1. The "Jayce Confluence Scorer" Dashboard
**What it does:** Auto-scores every setup against the 10-layer confluence matrix from the SOP.

**Build it as:**
- A Python/JS overlay on your HELIOS chart or a side panel
- Input: Swing data, OB coordinates, FVG ranges, volume, cycle phase
- Output: Score 0–10 with color coding (Green=10/10, Red=<7)

**Key logic:**
```python
def score_setup(htf_bias, cycle, sweep, choch, zone_tier, premium_discount, 
                pac_candle, ltf_confirm, volume_spike, risk_reward):
    score = 0
    if htf_bias == trade_direction: score += 1  # Layer 1
    if cycle_aligned: score += 1                  # Layer 2
    if sweep_reclaimed: score += 1                # Layer 3
    if choch_or_bos: score += 1                   # Layer 4
    if zone_tier in [1,2]: score += 1             # Layer 5
    if in_premium_or_discount: score += 1         # Layer 6
    if pac_candle in ['Marubozu','Pinbar']: score += 1  # Layer 7
    if ltf_chooch_or_bos: score += 1              # Layer 8
    if volume > avg_10 * 1.5: score += 1          # Layer 9
    if risk_reward >= 2.5: score += 1             # Layer 10
    return score
```

**Impact:** Stops you from taking 6/10 setups. Forces discipline.

---

### 2. PAC Candle Classifier (Auto-Labeling)
**What it does:** Automatically classifies every candle on your entry timeframe as Marubozu / Pinbar / Doji / Normal with confidence %.

**Build it as:**
- TradingView Pine Script or Python TA-Lib overlay
- Rules:
  - **Marubozu:** Body > 80% of total range
  - **Pinbar:** Wick on one side > 2× body, body in upper/lower third
  - **Doji:** Body < 10% of total range
  - **Normal:** Everything else

**Enhancement:** Add volume context. A Marubozu on 3× average volume = "High Pressure Confirmed." A Marubozu on low volume = "Weak Marubozu — caution."

---

### 3. Zone Freshness Tracker
**What it does:** Tracks every OB, FVG, and SD zone you draw and auto-deletes or fades them when:
- Price closes through the opposite side
- Zone has been tested twice
- Zone is older than 20 candles on its timeframe

**Build it as:**
- A TradingView indicator that stores zone coordinates in `var` arrays
- Visual: Fresh zones = solid color. Tested once = dashed. Dead = hidden or grayed out

**Jayce Rule enforced:** *"If price closes through a zone, delete it immediately."* The tool does it for you so you don't get emotionally attached to old zones.

---

### 4. Liquidity Sweep Detector with Reclaim Alert
**What it does:** Draws a box around equal highs/lows. When price sweeps the level (wick or close beyond) and reclaims within 2 candles, it fires an alert.

**Build it as:**
- Pine Script or Python (ccxt + websocket)
- Detects: Equal highs (within 0.1% for BTC), equal lows
- Alert conditions:
  1. Price touches/breaks the equal high/low
  2. Reclaims within N candles
  3. Volume on sweep candle > average

**Alert message:** `"SWEEP + RECLAIM on BTC/USDT at $75,400. Check for CHoCH and zone entry."`

---

## TIER 2: POWER TOOLS (Build This Month)

### 5. Multi-Timeframe Alignment Matrix
**What it does:** A single dashboard showing structure alignment across 3 timeframes.

**Display:**
```
        BIAS    STRUCTURE     CYCLE PHASE     LIQUIDITY DIR
Daily:  BULL    HH/HL         Markup          Buy-side above
4H:     BULL    HH/HL         Markup          Buy-side above  
1H:     BULL    CHoCH→BOS     Early Markup    Internal below

STATUS: ✅ ALIGNED — Only long setups allowed
```

**Logic:** If Daily=Bearish, 4H=Bullish → Status = `⚠️ COUNTER-TREND — Reduce size 50% or skip`

**Build:** Python backend pulling OHLC from exchange API, frontend with Streamlit or React.

---

### 6. Market Cycle Phase Detector
**What it does:** Auto-classifies current cycle phase using:
- Volume trend (increasing/decreasing)
- Structure pattern (HH/HL vs LH/LL vs range)
- ATR expansion/contraction
- Time since last major swing

**Output:** Label on chart: `📊 ACCUMULATION` / `📈 MARKUP` / `📉 DISTRIBUTION` / `📉 MARKDOWN`

**Jayce Integration:** Block shorts in Markup. Block longs in Markdown. Only range-trade in Accumulation/Distribution.

---

### 7. The "Structure Break" Validator
**What it does:** When your indicator or eye spots a potential BOS/CHoCH, this tool validates it against Jayce's rules before you act.

**Validation checklist:**
- [ ] Body close beyond level (not wick)
- [ ] Displacement: candle body > 1.5× ATR
- [ ] Volume > average of last 10 candles
- [ ] Preceded by liquidity sweep (for CHoCH)
- [ ] Next candle is Marubozu or strong continuation (not Doji)

**If 4/5 pass:** `✅ VALID BOS/CHoCH`  
**If <4 pass:** `❌ FALSE BREAK — Wait for confirmation`

---

### 8. Auto Risk Calculator + Position Sizer
**What it does:** One-click calculation based on Jayce's rules.

**Input:** Entry price, stop price, account balance, risk % (default 1%), BTC or USD account  
**Output:**
```
Stop Distance: $840
Risk Amount: $100 (1% of $10,000)
Position Size: 0.119 BTC
Leverage: 1x (spot) / Max 3x (margin)
R:R to Target 1: 1:2.3
R:R to Target 2: 1:4.1
```

**Integration:** Link to your broker API (Binance, Bybit) for one-click order placement.

---

## TIER 3: AI & HYBRID SYSTEMS (Build Over 1–3 Months)

### 9. The "Jayce Bot" — Hybrid AI Assistant
**What it does:** A local AI (running on your machine, not cloud) that watches your chart and speaks alerts.

**Architecture:**
- **Screen capture** every 5 seconds (or TradingView webhook data)
- **Vision model** (local LLaVA or CLIP) reads the chart structure
- **Rule engine** (the SOP hardcoded) evaluates what the AI sees
- **Voice output:** `"Demand zone at 74,800. Waiting for sweep below 74,500 and bullish Marubozu reclaim."`

**Why local:** You don't want chart data going to OpenAI. Use Ollama + local LLM.

---

### 10. Pattern Recognition Trainer (Assignment Simulator)
**What it does:** Replicates Jayce's 20 course assignments as an interactive quiz.

**How it works:**
- Shows you a random historical BTC chart segment
- You draw structure, mark zones, classify pullback/breakout/range
- AI compares your drawing to the "Jayce standard" and scores accuracy
- Tracks your improvement over time

**Build:** Python + matplotlib interactive charts, or a web app with canvas drawing.

**Metrics tracked:**
- Structure accuracy (% of correct swing points)
- Zone classification accuracy (Tier 1 vs 2 vs 3)
- Pullback vs Range misclassification rate
- Time to analyze (should decrease with practice)

---

### 11. Repainting Detector
**What it does:** Tests whether your HELIOS indicator or any SMC indicator repaints (moves signals after candle close).

**Critical for Jayce:** If your indicator moves a BRK or HLD label 3 candles later, your backtests are useless.

**Build:**
```python
# Save indicator output at candle close
# 5 candles later, check if the label moved
def detect_repainting(candle_data, indicator_func):
    signals_at_close = []
    signals_later = []
    for i in range(len(candle_data)-10):
        signal = indicator_func(candle_data[:i+1])  # As it appeared at close
        future_signal = indicator_func(candle_data[:i+6])  # 5 candles later
        if signal != future_signal:
            return f"REPAINTING detected at candle {i}"
    return "NO repainting detected"
```

---

### 12. The PDCA Trade Journal (Auto-Analytics)
**What it does:** After every trade, it auto-fills most fields and runs weekly analytics.

**Auto-captured:**
- Entry/exit prices, time, duration
- Setup type (detected from your pre-trade notes)
- HTF bias at time of entry
- Market cycle phase
- Confluence score
- PAC candle type at entry

**Weekly report auto-generated:**
```
Week of May 1–7, 2026
Trades: 12 | Wins: 8 | Losses: 4
Win Rate: 66.7% | Avg R:R: 1:2.8
Profit Factor: 2.1

MISTAKE PATTERN DETECTED:
3 losses occurred when Confluence Score < 7
ACTION: Skip sub-7 setups next week

SETUP PERFORMANCE:
OB + FVG + Liquidity: 4W/0L (100%)
OB only: 2W/3L (40%)
INSIGHT: Require FVG overlap for all OB trades
```

---

## TIER 4: EXECUTION AUTOMATION (Advanced)

### 13. Semi-Auto Execution Bot
**What it does:** You confirm the setup, the bot executes with Jayce precision.

**Workflow:**
1. You mark a zone on chart and click `PREPARE TRADE`
2. Bot calculates: entry (50% of zone), stop (beyond structure + buffer), targets (1:2 and 1:3)
3. You review and click `CONFIRM`
4. Bot places:
   - Limit entry at 50% of zone
   - Stop loss
   - Target 1 (limit sell 50% of position)
   - Target 2 (limit sell 50% of position)
   - Trailing stop activates after T1 hit

**Safety:** Bot never trades without your click. It enforces Jayce's rules but you remain the decision maker.

---

### 14. News Filter + Auto-Pause
**What it does:** Scrapes economic calendars (Forex Factory, CoinDesk for crypto) and auto-pauses your system.

**Rules:**
- FOMC, CPI, NFP within 1 hour → Block all new entries
- Major crypto news (ETF approval, exchange hack, regulation) → Block for 2 hours
- Display countdown: `"News in 23 minutes. No new trades."`

---

## RECOMMENDED BUILD ORDER

| Week | Build | Why First |
|------|-------|-----------|
| **1** | Confluence Scorer + PAC Classifier | Stops bad trades immediately |
| **2** | Zone Freshness Tracker + Liquidity Sweep Alert | Cleans your chart, reduces noise |
| **3** | Risk Calculator + PDCA Journal | Fixes money management |
| **4** | MTF Alignment Matrix + Cycle Detector | Adds strategic context |
| **5–8** | Hybrid AI Assistant + Semi-Auto Bot | Full hybrid workflow |

---

## TECH STACK SUGGESTIONS

Since you're already in GitHub/VS Code:

| Component | Recommended Stack |
|-----------|-------------------|
| **Chart data** | CCXT (Python) for exchange APIs, or TradingView webhook |
| **Backend logic** | Python (pandas, numpy, ta-lib) |
| **Frontend/Dashboard** | Streamlit (fastest) or React + lightweight-charts |
| **Alerts** | Telegram Bot API or local desktop notifications |
| **AI/Vision** | Ollama (local LLMs) + LLaVA for chart reading |
| **Database** | SQLite for trade logs, JSON for zone storage |
| **Broker integration** | CCXT unified API (works with Binance, Bybit, etc.) |

---

## THE ULTIMATE GOAL

Build a system where:
1. **The machine** does: detection, scoring, calculation, logging, alerting
2. **You do:** bias judgment, final confirmation, psychology management

This is true hybrid trading. The tool doesn't replace Jayce's SOP — it **enforces** it when your emotions want to skip steps.

Here is the complete, consolidated rulebook for Jayce Pham's Market Structure strategy — every rule from the candle-level microstructure up to the multi-timeframe macro view.
