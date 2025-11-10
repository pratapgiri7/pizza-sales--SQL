"""
Example Usage of Intraday Trading Strategy
Demonstrates how to use the strategy for backtesting and live trading
"""

from data_fetcher import DataFetcher
from intraday_strategy import IntradayTradingStrategy
from backtester import Backtester
import warnings
warnings.filterwarnings('ignore')


def example_backtest():
    """
    Example: Backtest the strategy on historical data
    """
    print("="*70)
    print("INTRADAY TRADING STRATEGY - BACKTEST EXAMPLE")
    print("="*70)
    
    # Step 1: Fetch data
    print("\n[1/5] Fetching historical data...")
    symbol = 'AAPL'  # Change to your preferred stock
    
    # For intraday: Use 5-minute data for last 60 days
    data = DataFetcher.fetch_intraday_data(
        symbol=symbol,
        period='60d',
        interval='5m'
    )
    
    if data is None or len(data) < 100:
        print("Insufficient data. Try a different symbol or period.")
        return
    
    # Step 2: Initialize strategy
    print("\n[2/5] Initializing strategy...")
    strategy = IntradayTradingStrategy()
    
    # Step 3: Train the ML model
    print("\n[3/5] Training machine learning model...")
    print("This may take a minute...")
    
    # Use first 70% of data for training
    train_size = int(len(data) * 0.7)
    train_data = data.iloc[:train_size]
    test_data = data.iloc[train_size:]
    
    strategy.train_model(train_data, forward_periods=5, profit_threshold=0.3)
    
    # Step 4: Generate signals on test data
    print("\n[4/5] Generating trading signals...")
    df_with_signals = strategy.generate_final_signals(test_data, confidence_threshold=0.65)
    
    # Count signals
    buy_signals = len(df_with_signals[df_with_signals['Final_Signal'] == 1])
    sell_signals = len(df_with_signals[df_with_signals['Final_Signal'] == -1])
    print(f"Generated {buy_signals} BUY signals and {sell_signals} SELL signals")
    
    # Step 5: Run backtest
    print("\n[5/5] Running backtest...")
    backtester = Backtester(
        initial_capital=100000,
        risk_per_trade=0.02,  # Risk 2% per trade
        commission=0.001  # 0.1% commission
    )
    
    trades_df = backtester.run_backtest(df_with_signals, strategy)
    
    # Calculate and print metrics
    metrics = backtester.calculate_metrics(trades_df)
    backtester.print_results(metrics)
    
    # Plot results
    print("\nGenerating performance charts...")
    backtester.plot_results(df_with_signals, trades_df, save_path='backtest_results.png')
    
    # Show sample trades
    if len(trades_df) > 0:
        print("\nSample Trades (First 5):")
        print(trades_df.head().to_string())
        
        print("\nTrade Statistics by Exit Reason:")
        print(trades_df.groupby('exit_reason')['pnl'].agg(['count', 'mean', 'sum']))
    
    return strategy, df_with_signals, trades_df, metrics


