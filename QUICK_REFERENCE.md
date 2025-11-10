# 📋 Quick Reference Card - Intraday Trading Strategy

## 🚀 Quick Start Commands

```bash
# Test the strategy
python3 test_strategy.py

# Run full backtest
python3 example_usage.py  # Select option 1

# Get live signal
python3 example_usage.py  # Select option 2

# Scan multiple stocks
python3 example_usage.py  # Select option 3
```

---

## 📊 BUY Signal Checklist

- [ ] RSI: 30-50 and rising
- [ ] MACD: Above signal line
- [ ] Price: Above EMA-9 or near support
- [ ] ADX: > 20 (strong trend)
- [ ] Volume: Above average (ratio > 1.0)
- [ ] Momentum: Positive
- [ ] VWAP: Price near or below
- [ ] ML Confidence: > 65%

**All must be TRUE for BUY signal**

---

## 🎯 Trade Execution

### Entry
- Enter at current market price when signal appears
- Calculate position size: Risk 2% of capital

### Stop Loss
- Set at: Entry Price - (1.5 × ATR)
- Never move stop loss down

### Target
- Set at: Entry Price + (3 × ATR)
- Risk-Reward: 1:2

### Exit
- Stop loss hit ❌
- Target hit ✅
- Opposite signal ❌
- End of day (for intraday) ⏰

---

## 🔧 Key Parameters

| Parameter | Default | Conservative | Aggressive |
|-----------|---------|--------------|------------|
| ML Confidence | 0.65 | 0.75 | 0.60 |
| Profit Threshold | 0.3% | 0.5% | 0.2% |
| Risk per Trade | 2% | 1% | 3% |
| Timeframe | 15m | 30m | 5m |

---

## 📈 Indicator Thresholds

| Indicator | Oversold | Neutral | Overbought |
|-----------|----------|---------|------------|
| RSI | < 30 | 30-70 | > 70 |
| Stochastic | < 20 | 20-80 | > 80 |
| ADX | < 20 (weak) | 20-25 | > 25 (strong) |

---

## 💰 Position Sizing Formula

```
Risk Amount = Account Size × Risk % (0.02)
Price Risk = Entry Price - Stop Loss
Position Size = Risk Amount / Price Risk
```

**Example:**
- Account: $100,000
- Risk: 2% = $2,000
- Entry: $100
- Stop Loss: $98
- Price Risk: $2
- Position Size: $2,000 / $2 = 1,000 shares

---

## 🎯 Performance Targets

| Metric | Target |
|--------|--------|
| Win Rate | 70-85% |
| Profit Factor | > 1.5 |
| Sharpe Ratio | > 1.0 |
| Max Drawdown | < 20% |

---

## ⚠️ When NOT to Trade

- ❌ First 15 minutes after market open
- ❌ Last 15 minutes before market close
- ❌ During major news events
- ❌ Low volume periods
- ❌ ADX < 20 (weak trend)
- ❌ Choppy/sideways market
- ❌ When tired or emotional

---

## 🔍 Pre-Trade Checklist

- [ ] Market is open
- [ ] Stock has sufficient volume
- [ ] Clear trend present (ADX > 20)
- [ ] All indicators aligned
- [ ] ML confidence > 65%
- [ ] Stop loss calculated
- [ ] Target calculated
- [ ] Position size calculated
- [ ] Risk < 2% of account
- [ ] No major news pending

---

## 📱 Daily Routine

### Morning (Before Market Open)
1. Review overnight news
2. Check market sentiment
3. Identify stocks to watch
4. Set up charts and indicators

### During Market Hours
1. Wait for signals (don't force trades)
2. Execute trades per strategy rules
3. Monitor open positions
4. Adjust stops to breakeven when profitable

### Evening (After Market Close)
1. Review all trades
2. Update trading journal
3. Calculate daily P&L
4. Identify lessons learned
5. Plan for next day

---

## 🎓 Common Mistakes to Avoid

1. ❌ Trading without all confirmations
2. ❌ Moving stop loss to avoid loss
3. ❌ Taking profits too early
4. ❌ Revenge trading after loss
5. ❌ Risking more than 2% per trade
6. ❌ Trading during news events
7. ❌ Ignoring the ML confidence score
8. ❌ Overtrading (too many positions)

---

## 📊 Code Snippets

### Fetch Data
```python
from data_fetcher import DataFetcher
data = DataFetcher.fetch_intraday_data('AAPL', period='60d', interval='15m')
```

### Train Strategy
```python
from intraday_strategy import IntradayTradingStrategy
strategy = IntradayTradingStrategy()
strategy.train_model(data)
```

### Get Signal
```python
df = strategy.generate_final_signals(data)
latest = df.iloc[-1]
signal = latest['Final_Signal']  # 1=BUY, -1=SELL, 0=HOLD
```

### Calculate Stops
```python
stop_loss, target = strategy.calculate_stop_loss_target(
    entry_price=100, 
    signal=1, 
    atr=2.5
)
```

### Position Size
```python
position_size = strategy.get_position_size(
    capital=100000,
    risk_per_trade=0.02,
    entry_price=100,
    stop_loss=98
)
```

---

## 🔄 Optimization Workflow

1. **Backtest** → Check win rate
2. **If < 80%** → Adjust parameters
3. **Retest** → Verify improvement
4. **Paper Trade** → Validate live
5. **Review** → Analyze results
6. **Optimize** → Fine-tune
7. **Repeat** → Until satisfied

---

## 📞 Emergency Procedures

### If Trade Goes Wrong
1. Don't panic
2. Check stop loss is in place
3. Let stop loss work
4. Don't add to losing position
5. Review what went wrong
6. Learn and move on

### If System Fails
1. Close all positions manually
2. Use market orders if needed
3. Document the issue
4. Fix before next trade

---

## 🏆 Success Metrics

Track these weekly:
- Total trades
- Win rate %
- Average win $
- Average loss $
- Profit factor
- Largest win
- Largest loss
- Max drawdown
- Sharpe ratio

---

## 📚 Files Reference

| File | Use When |
|------|----------|
| `test_strategy.py` | Quick verification |
| `example_usage.py` | Full examples |
| `README_TRADING.md` | Detailed docs |
| `STRATEGY_SUMMARY.md` | Overview |
| `QUICK_REFERENCE.md` | This file |

---

## 🎯 Remember

**The 3 Pillars of Success:**
1. **Strategy** - Follow the rules
2. **Risk Management** - Protect capital
3. **Discipline** - Control emotions

**"Plan your trade, trade your plan"**

---

*Keep this card handy while trading!*
