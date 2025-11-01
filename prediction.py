import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

class PricePredictor:
    """Predict cryptocurrency prices using various methods"""
    
    @staticmethod
    def linear_trend_prediction(df, forecast_days=7, column='price'):
        """Simple linear regression prediction"""
        if len(df) < 10:
            return None, None, {}
        
        df = df.copy().dropna()
        
        # Prepare data
        X = np.arange(len(df)).reshape(-1, 1)
        y = df[column].values
        
        # Train model
        model = LinearRegression()
        model.fit(X, y)
        
        # Make predictions
        future_X = np.arange(len(df), len(df) + forecast_days).reshape(-1, 1)
        predictions = model.predict(future_X)
        
        # Calculate metrics
        train_predictions = model.predict(X)
        mae = mean_absolute_error(y, train_predictions)
        rmse = np.sqrt(mean_squared_error(y, train_predictions))
        r2 = r2_score(y, train_predictions)
        
        # Calculate confidence
        confidence = max(0, min(100, r2 * 100)) if r2 > 0 else 0
        
        metrics = {
            'mae': mae,
            'rmse': rmse,
            'r2': r2,
            'confidence': confidence,
            'trend': 'Bullish' if model.coef_[0] > 0 else 'Bearish',
            'trend_strength': abs(model.coef_[0])
        }
        
        # Create prediction dataframe
        last_date = df.index[-1]
        future_dates = pd.date_range(start=last_date, periods=forecast_days + 1, freq='D')[1:]
        pred_df = pd.DataFrame({
            'date': future_dates,
            'predicted_price': predictions
        })
        pred_df.set_index('date', inplace=True)
        
        return pred_df, model, metrics
    
    @staticmethod
    def moving_average_prediction(df, window=20, forecast_days=7, column='price'):
        """Moving average based prediction"""
        if len(df) < window:
            return None, {}
        
        df = df.copy()
        ma = df[column].rolling(window=window).mean()
        
        # Simple extrapolation
        last_ma = ma.iloc[-1]
        recent_trend = ma.iloc[-5:].diff().mean()
        
        predictions = [last_ma + recent_trend * i for i in range(1, forecast_days + 1)]
        
        last_date = df.index[-1]
        future_dates = pd.date_range(start=last_date, periods=forecast_days + 1, freq='D')[1:]
        pred_df = pd.DataFrame({
            'date': future_dates,
            'predicted_price': predictions
        })
        pred_df.set_index('date', inplace=True)
        
        # Calculate simple confidence based on recent volatility
        volatility = df[column].pct_change().std()
        confidence = max(30, min(70, 70 - volatility * 1000))
        
        metrics = {
            'confidence': confidence,
            'trend': 'Bullish' if recent_trend > 0 else 'Bearish',
            'volatility': volatility
        }
        
        return pred_df, metrics
    
    @staticmethod
    def ensemble_prediction(df, forecast_days=7, column='price'):
        """Combine multiple prediction methods"""
        # Linear trend
        linear_pred, _, linear_metrics = PricePredictor.linear_trend_prediction(
            df, forecast_days, column
        )
        
        # Moving average
        ma_pred, ma_metrics = PricePredictor.moving_average_prediction(
            df, 20, forecast_days, column
        )
        
        if linear_pred is None or ma_pred is None:
            return None, {}
        
        # Combine predictions
        ensemble_prices = (linear_pred['predicted_price'] + ma_pred['predicted_price']) / 2
        
        pred_df = pd.DataFrame({
            'date': linear_pred.index,
            'predicted_price': ensemble_prices,
            'linear_prediction': linear_pred['predicted_price'],
            'ma_prediction': ma_pred['predicted_price']
        })
        pred_df.set_index('date', inplace=True)
        
        # Average confidence
        avg_confidence = (linear_metrics.get('confidence', 50) + ma_metrics.get('confidence', 50)) / 2
        
        metrics = {
            'confidence': avg_confidence,
            'trend': linear_metrics.get('trend', 'Neutral'),
            'r2': linear_metrics.get('r2', 0),
            'mae': linear_metrics.get('mae', 0),
            'method': 'Ensemble (Linear + MA)'
        }
        
        return pred_df, metrics
