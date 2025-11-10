"""
Data Fetcher Module
Fetches stock data from various sources for backtesting and live trading
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


class DataFetcher:
    """
    Fetch stock market data for analysis and trading
    """
    
    @staticmethod
    def fetch_intraday_data(symbol, period='5d', interval='5m'):
        """
        Fetch intraday data from Yahoo Finance
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'RELIANCE.NS')
            period: Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max')
            interval: Data interval ('1m', '2m', '5m', '15m', '30m', '60m', '90m', '1h', '1d')
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                print(f"No data found for {symbol}")
                return None
            
            # Reset index to make datetime a column
            data.reset_index(inplace=True)
            
            # Rename columns for consistency
            data.columns = ['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume', 
                           'Dividends', 'Stock Splits']
            
            # Keep only OHLCV columns
            data = data[['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume']]
            
            # Set datetime as index
            data.set_index('Datetime', inplace=True)
            
            print(f"Fetched {len(data)} data points for {symbol}")
            print(f"Date range: {data.index[0]} to {data.index[-1]}")
            
            return data
            
        except Exception as e:
            print(f"Error fetching data for {symbol}: {str(e)}")
            return None
    
    @staticmethod
    def fetch_daily_data(symbol, start_date=None, end_date=None):
        """
        Fetch daily data from Yahoo Finance
        
        Args:
            symbol: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD format or datetime object)
            end_date: End date (YYYY-MM-DD format or datetime object)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            if start_date is None:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            
            if end_date is None:
                end_date = datetime.now().strftime('%Y-%m-%d')
            
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date)
            
            if data.empty:
                print(f"No data found for {symbol}")
                return None
            
            # Reset index
            data.reset_index(inplace=True)
            
            # Rename columns
            data.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 
                           'Dividends', 'Stock Splits']
            
            # Keep only OHLCV columns
            data = data[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
            
            # Set date as index
            data.set_index('Date', inplace=True)
            
            print(f"Fetched {len(data)} data points for {symbol}")
            print(f"Date range: {data.index[0]} to {data.index[-1]}")
            
            return data
            
        except Exception as e:
            print(f"Error fetching data for {symbol}: {str(e)}")
            return None
    
    @staticmethod
    def get_stock_info(symbol):
        """
        Get stock information
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            relevant_info = {
                'symbol': info.get('symbol', 'N/A'),
                'name': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'current_price': info.get('currentPrice', 'N/A'),
                'previous_close': info.get('previousClose', 'N/A'),
                'volume': info.get('volume', 'N/A'),
                'avg_volume': info.get('averageVolume', 'N/A'),
            }
            
            return relevant_info
            
        except Exception as e:
            print(f"Error fetching info for {symbol}: {str(e)}")
            return None
    
    @staticmethod
    def load_from_csv(file_path):
        """
        Load data from CSV file
        
        Expected columns: Date/Datetime, Open, High, Low, Close, Volume
        """
        try:
            data = pd.read_csv(file_path)
            
            # Try to identify datetime column
            datetime_col = None
            for col in ['Date', 'Datetime', 'date', 'datetime', 'timestamp']:
                if col in data.columns:
                    datetime_col = col
                    break
            
            if datetime_col:
                data[datetime_col] = pd.to_datetime(data[datetime_col])
                data.set_index(datetime_col, inplace=True)
            
            # Ensure required columns exist
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            for col in required_cols:
                if col not in data.columns:
                    # Try case-insensitive match
                    matching_cols = [c for c in data.columns if c.lower() == col.lower()]
                    if matching_cols:
                        data.rename(columns={matching_cols[0]: col}, inplace=True)
                    else:
                        raise ValueError(f"Required column '{col}' not found in CSV")
            
            print(f"Loaded {len(data)} data points from {file_path}")
            return data[required_cols]
            
        except Exception as e:
            print(f"Error loading CSV file: {str(e)}")
            return None
    
    @staticmethod
    def save_to_csv(data, file_path):
        """
        Save data to CSV file
        """
        try:
            data.to_csv(file_path)
            print(f"Data saved to {file_path}")
            return True
        except Exception as e:
            print(f"Error saving to CSV: {str(e)}")
            return False


# Popular stock symbols for reference
POPULAR_SYMBOLS = {
    'US': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM', 'V', 'WMT'],
    'INDIA': ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS', 
              'ICICIBANK.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ITC.NS', 'KOTAKBANK.NS'],
    'CRYPTO': ['BTC-USD', 'ETH-USD', 'BNB-USD', 'XRP-USD', 'ADA-USD']
}