def example_live_signal():
    """
    Example: Generate live trading signal for current market
    """
    print("\n" + "="*70)
    print("LIVE TRADING SIGNAL GENERATION")
    print("="*70)
    
    # Fetch recent data
    print("\nFetching recent market data...")
    symbol = 'AAPL'
    data = DataFetcher.fetch_intraday_data(symbol, period='5d', interval='5m')
    
    if data is None:
        print("Could not fetch data.")
        return
    
    # Initialize and train strategy
    print("\nInitializing strategy...")
    strategy = IntradayTradingStrategy()
    
    print("Training model on recent data...")
    strategy.train_model(data, forward_periods=5, profit_threshold=0.3)
    
    # Generate signals
    print("\nGenerating current signals...")
    df_with_signals = strategy.generate_final_signals(data, confidence_threshold=0.65)
    
    # Get latest signal
    latest = df_with_signals.iloc[-1]
    
    print("\n" + "-"*70)
    print(f"CURRENT SIGNAL FOR {symbol}")
    print("-"*70)
    print(f"Current Price: ${latest['Close']:.2f}")
    print(f"Signal: ", end="")
    
    if latest['Final_Signal'] == 1:
        print("🟢 BUY")
        stop_loss, target = strategy.calculate_stop_loss_target(
            latest['Close'], 1, latest['ATR']
        )
        print(f"Entry Price: ${latest['Close']:.2f}")
        print(f"Stop Loss: ${stop_loss:.2f}")
        print(f"Target: ${target:.2f}")
        print(f"Risk/Reward: 1:2")
        print(f"ML Confidence: {latest['ML_Probability']:.1%}")
    elif latest['Final_Signal'] == -1:
        print("🔴 SELL / AVOID")
        print(f"ML Confidence: {(1 - latest['ML_Probability']):.1%}")
    else:
        print("⚪ HOLD / NO SIGNAL")
    
    print(f"\nKey Indicators:")
    print(f"  RSI: {latest['RSI']:.2f}")
    print(f"  MACD: {latest['MACD']:.4f}")
    print(f"  ADX (Trend Strength): {latest['ADX']:.2f}")
    print(f"  Volume Ratio: {latest['Volume_ratio']:.2f}x")
    print("-"*70)


def example_multiple_stocks():
    """
    Example: Scan multiple stocks for trading opportunities
    """
    print("\n" + "="*70)
    print("MULTI-STOCK SCANNER")
    print("="*70)
    
    # List of stocks to scan
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
    
    opportunities = []
    
    for symbol in symbols:
        print(f"\nScanning {symbol}...")
        
        try:
            # Fetch data
            data = DataFetcher.fetch_intraday_data(symbol, period='5d', interval='15m')
            
            if data is None or len(data) < 50:
                print(f"  Insufficient data for {symbol}")
                continue
            
            # Initialize strategy
            strategy = IntradayTradingStrategy()
            strategy.train_model(data, forward_periods=3, profit_threshold=0.3)
            
            # Generate signals
            df_with_signals = strategy.generate_final_signals(data, confidence_threshold=0.65)
            latest = df_with_signals.iloc[-1]
            
            # Check for buy signal
            if latest['Final_Signal'] == 1:
                stop_loss, target = strategy.calculate_stop_loss_target(
                    latest['Close'], 1, latest['ATR']
                )
                
                opportunities.append({
                    'Symbol': symbol,
                    'Price': latest['Close'],
                    'Signal': 'BUY',
                    'Stop Loss': stop_loss,
                    'Target': target,
                    'ML Confidence': latest['ML_Probability'],
                    'RSI': latest['RSI'],
                    'ADX': latest['ADX']
                })
                
                print(f"  ✓ BUY opportunity found!")
        
        except Exception as e:
            print(f"  Error processing {symbol}: {str(e)}")
            continue
    
    # Display opportunities
    if opportunities:
        print("\n" + "="*70)
        print("TRADING OPPORTUNITIES FOUND")
        print("="*70)
        
        import pandas as pd
        opp_df = pd.DataFrame(opportunities)
        print(opp_df.to_string(index=False))
    else:
        print("\nNo trading opportunities found at this time.")


def main():
    """
    Main function - Run examples
    """
    print("\n" + "="*70)
    print("INTRADAY TRADING STRATEGY SYSTEM")
    print("Target Accuracy: 80%+")
    print("="*70)
    
    print("\nSelect an option:")
    print("1. Run full backtest (recommended first)")
    print("2. Generate live trading signal")
    print("3. Scan multiple stocks")
    print("4. Run all examples")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == '1':
        example_backtest()
    elif choice == '2':
        example_live_signal()
    elif choice == '3':
        example_multiple_stocks()
    elif choice == '4':
        example_backtest()
        example_live_signal()
        example_multiple_stocks()
    else:
        print("Invalid choice. Running backtest by default...")
        example_backtest()
    
    print("\n" + "="*70)
    print("DONE!")
    print("="*70)


if __name__ == "__main__":
    main()
