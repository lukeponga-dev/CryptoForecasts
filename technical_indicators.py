import pandas as pd
import numpy as np

class TechnicalIndicators:
    """Calculate technical indicators for cryptocurrency analysis"""
    
    @staticmethod
    def moving_average(df, window=20, column='price'):
        """Calculate Simple Moving Average"""
        return df[column].rolling(window=window).mean()
    
    @staticmethod
    def exponential_moving_average(df, span=20, column='price'):
        """Calculate Exponential Moving Average"""
        return df[column].ewm(span=span, adjust=False).mean()
    
    @staticmethod
    def rsi(df, period=14, column='price'):
        """Calculate Relative Strength Index"""
        delta = df[column].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def bollinger_bands(df, window=20, num_std=2, column='price'):
        """Calculate Bollinger Bands"""
        sma = df[column].rolling(window=window).mean()
        std = df[column].rolling(window=window).std()
        
        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)
        
        return upper_band, sma, lower_band
    
    @staticmethod
    def macd(df, fast=12, slow=26, signal=9, column='price'):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        ema_fast = df[column].ewm(span=fast, adjust=False).mean()
        ema_slow = df[column].ewm(span=slow, adjust=False).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def volatility(df, window=20, column='price'):
        """Calculate price volatility"""
        returns = df[column].pct_change()
        return returns.rolling(window=window).std() * np.sqrt(365)
    
    @staticmethod
    def add_all_indicators(df, column='price'):
        """Add all technical indicators to dataframe"""
        df = df.copy()
        
        # Moving Averages
        df['SMA_20'] = TechnicalIndicators.moving_average(df, 20, column)
        df['SMA_50'] = TechnicalIndicators.moving_average(df, 50, column)
        df['EMA_20'] = TechnicalIndicators.exponential_moving_average(df, 20, column)
        
        # RSI
        df['RSI'] = TechnicalIndicators.rsi(df, 14, column)
        
        # Bollinger Bands
        bb_upper, bb_middle, bb_lower = TechnicalIndicators.bollinger_bands(df, 20, 2, column)
        df['BB_Upper'] = bb_upper
        df['BB_Middle'] = bb_middle
        df['BB_Lower'] = bb_lower
        
        # MACD
        macd_line, signal_line, histogram = TechnicalIndicators.macd(df, column=column)
        df['MACD'] = macd_line
        df['MACD_Signal'] = signal_line
        df['MACD_Histogram'] = histogram
        
        # Volatility
        df['Volatility'] = TechnicalIndicators.volatility(df, 20, column)
        
        return df
