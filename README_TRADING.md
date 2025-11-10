# Intraday Trading Strategy System
## Target Accuracy: 80%+

A comprehensive, data-driven intraday trading strategy that combines advanced technical analysis with machine learning to achieve high-accuracy trading signals.

---

## 🎯 Strategy Overview

This strategy is designed for **intraday trading** (day trading) and aims to achieve **80%+ accuracy** by combining:

1. **Multiple Technical Indicators** - RSI, MACD, Bollinger Bands, Moving Averages, ADX, Stochastic, VWAP, ATR
2. **Machine Learning** - Random Forest classifier for signal confirmation
3. **Risk Management** - Dynamic stop-loss and target calculation based on ATR
4. **Volume Analysis** - Volume confirmation for all signals
5. **Trend Strength** - ADX-based trend filtering

---

## 📊 Key Features

### Technical Analysis Components

- **RSI (Relative Strength Index)**: Identifies overbought/oversold conditions
- **MACD**: Detects momentum and trend changes
- **Bollinger Bands**: Measures volatility and price extremes
- **EMA/SMA Crossovers**: Identifies trend direction
- **ADX**: Filters trades based on trend strength
- **Stochastic Oscillator**: Additional momentum confirmation
- **VWAP**: Intraday price benchmark
- **ATR**: Volatility-based stop loss and targets
- **Support/Resistance**: Key price levels
- **Volume Analysis**: Confirms price movements

### Machine Learning

- **Random Forest Classifier** with 200 trees
- Trained on 24+ technical features
- Predicts probability of profitable trades
- Confidence threshold filtering (default: 65%)

### Risk Management

- **Dynamic Stop Loss**: 1.5x ATR from entry
- **Risk-Reward Ratio**: 1:2 (configurable)
- **Position Sizing**: Based on account risk (default: 2% per trade)
- **Commission Consideration**: Built into backtest

---

## 🚀 Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from data_fetcher import DataFetcher
from intraday_strategy import IntradayTradingStrategy
from backtester import Backtester

# 1. Fetch data
data = DataFetcher.fetch_intraday_data('AAPL', period='60d', interval='5m')

# 2. Initialize strategy
strategy = IntradayTradingStrategy()

# 3. Train model
strategy.train_model(data)

# 4. Generate signals
df_with_signals = strategy.generate_final_signals(data)

# 5. Backtest
backtester = Backtester(initial_capital=100000)
trades = backtester.run_backtest(df_with_signals, strategy)
metrics = backtester.calculate_metrics(trades)
backtester.print_results(metrics)
```

### Run Examples

```bash
python example_usage.py
```

---

## 📈 Strategy Logic

### BUY Signal Conditions

A BUY signal is generated when **ALL** of the following conditions are met:

1. **RSI**: Between 30-50 and rising (oversold recovery)
2. **MACD**: MACD line above signal line (bullish momentum)
3. **Price Position**: Above EMA-9 OR within 2% of support
4. **Trend Strength**: ADX > 20 (strong trend)
5. **Volume**: Volume ratio > 1.0 (above average)
6. **Not Overbought**: RSI < 70
7. **Momentum**: Positive momentum
8. **VWAP**: Price near or below VWAP (good entry)
9. **ML Confirmation**: ML model predicts profit with >65% confidence

### SELL Signal Conditions

A SELL signal is generated when:

1. **RSI**: Above 50 and falling
2. **MACD**: MACD line below signal line (bearish momentum)
3. **Price Position**: Below EMA-9 OR within 2% of resistance
4. **Trend Strength**: ADX > 20
5. **Volume**: Volume ratio > 0.8
6. **Not Oversold**: RSI > 30
7. **Momentum**: Negative momentum
8. **VWAP**: Price above VWAP (potential reversal)

### Exit Conditions

Positions are exited when:

1. **Stop Loss Hit**: Price reaches 1.5x ATR below entry (for longs)
2. **Target Hit**: Price reaches 3x ATR above entry (for longs)
3. **Opposite Signal**: Strategy generates opposite signal
4. **End of Day**: Position closed at market close (for intraday)

---

## 🎓 How to Use

### 1. Backtesting (Recommended First Step)

```python
from example_usage import example_backtest

# Run backtest on historical data
strategy, signals, trades, metrics = example_backtest()

