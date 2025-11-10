"""
Technical Indicators Module for Intraday Trading Strategy
Implements various technical indicators used in the trading strategy
"""

import pandas as pd
import numpy as np


class TechnicalIndicators:
    """Calculate various technical indicators for trading strategy"""
    
    @staticmethod
    def calculate_rsi(data, period=14):
        """
        Calculate Relative Strength Index (RSI)
        RSI < 30: Oversold (potential buy)
        RSI > 70: Overbought (potential sell)
        """
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_macd(data, fast=12, slow=26, signal=9):
        """
        Calculate MACD (Moving Average Convergence Divergence)
        Returns MACD line, Signal line, and Histogram
        """
        exp1 = data['Close'].ewm(span=fast, adjust=False).mean()
        exp2 = data['Close'].ewm(span=slow, adjust=False).mean()
        
        macd = exp1 - exp2
        signal_line = macd.ewm(span=signal, adjust=False).mean()
        histogram = macd - signal_line
        
        return macd, signal_line, histogram
    
    @staticmethod
    def calculate_bollinger_bands(data, period=20, std_dev=2):
        """
        Calculate Bollinger Bands
        Returns upper band, middle band (SMA), and lower band
        """
        sma = data['Close'].rolling(window=period).mean()
        std = data['Close'].rolling(window=period).std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return upper_band, sma, lower_band
    
    @staticmethod
    def calculate_ema(data, period):
        """Calculate Exponential Moving Average"""
        return data['Close'].ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_sma(data, period):
        """Calculate Simple Moving Average"""
        return data['Close'].rolling(window=period).mean()
    
    @staticmethod
    def calculate_atr(data, period=14):
        """
        Calculate Average True Range (ATR) for volatility measurement
        """
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    @staticmethod
    def calculate_volume_sma(data, period=20):
        """Calculate Volume Simple Moving Average"""
        return data['Volume'].rolling(window=period).mean()
    
    @staticmethod
    def calculate_stochastic(data, period=14, smooth_k=3, smooth_d=3):
        """
        Calculate Stochastic Oscillator
        %K < 20: Oversold
        %K > 80: Overbought
        """
        low_min = data['Low'].rolling(window=period).min()
        high_max = data['High'].rolling(window=period).max()
        
        k_percent = 100 * ((data['Close'] - low_min) / (high_max - low_min))
        k_percent = k_percent.rolling(window=smooth_k).mean()
        d_percent = k_percent.rolling(window=smooth_d).mean()
        
        return k_percent, d_percent
    
    @staticmethod
    def calculate_adx(data, period=14):
        """
        Calculate Average Directional Index (ADX) for trend strength
        ADX > 25: Strong trend
        ADX < 20: Weak trend
        """
        high_diff = data['High'].diff()
        low_diff = -data['Low'].diff()
        
        pos_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        neg_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        atr = TechnicalIndicators.calculate_atr(data, period)
        
        pos_di = 100 * (pos_dm.rolling(window=period).mean() / atr)
        neg_di = 100 * (neg_dm.rolling(window=period).mean() / atr)
        
        dx = 100 * np.abs(pos_di - neg_di) / (pos_di + neg_di)
        adx = dx.rolling(window=period).mean()
        
        return adx, pos_di, neg_di
    
    @staticmethod
    def calculate_vwap(data):
        """
        Calculate Volume Weighted Average Price (VWAP)
        Important for intraday trading
        """
        typical_price = (data['High'] + data['Low'] + data['Close']) / 3
        vwap = (typical_price * data['Volume']).cumsum() / data['Volume'].cumsum()
        return vwap
    
    @staticmethod
    def identify_support_resistance(data, window=20):
        """
        Identify support and resistance levels
        """
        data['resistance'] = data['High'].rolling(window=window).max()
        data['support'] = data['Low'].rolling(window=window).min()
        return data['support'], data['resistance']
    
    @staticmethod
    def calculate_momentum(data, period=10):
        """Calculate price momentum"""
        return data['Close'].diff(period)
    
    @staticmethod
    def calculate_rate_of_change(data, period=10):
        """Calculate Rate of Change (ROC)"""
        return ((data['Close'] - data['Close'].shift(period)) / data['Close'].shift(period)) * 100
