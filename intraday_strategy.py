"""
Advanced Intraday Trading Strategy
Target Accuracy: 80%+

This strategy combines multiple technical indicators with machine learning
to generate high-probability trading signals for intraday trading.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from technical_indicators import TechnicalIndicators
import warnings
warnings.filterwarnings('ignore')


class IntradayTradingStrategy:
    """
    Advanced Intraday Trading Strategy combining technical analysis and ML
    """
    
    def __init__(self):
        self.ti = TechnicalIndicators()
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = []
        
    def prepare_data(self, data):
        """
        Prepare data with all technical indicators
        """
        df = data.copy()
        
        # Calculate all technical indicators
        df['RSI'] = self.ti.calculate_rsi(df, period=14)
        df['RSI_fast'] = self.ti.calculate_rsi(df, period=9)
        
        # MACD
        df['MACD'], df['MACD_signal'], df['MACD_hist'] = self.ti.calculate_macd(df)
        
        # Bollinger Bands
        df['BB_upper'], df['BB_middle'], df['BB_lower'] = self.ti.calculate_bollinger_bands(df)
        df['BB_width'] = (df['BB_upper'] - df['BB_lower']) / df['BB_middle']
        df['BB_position'] = (df['Close'] - df['BB_lower']) / (df['BB_upper'] - df['BB_lower'])
        
        # Moving Averages
        df['EMA_9'] = self.ti.calculate_ema(df, 9)
        df['EMA_21'] = self.ti.calculate_ema(df, 21)
        df['EMA_50'] = self.ti.calculate_ema(df, 50)
        df['SMA_20'] = self.ti.calculate_sma(df, 20)
        df['SMA_50'] = self.ti.calculate_sma(df, 50)
        
        # EMA Crossovers
        df['EMA_cross_9_21'] = np.where(df['EMA_9'] > df['EMA_21'], 1, -1)
        df['EMA_cross_21_50'] = np.where(df['EMA_21'] > df['EMA_50'], 1, -1)
        
        # ATR for volatility
        df['ATR'] = self.ti.calculate_atr(df, period=14)
        df['ATR_percent'] = (df['ATR'] / df['Close']) * 100
        
        # Volume indicators
        df['Volume_SMA'] = self.ti.calculate_volume_sma(df, period=20)
        df['Volume_ratio'] = df['Volume'] / df['Volume_SMA']
        
        # Stochastic
        df['Stoch_K'], df['Stoch_D'] = self.ti.calculate_stochastic(df)
        
        # ADX for trend strength
        df['ADX'], df['DI_plus'], df['DI_minus'] = self.ti.calculate_adx(df)
        
        # VWAP
        df['VWAP'] = self.ti.calculate_vwap(df)
        df['Price_to_VWAP'] = (df['Close'] - df['VWAP']) / df['VWAP'] * 100
        
        # Support and Resistance
        df['Support'], df['Resistance'] = self.ti.identify_support_resistance(df)
        df['Distance_to_support'] = (df['Close'] - df['Support']) / df['Close'] * 100
        df['Distance_to_resistance'] = (df['Resistance'] - df['Close']) / df['Close'] * 100
        
        # Momentum
        df['Momentum'] = self.ti.calculate_momentum(df, period=10)
        df['ROC'] = self.ti.calculate_rate_of_change(df, period=10)
        
        # Price action features
        df['Price_change'] = df['Close'].pct_change() * 100
        df['High_Low_range'] = (df['High'] - df['Low']) / df['Close'] * 100
        df['Close_position'] = (df['Close'] - df['Low']) / (df['High'] - df['Low'])
        
        # Candle patterns
        df['Body_size'] = abs(df['Close'] - df['Open']) / df['Open'] * 100
        df['Upper_shadow'] = (df['High'] - df[['Open', 'Close']].max(axis=1)) / df['Open'] * 100
        df['Lower_shadow'] = (df[['Open', 'Close']].min(axis=1) - df['Low']) / df['Open'] * 100
        
        return df
    
    def generate_signals(self, df):
        """
        Generate trading signals based on multiple conditions
        Signal: 1 (Buy), -1 (Sell), 0 (Hold)
        """
        signals = pd.Series(0, index=df.index)
        
        # BUY CONDITIONS (Multiple confirmations required)
        buy_condition = (
            # RSI oversold but recovering
            (df['RSI'] > 30) & (df['RSI'] < 50) & (df['RSI'] > df['RSI'].shift(1)) &
            
            # MACD bullish
            (df['MACD'] > df['MACD_signal']) &
            
            # Price above key EMAs or bouncing from support
            ((df['Close'] > df['EMA_9']) | (df['Distance_to_support'] < 2)) &
            
            # Trend strength
            (df['ADX'] > 20) &
            
            # Volume confirmation
            (df['Volume_ratio'] > 1.0) &
            
            # Not overbought
            (df['RSI'] < 70) &
            
            # Bullish momentum
            (df['Momentum'] > 0) &
            
            # Price near or below VWAP (good entry)
            (df['Price_to_VWAP'] < 1)
        )
        
        # SELL CONDITIONS (Multiple confirmations required)
        sell_condition = (
            # RSI overbought or weakening
            (df['RSI'] > 50) & (df['RSI'] < df['RSI'].shift(1)) &
            
            # MACD bearish
            (df['MACD'] < df['MACD_signal']) &
            
            # Price below key EMAs or near resistance
            ((df['Close'] < df['EMA_9']) | (df['Distance_to_resistance'] < 2)) &
            
            # Trend strength
            (df['ADX'] > 20) &
            
            # Volume confirmation
            (df['Volume_ratio'] > 0.8) &
            
            # Not oversold
            (df['RSI'] > 30) &
            
            # Bearish momentum
            (df['Momentum'] < 0) &
            
            # Price above VWAP (potential reversal)
            (df['Price_to_VWAP'] > 1)
        )
        
        # STRONG BUY (Higher conviction)
        strong_buy = (
            buy_condition &
            (df['RSI_fast'] > df['RSI_fast'].shift(1)) &
            (df['EMA_cross_9_21'] == 1) &
            (df['Stoch_K'] < 30) &
            (df['Volume_ratio'] > 1.5)
        )
        
        # STRONG SELL (Higher conviction)
        strong_sell = (
            sell_condition &
            (df['RSI_fast'] < df['RSI_fast'].shift(1)) &
            (df['EMA_cross_9_21'] == -1) &
            (df['Stoch_K'] > 70) &
            (df['Volume_ratio'] > 1.5)
        )
        
        signals[strong_buy] = 2  # Strong buy
        signals[buy_condition & ~strong_buy] = 1  # Regular buy
        signals[strong_sell] = -2  # Strong sell
        signals[sell_condition & ~strong_sell] = -1  # Regular sell
        
        return signals
    
    def create_features_for_ml(self, df):
        """
        Create feature set for machine learning model
        """
        feature_cols = [
            'RSI', 'RSI_fast', 'MACD', 'MACD_hist', 'BB_width', 'BB_position',
            'EMA_cross_9_21', 'EMA_cross_21_50', 'ATR_percent', 'Volume_ratio',
            'Stoch_K', 'Stoch_D', 'ADX', 'DI_plus', 'DI_minus', 'Price_to_VWAP',
            'Distance_to_support', 'Distance_to_resistance', 'Momentum', 'ROC',
            'Price_change', 'High_Low_range', 'Close_position', 'Body_size'
        ]
        
        self.feature_columns = feature_cols
        return df[feature_cols]
    
    def create_target(self, df, forward_periods=5, profit_threshold=0.5):
        """
        Create target variable for ML training
        1: Profitable trade (price increases by threshold)
        0: Unprofitable trade
        """
        future_return = (df['Close'].shift(-forward_periods) - df['Close']) / df['Close'] * 100
        target = (future_return > profit_threshold).astype(int)
        return target
    
    def train_model(self, df, forward_periods=5, profit_threshold=0.5):
        """
        Train Random Forest model on historical data
        """
        # Prepare data
        df_prepared = self.prepare_data(df)
        
        # Create features and target
        X = self.create_features_for_ml(df_prepared)
        y = self.create_target(df_prepared, forward_periods, profit_threshold)
        
        # Remove NaN values
        valid_idx = ~(X.isna().any(axis=1) | y.isna())
        X = X[valid_idx]
        y = y[valid_idx]
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Random Forest with optimized parameters
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=10,
            min_samples_leaf=5,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_scaled, y)
        
        # Calculate training accuracy
        train_accuracy = self.model.score(X_scaled, y)
        print(f"Model Training Accuracy: {train_accuracy * 100:.2f}%")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 10 Most Important Features:")
        print(feature_importance.head(10))
        
        return self.model
    
    def predict_signals(self, df):
        """
        Predict trading signals using trained ML model
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Prepare data
        df_prepared = self.prepare_data(df)
        
        # Create features
        X = self.create_features_for_ml(df_prepared)
        
        # Handle NaN values
        X_filled = X.fillna(method='ffill').fillna(method='bfill')
        
        # Scale features
        X_scaled = self.scaler.transform(X_filled)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        return predictions, probabilities
    
    def generate_final_signals(self, df, confidence_threshold=0.65):
        """
        Generate final trading signals combining technical analysis and ML
        """
        # Prepare data
        df_prepared = self.prepare_data(df)
        
        # Get technical signals
        technical_signals = self.generate_signals(df_prepared)
        
        # Get ML predictions
        ml_predictions, ml_probabilities = self.predict_signals(df)
        
        # Combine signals
        final_signals = pd.Series(0, index=df_prepared.index)
        
        # BUY: Both technical and ML agree, with high ML confidence
        buy_mask = (
            (technical_signals > 0) & 
            (ml_predictions == 1) & 
            (ml_probabilities > confidence_threshold)
        )
        
        # SELL: Technical sell signal OR ML predicts loss with high confidence
        sell_mask = (
            (technical_signals < 0) | 
            ((ml_predictions == 0) & (ml_probabilities < (1 - confidence_threshold)))
        )
        
        final_signals[buy_mask] = 1
        final_signals[sell_mask] = -1
        
        # Add to dataframe
        df_prepared['Technical_Signal'] = technical_signals
        df_prepared['ML_Prediction'] = ml_predictions
        df_prepared['ML_Probability'] = ml_probabilities
        df_prepared['Final_Signal'] = final_signals
        
        return df_prepared
    
    def calculate_stop_loss_target(self, entry_price, signal, atr, risk_reward_ratio=2):
        """
        Calculate stop loss and target price based on ATR
        """
        if signal == 1:  # Buy
            stop_loss = entry_price - (1.5 * atr)
            target = entry_price + (risk_reward_ratio * 1.5 * atr)
        elif signal == -1:  # Sell
            stop_loss = entry_price + (1.5 * atr)
            target = entry_price - (risk_reward_ratio * 1.5 * atr)
        else:
            stop_loss = None
            target = None
        
        return stop_loss, target
    
    def get_position_size(self, capital, risk_per_trade, entry_price, stop_loss):
        """
        Calculate position size based on risk management
        Risk per trade: typically 1-2% of capital
        """
        risk_amount = capital * risk_per_trade
        price_risk = abs(entry_price - stop_loss)
        
        if price_risk == 0:
            return 0
        
        position_size = risk_amount / price_risk
        return int(position_size)