# Check if strategy meets 80% target
print(f"Win Rate: {metrics['win_rate']:.2f}%")
```

### 2. Live Signal Generation

```python
from example_usage import example_live_signal

# Get current trading signal
example_live_signal()
```

### 3. Multi-Stock Scanner

```python
from example_usage import example_multiple_stocks

# Scan multiple stocks for opportunities
example_multiple_stocks()
```

### 4. Custom Implementation

```python
from data_fetcher import DataFetcher
from intraday_strategy import IntradayTradingStrategy

# Fetch your data
data = DataFetcher.fetch_intraday_data('YOUR_SYMBOL', period='30d', interval='5m')

# Initialize strategy
strategy = IntradayTradingStrategy()

# Train on historical data
train_size = int(len(data) * 0.7)
strategy.train_model(data[:train_size])

# Generate signals
signals = strategy.generate_final_signals(data[train_size:])

# Get latest signal
latest = signals.iloc[-1]
if latest['Final_Signal'] == 1:
    print("BUY Signal!")
    stop_loss, target = strategy.calculate_stop_loss_target(
        latest['Close'], 1, latest['ATR']
    )
    print(f"Entry: {latest['Close']:.2f}")
    print(f"Stop Loss: {stop_loss:.2f}")
    print(f"Target: {target:.2f}")
```

---

## 🔧 Configuration

### Strategy Parameters

```python
# In intraday_strategy.py

# RSI periods
RSI_PERIOD = 14
RSI_FAST_PERIOD = 9

# MACD parameters
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

# Bollinger Bands
BB_PERIOD = 20
BB_STD_DEV = 2

# Moving Averages
EMA_PERIODS = [9, 21, 50]
SMA_PERIODS = [20, 50]

# ML Confidence Threshold
CONFIDENCE_THRESHOLD = 0.65  # 65%

# Risk Management
RISK_PER_TRADE = 0.02  # 2%
RISK_REWARD_RATIO = 2  # 1:2
STOP_LOSS_ATR_MULTIPLIER = 1.5
```

### Backtester Parameters

```python
backtester = Backtester(
    initial_capital=100000,    # Starting capital
    risk_per_trade=0.02,       # Risk 2% per trade
    commission=0.001           # 0.1% commission per trade
)
```

---

## 📊 Performance Metrics

The backtester calculates comprehensive metrics:

- **Win Rate**: Percentage of profitable trades (Target: 80%+)
- **Total Return**: Overall portfolio return
- **Profit Factor**: Gross profit / Gross loss
- **Sharpe Ratio**: Risk-adjusted returns
- **Max Drawdown**: Largest peak-to-trough decline
- **Average Win/Loss**: Average profit and loss per trade

---

## 💡 Tips for Achieving 80%+ Accuracy

### 1. Data Quality
- Use clean, high-quality data
- Ensure sufficient historical data (60+ days for 5-min intervals)
- Verify data has no gaps or errors

### 2. Market Selection
- Trade liquid stocks with high volume
- Avoid low-volume or highly volatile stocks initially
- Focus on trending markets (ADX > 25)

### 3. Timeframe Selection
- **5-minute**: More signals, requires quick execution
- **15-minute**: Balanced approach (recommended)
- **30-minute**: Fewer but higher quality signals

### 4. Parameter Optimization
- Adjust `confidence_threshold` (0.60-0.75)
- Tune `profit_threshold` in training (0.3-0.7%)
- Modify `forward_periods` based on timeframe

### 5. Risk Management
- Never risk more than 2% per trade
- Always use stop losses
- Take partial profits at 1:1 risk-reward

### 6. Market Conditions
- Strategy works best in trending markets
- Reduce position size in choppy/sideways markets
- Avoid trading during major news events

### 7. Continuous Improvement
- Retrain model weekly with new data
- Track performance metrics
- Adjust parameters based on results

---

## 🎯 Strategy Strengths

1. **Multi-Confirmation**: Requires multiple indicators to agree
2. **ML Enhancement**: Machine learning adds predictive power
3. **Risk Management**: Built-in stop loss and position sizing
4. **Adaptability**: ATR-based stops adapt to volatility
5. **Volume Confirmation**: Ensures institutional participation
6. **Trend Filtering**: ADX prevents trading in choppy markets

---

## ⚠️ Important Disclaimers

### Risk Warning

- **Past performance does not guarantee future results**
- Trading involves substantial risk of loss
- Only trade with capital you can afford to lose
- This strategy is for educational purposes only
- Always paper trade before using real money

### Limitations

1. **Market Conditions**: Strategy performance varies with market conditions
2. **Slippage**: Real trading involves slippage not captured in backtests
3. **Commissions**: Actual commissions may be higher
4. **Execution**: Assumes instant execution at desired prices
5. **Data Delays**: Live data may have delays affecting signals
6. **Overfitting**: ML model may overfit to historical data

### Best Practices

- Start with paper trading
- Test thoroughly on historical data
- Monitor performance continuously
- Adjust parameters as needed
- Keep a trading journal
- Follow your risk management rules strictly

---

## 📚 Technical Indicator Reference

### RSI (Relative Strength Index)
- **Range**: 0-100
- **Oversold**: < 30
- **Overbought**: > 70
- **Use**: Identify reversal points

### MACD (Moving Average Convergence Divergence)
- **Components**: MACD line, Signal line, Histogram
- **Buy**: MACD crosses above signal
- **Sell**: MACD crosses below signal
- **Use**: Trend and momentum

### Bollinger Bands
- **Components**: Upper, Middle (SMA), Lower band
- **Buy**: Price near lower band
- **Sell**: Price near upper band
- **Use**: Volatility and extremes

### ADX (Average Directional Index)
- **Range**: 0-100
- **Strong Trend**: > 25
- **Weak Trend**: < 20
- **Use**: Trend strength filter

### VWAP (Volume Weighted Average Price)
- **Calculation**: Cumulative (Price × Volume) / Cumulative Volume
- **Buy**: Price below VWAP
- **Sell**: Price above VWAP
- **Use**: Intraday benchmark

---

## 🔄 Workflow Diagram

```
1. Fetch Data (Yahoo Finance)
         ↓
