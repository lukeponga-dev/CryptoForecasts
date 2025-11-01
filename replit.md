# Cryptocurrency Price Prediction Dashboard

A professional web-based cryptocurrency analytics dashboard built with Streamlit, featuring real-time price tracking, technical analysis, and machine learning-based price predictions.

## Overview

This dashboard provides comprehensive cryptocurrency analysis with a dark trading interface inspired by TradingView and CoinMarketCap. It includes real-time price data, technical indicators, predictive analytics, and multi-coin comparison capabilities.

## Recent Changes

**November 1, 2025** - Initial Implementation
- Created full-featured crypto dashboard with single coin and comparison modes
- Implemented CoinGecko API integration for real-time and historical data
- Built technical indicators module (SMA, EMA, RSI, Bollinger Bands, MACD)
- Developed price prediction engine with multiple forecasting methods
- Applied dark theme with professional trading interface design
- Successfully tested all features including charts, predictions, and comparisons

## Project Architecture

### Core Files

1. **app.py** - Main Streamlit application
   - Two view modes: Single Coin Analysis and Comparison View
   - Interactive Plotly charts with technical indicators
   - Sidebar navigation with coin selection and settings
   - Custom CSS for professional trading interface

2. **crypto_api.py** - CoinGecko API Integration
   - Fetches current prices with 24h change, volume, market cap
   - Retrieves historical market data (prices, volumes)
   - Supports 10 major cryptocurrencies
   - Error handling with try/except blocks

3. **technical_indicators.py** - Technical Analysis
   - Simple Moving Average (SMA)
   - Exponential Moving Average (EMA)
   - Relative Strength Index (RSI)
   - Bollinger Bands
   - MACD (Moving Average Convergence Divergence)
   - Trading signal generation (Oversold/Overbought, Bullish/Bearish crosses)

4. **prediction.py** - Price Forecasting
   - Advanced ML: Linear regression with rolling window features
   - Linear Trend: Simple trend extrapolation
   - Moving Average: EMA-based predictions
   - Confidence metrics based on R² score and volatility
   - Prediction accuracy calculations

5. **.streamlit/config.toml** - Application Configuration
   - Server settings (port 5000, address 0.0.0.0)
   - Dark theme configuration with custom colors

## Features

### Single Coin Analysis
- Real-time price metrics (current price, 24h change, volume, market cap)
- Interactive price charts with multiple technical indicators
- RSI momentum indicator with overbought/oversold zones
- Volume analysis with color-coded bars
- Price predictions with confidence intervals
- Technical signal dashboard
- Customizable timeframes (1d, 7d, 30d, 90d, 1y)

### Comparison View
- Side-by-side comparison of 2-4 cryptocurrencies
- Normalized price chart (base 100) for relative performance
- Individual price charts for each selected coin
- Performance metrics table with returns and volatility
- Market cap comparison

### Prediction Engine
- Three forecasting methods available
- 1-30 day prediction horizons
- Confidence scores based on model accuracy
- Visual prediction charts with confidence intervals
- Detailed forecast tables

## Supported Cryptocurrencies

- Bitcoin (BTC)
- Ethereum (ETH)
- Solana (SOL)
- BNB
- XRP
- Cardano (ADA)
- Dogecoin (DOGE)
- Polkadot (DOT)
- Avalanche (AVAX)
- Chainlink (LINK)

## Design System

### Color Scheme
- **Primary**: #1E88E5 (Trading Blue)
- **Secondary**: #FF6B35 (Bullish Orange)
- **Success**: #4CAF50 (Profit Green)
- **Warning**: #F44336 (Loss Red)
- **Background**: #0D1421 (Dark Navy)
- **Surface**: #1E2329 (Card Grey)

### Typography
- Font Family: Roboto Mono (metrics), Inter/SF Pro (headers)
- High contrast design for readability
- Professional trading interface aesthetics

## Technical Stack

### Dependencies
- **streamlit** - Web application framework
- **plotly** - Interactive charting library
- **pandas** - Data manipulation and analysis
- **numpy** - Numerical computations
- **requests** - HTTP requests for API calls
- **scikit-learn** - Machine learning models

### Data Source
- **CoinGecko API** (Free tier)
  - Base URL: https://api.coingecko.com/api/v3
  - Data cached for 5 minutes (TTL=300)
  - No API key required

## User Preferences

- None specified yet

## Usage

The dashboard is accessible via the web interface on port 5000. Users can:

1. Select between Single Coin Analysis and Comparison View
2. Choose cryptocurrencies from the sidebar dropdown
3. Adjust timeframes to view different historical periods
4. Configure prediction settings (forecast days and method)
5. Refresh data manually using the refresh button
6. Analyze technical indicators and trading signals
7. View price predictions with confidence metrics

## Notes

- Data is cached for 5 minutes to reduce API calls
- The dashboard uses CoinGecko's free API (no authentication required)
- Predictions are for informational purposes only - not financial advice
- All timestamps are displayed in the user's local time
- Charts are fully interactive with zoom, pan, and hover details

## Future Enhancements

Potential improvements suggested by architect review:
- Add user-visible messaging for API rate-limit responses
- Log detailed prediction metrics (R², volatility) for user transparency
- Expand indicator-driven signals (MACD crossovers, Fibonacci levels)
- Implement portfolio tracking functionality
- Add custom alerts for price movements
- Enable data export capabilities (CSV, PDF reports)
