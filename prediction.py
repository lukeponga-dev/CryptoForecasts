import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

class PricePredictor:
    """Generate price predictions using machine learning and statistical methods"""
    
    @staticmethod
    def prepare_features(df, lookback=7):
        """Prepare features for prediction"""
        if df.empty or len(df) < lookback + 1:
            return None, None, None
        
        prices = df['price'].values
        features = []
        targets = []
        
        for i in range(lookback, len(prices)):
            features.append(prices[i-lookback:i])
            targets.append(prices[i])
        
        return np.array(features), np.array(targets), prices
    
    @staticmethod
    def linear_trend_prediction(df, forecast_days=7):
        """Simple linear trend prediction"""
        if df.empty or len(df) < 10:
            return None, None
        
        prices = df['price'].values
        X = np.arange(len(prices)).reshape(-1, 1)
        y = prices
        
        # Fit linear regression
        model = LinearRegression()
        model.fit(X, y)
        
        # Make predictions
        future_X = np.arange(len(prices), len(prices) + forecast_days).reshape(-1, 1)
        predictions = model.predict(future_X)
        
        # Calculate confidence (based on R² score)
        train_predictions = model.predict(X)
        r2 = r2_score(y, train_predictions)
        confidence = max(0, min(100, r2 * 100))
        
        return predictions, confidence
    
    @staticmethod
    def moving_average_prediction(df, forecast_days=7, window=7):
        """Moving average based prediction"""
        if df.empty or len(df) < window:
            return None, None
        
        prices = df['price'].values
        
        # Use exponential moving average for trend
        alpha = 2 / (window + 1)
        ema = prices[-1]
        trend = (prices[-1] - prices[-window]) / window
        
        predictions = []
        for i in range(forecast_days):
            next_price = ema + trend * (i + 1)
            predictions.append(next_price)
        
        # Calculate confidence based on recent volatility
        recent_volatility = np.std(prices[-window:]) / np.mean(prices[-window:])
        confidence = max(0, min(100, (1 - recent_volatility) * 100))
        
        return np.array(predictions), confidence
    
    @staticmethod
    def advanced_prediction(df, forecast_days=7):
        """Advanced prediction using multiple features"""
        lookback = 7
        X, y, prices = PricePredictor.prepare_features(df, lookback)
        
        if X is None or len(X) < 20:
            return PricePredictor.linear_trend_prediction(df, forecast_days)
        
        # Split into train and test
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train model
        model = LinearRegression()
        model.fit(X_train_scaled, y_train)
        
        # Evaluate
        test_pred = model.predict(X_test_scaled)
        mse = mean_squared_error(y_test, test_pred)
        mae = mean_absolute_error(y_test, test_pred)
        r2 = r2_score(y_test, test_pred)
        
        # Generate future predictions
        current_window = prices[-lookback:]
        future_predictions = []
        
        for _ in range(forecast_days):
            X_pred = current_window.reshape(1, -1)
            X_pred_scaled = scaler.transform(X_pred)
            next_price = model.predict(X_pred_scaled)[0]
            future_predictions.append(next_price)
            current_window = np.append(current_window[1:], next_price)
        
        # Calculate confidence
        confidence = max(0, min(100, r2 * 100))
        
        return np.array(future_predictions), confidence
    
    @staticmethod
    def get_prediction_metrics(df, predictions, actual_prices=None):
        """Calculate prediction accuracy metrics"""
        metrics = {}
        
        if predictions is None or len(predictions) == 0:
            return metrics
        
        # Current price
        current_price = df['price'].iloc[-1] if not df.empty else 0
        
        # Predicted change
        predicted_change = ((predictions[-1] - current_price) / current_price) * 100
        
        metrics['current_price'] = current_price
        metrics['predicted_price_7d'] = predictions[-1] if len(predictions) >= 7 else predictions[-1]
        metrics['predicted_change'] = predicted_change
        metrics['prediction_trend'] = 'Bullish' if predicted_change > 0 else 'Bearish'
        
        # If actual prices available, calculate accuracy
        if actual_prices is not None and len(actual_prices) > 0:
            min_len = min(len(predictions), len(actual_prices))
            if min_len > 0:
                mape = np.mean(np.abs((actual_prices[:min_len] - predictions[:min_len]) / actual_prices[:min_len])) * 100
                metrics['accuracy'] = max(0, 100 - mape)
        
        return metrics