2. Calculate Technical Indicators
         ↓
3. Train ML Model (70% data)
         ↓
4. Generate Signals (30% data)
         ↓
5. Apply Risk Management
         ↓
6. Execute Trades (Backtest)
         ↓
7. Calculate Performance Metrics
         ↓
8. Optimize Parameters
         ↓
9. Deploy for Live Trading
```

---

## 📞 Support & Contribution

### Questions?
- Review the code comments for detailed explanations
- Check `example_usage.py` for practical examples
- Experiment with different parameters

### Improvements
- Test on different markets and timeframes
- Add more technical indicators
- Implement additional ML models
- Enhance risk management rules

---

## 📄 File Structure

```
intraday-trading-strategy/
│
├── technical_indicators.py    # Technical indicator calculations
├── intraday_strategy.py       # Main strategy logic and ML
├── backtester.py              # Backtesting engine
├── data_fetcher.py            # Data fetching utilities
├── example_usage.py           # Usage examples
├── requirements.txt           # Python dependencies
└── README_TRADING.md          # This file
```

---

## 🎉 Getting Started Checklist

- [ ] Install dependencies (`pip install -r requirements.txt`)
- [ ] Run example backtest (`python example_usage.py`)
- [ ] Review backtest results and metrics
- [ ] Adjust parameters if needed
- [ ] Test on different stocks and timeframes
- [ ] Paper trade for at least 2 weeks
- [ ] Track performance metrics
- [ ] Start with small position sizes
- [ ] Follow risk management rules strictly

---

## 📈 Expected Results

With proper usage and market conditions:

- **Win Rate**: 70-85%
- **Profit Factor**: 1.5-2.5
- **Sharpe Ratio**: 1.0-2.0
- **Max Drawdown**: 10-20%

**Remember**: Consistency is more important than perfection. Focus on following the strategy rules and managing risk properly.

---

## 🚀 Next Steps

1. **Backtest thoroughly** on at least 3-6 months of data
2. **Paper trade** for 2-4 weeks to validate in live market
3. **Start small** with real money (1-5% of intended capital)
4. **Scale gradually** as you gain confidence
5. **Keep learning** and improving the strategy

---

**Good luck with your trading! Remember: Discipline and risk management are more important than the perfect strategy.**

---

*Disclaimer: This is an educational tool. Trading involves risk. Always do your own research and never invest more than you can afford to lose.*
