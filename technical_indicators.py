import pandas as pd
import numpy as np

class TechnicalIndicators:
    """Calculate technical indicators for cryptocurrency analysis"""
    
    @staticmethod
    def calculate_sma(data, period=20):
        """Calculate Simple Moving Average"""
        return data.rolling(window=period).mean()
    
    @staticmethod
    def calculate_ema(data, period=20):
        """Calculate Exponential Moving Average"""
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data, period=14):
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_bollinger_bands(data, period=20, std_dev=2):
        """Calculate Bollinger Bands"""
        sma = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return sma, upper_band, lower_band
    
    @staticmethod
    def calculate_macd(data, fast=12, slow=26, signal=9):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        ema_fast = data.ewm(span=fast, adjust=False).mean()
        ema_slow = data.ewm(span=slow, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def calculate_fibonacci_levels(data):
        """Calculate Fibonacci retracement levels"""
        if len(data) < 2:
            return {}
        
        high = data.max()
        low = data.min()
        diff = high - low
        
        levels = {
            '0.0%': high,
            '23.6%': high - (diff * 0.236),
            '38.2%': high - (diff * 0.382),
            '50.0%': high - (diff * 0.5),
            '61.8%': high - (diff * 0.618),
            '78.6%': high - (diff * 0.786),
            '100.0%': low
        }
        
        return levels
    
    @staticmethod
    def calculate_obv(prices, volumes):
        """Calculate On-Balance Volume"""
        obv = pd.Series(index=prices.index, dtype=float)
        obv.iloc[0] = volumes.iloc[0]
        
        for i in range(1, len(prices)):
            if prices.iloc[i] > prices.iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] + volumes.iloc[i]
            elif prices.iloc[i] < prices.iloc[i-1]:
                obv.iloc[i] = obv.iloc[i-1] - volumes.iloc[i]
            else:
                obv.iloc[i] = obv.iloc[i-1]
        
        return obv
    
    @staticmethod
    def calculate_vwap(prices, volumes):
        """Calculate Volume Weighted Average Price"""
        typical_price = prices
        vwap = (typical_price * volumes).cumsum() / volumes.cumsum()
        return vwap
    
    @staticmethod
    def add_all_indicators(df):
        """Add all technical indicators to DataFrame"""
        if df.empty or 'price' not in df.columns:
            return df
        
        prices = df['price']
        
        # Moving Averages
        df['SMA_20'] = TechnicalIndicators.calculate_sma(prices, 20)
        df['SMA_50'] = TechnicalIndicators.calculate_sma(prices, 50)
        df['EMA_12'] = TechnicalIndicators.calculate_ema(prices, 12)
        df['EMA_26'] = TechnicalIndicators.calculate_ema(prices, 26)
        
        # RSI
        df['RSI'] = TechnicalIndicators.calculate_rsi(prices, 14)
        
        # Bollinger Bands
        bb_middle, bb_upper, bb_lower = TechnicalIndicators.calculate_bollinger_bands(prices, 20, 2)
        df['BB_Middle'] = bb_middle
        df['BB_Upper'] = bb_upper
        df['BB_Lower'] = bb_lower
        
        # MACD
        macd, signal, histogram = TechnicalIndicators.calculate_macd(prices)
        df['MACD'] = macd
        df['MACD_Signal'] = signal
        df['MACD_Histogram'] = histogram
        
        # Volume indicators
        if 'volume' in df.columns and len(df['volume']) > 0:
            df['OBV'] = TechnicalIndicators.calculate_obv(prices, df['volume'])
            df['VWAP'] = TechnicalIndicators.calculate_vwap(prices, df['volume'])
        
        return df
    
    @staticmethod
    def get_trading_signals(df):
        """Generate trading signals based on indicators"""
        signals = {}
        
        if df.empty or len(df) < 2:
            return signals
        
        latest = df.iloc[-1]
        previous = df.iloc[-2]
        
        # RSI Signal
        if 'RSI' in df.columns and not pd.isna(latest['RSI']):
            if latest['RSI'] < 30:
                signals['RSI'] = {'signal': 'Oversold', 'value': latest['RSI'], 'color': '#4CAF50'}
            elif latest['RSI'] > 70:
                signals['RSI'] = {'signal': 'Overbought', 'value': latest['RSI'], 'color': '#F44336'}
            else:
                signals['RSI'] = {'signal': 'Neutral', 'value': latest['RSI'], 'color': '#FFA726'}
        
        # Moving Average Signal
        if 'SMA_20' in df.columns and 'SMA_50' in df.columns:
            if not pd.isna(latest['SMA_20']) and not pd.isna(latest['SMA_50']):
                if latest['SMA_20'] > latest['SMA_50'] and previous['SMA_20'] <= previous['SMA_50']:
                    signals['MA_Cross'] = {'signal': 'Bullish Cross', 'color': '#4CAF50'}
                elif latest['SMA_20'] < latest['SMA_50'] and previous['SMA_20'] >= previous['SMA_50']:
                    signals['MA_Cross'] = {'signal': 'Bearish Cross', 'color': '#F44336'}
        
        # Bollinger Bands Signal
        if all(col in df.columns for col in ['BB_Upper', 'BB_Lower', 'price']):
            if not pd.isna(latest['BB_Upper']) and not pd.isna(latest['BB_Lower']):
                if latest['price'] >= latest['BB_Upper']:
                    signals['BB'] = {'signal': 'Upper Band', 'color': '#F44336'}
                elif latest['price'] <= latest['BB_Lower']:
                    signals['BB'] = {'signal': 'Lower Band', 'color': '#4CAF50'}
        
        # MACD Signal
        if all(col in df.columns for col in ['MACD', 'MACD_Signal']):
            if not pd.isna(latest['MACD']) and not pd.isna(latest['MACD_Signal']):
                if latest['MACD'] > latest['MACD_Signal'] and previous['MACD'] <= previous['MACD_Signal']:
                    signals['MACD'] = {'signal': 'Bullish Crossover', 'color': '#4CAF50'}
                elif latest['MACD'] < latest['MACD_Signal'] and previous['MACD'] >= previous['MACD_Signal']:
                    signals['MACD'] = {'signal': 'Bearish Crossover', 'color': '#F44336'}
                elif latest['MACD'] > latest['MACD_Signal']:
                    signals['MACD'] = {'signal': 'Bullish', 'color': '#4CAF50'}
                else:
                    signals['MACD'] = {'signal': 'Bearish', 'color': '#F44336'}
        
        return signals
