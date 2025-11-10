"""
Quick test script to verify the strategy works
"""

import sys
import warnings
warnings.filterwarnings('ignore')

print("Testing Intraday Trading Strategy...")
print("="*60)

# Test 1: Import modules
print("\n[1/4] Testing imports...")
try:
    from technical_indicators import TechnicalIndicators
    from intraday_strategy import IntradayTradingStrategy
    from backtester import Backtester
    from data_fetcher import DataFetcher
    print("✓ All modules imported successfully")
except Exception as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

# Test 2: Fetch sample data
print("\n[2/4] Fetching sample data...")
try:
    data = DataFetcher.fetch_intraday_data('AAPL', period='5d', interval='15m')
    if data is not None and len(data) > 50:
        print(f"✓ Fetched {len(data)} data points")
    else:
        print("✗ Insufficient data")
        sys.exit(1)
except Exception as e:
    print(f"✗ Data fetch error: {e}")
    sys.exit(1)

# Test 3: Train strategy
print("\n[3/4] Training strategy...")
try:
    strategy = IntradayTradingStrategy()
    strategy.train_model(data, forward_periods=3, profit_threshold=0.3)
    print("✓ Strategy trained successfully")
except Exception as e:
    print(f"✗ Training error: {e}")
    sys.exit(1)

# Test 4: Generate signals
print("\n[4/4] Generating signals...")
try:
    df_with_signals = strategy.generate_final_signals(data, confidence_threshold=0.65)
    
    buy_signals = len(df_with_signals[df_with_signals['Final_Signal'] == 1])
    sell_signals = len(df_with_signals[df_with_signals['Final_Signal'] == -1])
    
    print(f"✓ Generated {buy_signals} BUY and {sell_signals} SELL signals")
    
    # Show latest signal
    latest = df_with_signals.iloc[-1]
    print(f"\nLatest Signal:")
    print(f"  Price: ${latest['Close']:.2f}")
    print(f"  RSI: {latest['RSI']:.2f}")
    print(f"  Signal: ", end="")
    
    if latest['Final_Signal'] == 1:
        print("BUY 🟢")
    elif latest['Final_Signal'] == -1:
        print("SELL 🔴")
    else:
        print("HOLD ⚪")
    
except Exception as e:
    print(f"✗ Signal generation error: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("✓ ALL TESTS PASSED!")
print("="*60)
print("\nStrategy is ready to use!")
print("Run 'python example_usage.py' for full examples.")
