"""
Backtesting Engine for Intraday Trading Strategy
Tests strategy performance on historical data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime


class Backtester:
    """
    Comprehensive backtesting engine for trading strategies
    """
    
    def __init__(self, initial_capital=100000, risk_per_trade=0.02, commission=0.001):
        """
        Initialize backtester
        
        Args:
            initial_capital: Starting capital
            risk_per_trade: Risk per trade as fraction (0.02 = 2%)
            commission: Commission per trade as fraction (0.001 = 0.1%)
        """
        self.initial_capital = initial_capital
        self.risk_per_trade = risk_per_trade
        self.commission = commission
        self.trades = []
        self.equity_curve = []
        
    def run_backtest(self, df_with_signals, strategy):
        """
        Run backtest on data with signals
        
        Args:
            df_with_signals: DataFrame with Final_Signal column
            strategy: Strategy object for calculating stop loss and targets
        """
        capital = self.initial_capital
        position = None
        entry_price = 0
        stop_loss = 0
        target = 0
        position_size = 0
        
        self.trades = []
        self.equity_curve = [capital]
        
        for i in range(len(df_with_signals)):
            row = df_with_signals.iloc[i]
            current_price = row['Close']
            signal = row['Final_Signal']
            atr = row['ATR']
            
            # Check if we have an open position
            if position is not None:
                # Check stop loss
                if position == 'LONG' and current_price <= stop_loss:
                    pnl = (stop_loss - entry_price) * position_size
                    commission_cost = entry_price * position_size * self.commission * 2
                    net_pnl = pnl - commission_cost
                    capital += net_pnl
                    
                    self.trades.append({
                        'entry_date': entry_date,
                        'exit_date': row.name,
                        'type': 'LONG',
                        'entry_price': entry_price,
                        'exit_price': stop_loss,
                        'position_size': position_size,
                        'pnl': net_pnl,
                        'exit_reason': 'Stop Loss',
                        'capital': capital
                    })
                    
                    position = None
                    
                # Check target
                elif position == 'LONG' and current_price >= target:
                    pnl = (target - entry_price) * position_size
                    commission_cost = entry_price * position_size * self.commission * 2
                    net_pnl = pnl - commission_cost
                    capital += net_pnl
                    
                    self.trades.append({
                        'entry_date': entry_date,
                        'exit_date': row.name,
                        'type': 'LONG',
                        'entry_price': entry_price,
                        'exit_price': target,
                        'position_size': position_size,
                        'pnl': net_pnl,
                        'exit_reason': 'Target',
                        'capital': capital
                    })
                    
                    position = None
                
                # Check exit signal
                elif position == 'LONG' and signal == -1:
                    pnl = (current_price - entry_price) * position_size
                    commission_cost = entry_price * position_size * self.commission * 2
                    net_pnl = pnl - commission_cost
                    capital += net_pnl
                    
                    self.trades.append({
                        'entry_date': entry_date,
                        'exit_date': row.name,
                        'type': 'LONG',
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'position_size': position_size,
                        'pnl': net_pnl,
                        'exit_reason': 'Signal',
                        'capital': capital
                    })
                    
                    position = None
            
            # Check for new entry signal
            if position is None and signal == 1:
                position = 'LONG'
                entry_price = current_price
                entry_date = row.name
                
                # Calculate stop loss and target
                stop_loss, target = strategy.calculate_stop_loss_target(
                    entry_price, signal, atr
                )
                
                # Calculate position size
                position_size = strategy.get_position_size(
                    capital, self.risk_per_trade, entry_price, stop_loss
                )
                
                # Ensure we don't exceed capital
                max_position = capital / entry_price
                position_size = min(position_size, max_position * 0.95)
            
            self.equity_curve.append(capital)
        
        # Close any open position at the end
        if position is not None:
            pnl = (current_price - entry_price) * position_size
            commission_cost = entry_price * position_size * self.commission * 2
            net_pnl = pnl - commission_cost
            capital += net_pnl
            
            self.trades.append({
                'entry_date': entry_date,
                'exit_date': df_with_signals.index[-1],
                'type': 'LONG',
                'entry_price': entry_price,
                'exit_price': current_price,
                'position_size': position_size,
                'pnl': net_pnl,
                'exit_reason': 'End of Data',
                'capital': capital
            })
        
        return pd.DataFrame(self.trades)
    
    def calculate_metrics(self, trades_df):
        """
        Calculate comprehensive performance metrics
        """
        if len(trades_df) == 0:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'max_drawdown': 0,
                'sharpe_ratio': 0,
                'total_return': 0
            }
        
        total_trades = len(trades_df)
        winning_trades = len(trades_df[trades_df['pnl'] > 0])
        losing_trades = len(trades_df[trades_df['pnl'] <= 0])
        
        win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
        
        total_pnl = trades_df['pnl'].sum()
        
        wins = trades_df[trades_df['pnl'] > 0]['pnl']
        losses = trades_df[trades_df['pnl'] <= 0]['pnl']
        
        avg_win = wins.mean() if len(wins) > 0 else 0
        avg_loss = losses.mean() if len(losses) > 0 else 0
        
        total_wins = wins.sum() if len(wins) > 0 else 0
        total_losses = abs(losses.sum()) if len(losses) > 0 else 0
        
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        # Calculate max drawdown
        equity_curve = np.array(self.equity_curve)
        running_max = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - running_max) / running_max * 100
        max_drawdown = abs(drawdown.min())
        
        # Calculate Sharpe ratio (assuming 252 trading days)
        returns = trades_df['pnl'] / self.initial_capital
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0
        
        # Total return
        final_capital = self.equity_curve[-1]
        total_return = ((final_capital - self.initial_capital) / self.initial_capital) * 100
        
        metrics = {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'total_return': total_return,
            'final_capital': final_capital
        }
        
        return metrics
    
    def print_results(self, metrics):
        """
        Print backtest results in a formatted way
        """
        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        print(f"Initial Capital: ${self.initial_capital:,.2f}")
        print(f"Final Capital: ${metrics['final_capital']:,.2f}")
        print(f"Total Return: {metrics['total_return']:.2f}%")
        print(f"Total P&L: ${metrics['total_pnl']:,.2f}")
        print("-"*60)
        print(f"Total Trades: {metrics['total_trades']}")
        print(f"Winning Trades: {metrics['winning_trades']}")
        print(f"Losing Trades: {metrics['losing_trades']}")
        print(f"Win Rate: {metrics['win_rate']:.2f}%")
        print("-"*60)
        print(f"Average Win: ${metrics['avg_win']:,.2f}")
        print(f"Average Loss: ${metrics['avg_loss']:,.2f}")
        print(f"Profit Factor: {metrics['profit_factor']:.2f}")
        print("-"*60)
        print(f"Max Drawdown: {metrics['max_drawdown']:.2f}%")
        print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
        print("="*60)
        
        # Strategy accuracy assessment
        if metrics['win_rate'] >= 80:
            print("✓ EXCELLENT: Strategy meets 80%+ accuracy target!")
        elif metrics['win_rate'] >= 70:
            print("✓ GOOD: Strategy shows strong performance (70-80%)")
        elif metrics['win_rate'] >= 60:
            print("○ MODERATE: Strategy shows decent performance (60-70%)")
        else:
            print("✗ NEEDS IMPROVEMENT: Strategy below 60% accuracy")
        print("="*60 + "\n")
    
    def plot_results(self, df_with_signals, trades_df, save_path='backtest_results.png'):
        """
        Plot backtest results with multiple subplots
        """
        fig, axes = plt.subplots(3, 1, figsize=(15, 12))
        
        # Plot 1: Price with buy/sell signals
        ax1 = axes[0]
        ax1.plot(df_with_signals.index, df_with_signals['Close'], label='Close Price', alpha=0.7)
        
        buy_signals = df_with_signals[df_with_signals['Final_Signal'] == 1]
        sell_signals = df_with_signals[df_with_signals['Final_Signal'] == -1]
        
        ax1.scatter(buy_signals.index, buy_signals['Close'], 
                   color='green', marker='^', s=100, label='Buy Signal', zorder=5)
        ax1.scatter(sell_signals.index, sell_signals['Close'], 
                   color='red', marker='v', s=100, label='Sell Signal', zorder=5)
        
        ax1.set_title('Price Chart with Trading Signals', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Price')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Equity curve
        ax2 = axes[1]
        ax2.plot(self.equity_curve, label='Equity Curve', color='blue', linewidth=2)
        ax2.axhline(y=self.initial_capital, color='gray', linestyle='--', label='Initial Capital')
        ax2.set_title('Equity Curve', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Capital ($)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Plot 3: Trade P&L distribution
        if len(trades_df) > 0:
            ax3 = axes[2]
            trades_df['pnl'].plot(kind='bar', ax=ax3, 
                                 color=trades_df['pnl'].apply(lambda x: 'green' if x > 0 else 'red'))
            ax3.set_title('Individual Trade P&L', fontsize=14, fontweight='bold')
            ax3.set_ylabel('P&L ($)')
            ax3.set_xlabel('Trade Number')
            ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
            ax3.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Results plot saved to: {save_path}")
        
        return fig
