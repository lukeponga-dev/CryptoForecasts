import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time

from crypto_api import CryptoAPI
from technical_indicators import TechnicalIndicators
from prediction import PricePredictor
from export_data import DataExporter

# Page config
st.set_page_config(
    page_title="Crypto Price Prediction Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional trading interface
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --trading-blue: #1E88E5;
        --bullish-orange: #FF6B35;
        --profit-green: #4CAF50;
        --loss-red: #F44336;
        --dark-navy: #0D1421;
        --card-grey: #1E2329;
    }
    
    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Metric cards styling */
    [data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: 600;
        font-family: 'Roboto Mono', monospace;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 14px;
        color: #B0B0B0;
    }
    
    /* Custom cards */
    .metric-card {
        background: #1E2329;
        padding: 20px;
        border-radius: 8px;
        border-left: 4px solid #1E88E5;
        margin: 10px 0;
    }
    
    .signal-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 12px;
        font-weight: 600;
        margin: 2px;
    }
    
    /* Headers */
    h1, h2, h3 {
        font-family: 'Inter', 'SF Pro', sans-serif;
        color: #FFFFFF;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #1E2329;
    }
    
    /* Button styling */
    .stButton > button {
        background-color: #1E88E5;
        color: white;
        border-radius: 6px;
        border: none;
        padding: 8px 16px;
        font-weight: 500;
    }
    
    .stButton > button:hover {
        background-color: #1976D2;
    }
    
    /* Selectbox styling */
    [data-baseweb="select"] {
        background-color: #1E2329;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'favorites' not in st.session_state:
    st.session_state.favorites = ['bitcoin', 'ethereum']
if 'refresh_time' not in st.session_state:
    st.session_state.refresh_time = datetime.now()

# Sidebar
with st.sidebar:
    st.title("🚀 Crypto Dashboard")
    st.markdown("---")
    
    # Mode selection
    mode = st.radio("View Mode", ["Single Coin Analysis", "Comparison View"], key="mode")
    
    st.markdown("---")
    
    # Coin selection
    coin_options = {coin_id: f"{data['symbol']} - {data['name']}" 
                    for coin_id, data in CryptoAPI.SUPPORTED_COINS.items()}
    
    if mode == "Single Coin Analysis":
        selected_coin = st.selectbox(
            "Select Cryptocurrency",
            options=list(coin_options.keys()),
            format_func=lambda x: coin_options[x],
            key="single_coin"
        )
        selected_coins = [selected_coin]
    else:
        selected_coins = st.multiselect(
            "Select Cryptocurrencies (2-4)",
            options=list(coin_options.keys()),
            default=['bitcoin', 'ethereum'],
            format_func=lambda x: coin_options[x],
            max_selections=4,
            key="compare_coins"
        )
    
    st.markdown("---")
    
    # Timeframe selection
    timeframe = st.selectbox(
        "Timeframe",
        options=[1, 7, 30, 90, 365],
        format_func=lambda x: f"{x} Day{'s' if x > 1 else ''}",
        index=2,
        key="timeframe"
    )
    
    # Prediction settings
    st.markdown("---")
    st.subheader("⚡ Prediction Settings")
    
    forecast_days = st.slider("Forecast Days", 1, 30, 7, key="forecast_days")
    
    prediction_method = st.selectbox(
        "Method",
        ["Advanced ML", "Linear Trend", "Moving Average"],
        key="pred_method"
    )
    
    st.markdown("---")
    st.subheader("📈 Chart Options")
    
    show_fibonacci = st.checkbox("Show Fibonacci Levels", value=False, key="show_fib")
    show_vwap = st.checkbox("Show VWAP", value=False, key="show_vwap")
    
    st.markdown("---")
    
    # Refresh button
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.session_state.refresh_time = datetime.now()
        st.rerun()
    
    st.caption(f"Last updated: {st.session_state.refresh_time.strftime('%H:%M:%S')}")

# Main content
st.title("📈 Cryptocurrency Price Prediction Dashboard")

# Validate selection for comparison mode
if mode == "Comparison View" and len(selected_coins) < 2:
    st.warning("⚠️ Please select at least 2 cryptocurrencies for comparison.")
    st.stop()

# Fetch data
@st.cache_data(ttl=300)
def fetch_data(coin_id, days):
    """Fetch and cache cryptocurrency data"""
    df = CryptoAPI.get_historical_data(coin_id, days)
    if not df.empty:
        df = TechnicalIndicators.add_all_indicators(df)
    return df

@st.cache_data(ttl=300)
def fetch_current_prices(coin_ids):
    """Fetch and cache current prices"""
    return CryptoAPI.get_current_price(coin_ids)

# Get current prices
current_prices = fetch_current_prices(selected_coins)

if mode == "Single Coin Analysis":
    # Single coin detailed analysis
    coin_id = selected_coins[0]
    coin_info = CryptoAPI.SUPPORTED_COINS[coin_id]
    
    # Header with current price
    col1, col2, col3, col4 = st.columns(4)
    
    price_data = current_prices.get(coin_id, {})
    current_price = price_data.get('usd', 0)
    change_24h = price_data.get('usd_24h_change', 0)
    volume_24h = price_data.get('usd_24h_vol', 0)
    market_cap = price_data.get('usd_market_cap', 0)
    
    with col1:
        st.metric(
            f"{coin_info['symbol']} Price",
            f"${current_price:,.2f}",
            f"{change_24h:.2f}%",
            delta_color="normal"
        )
    
    with col2:
        st.metric("24h Volume", f"${volume_24h/1e9:.2f}B" if volume_24h > 1e9 else f"${volume_24h/1e6:.2f}M")
    
    with col3:
        st.metric("Market Cap", f"${market_cap/1e9:.2f}B" if market_cap > 1e9 else f"${market_cap/1e6:.2f}M")
    
    with col4:
        trend = "🟢 Bullish" if change_24h > 0 else "🔴 Bearish"
        st.metric("24h Trend", trend)
    
    st.markdown("---")
    
    # Fetch historical data
    with st.spinner(f"Loading {coin_info['name']} data..."):
        df = fetch_data(coin_id, timeframe)
    
    if df.empty:
        st.error("Failed to load data. Please try again.")
        st.stop()
    
    # Main chart with technical indicators
    tab1, tab2, tab3 = st.tabs(["📊 Price & Indicators", "🔮 Predictions", "📉 Technical Signals"])
    
    with tab1:
        # Price chart with indicators
        fig = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.04,
            row_heights=[0.4, 0.2, 0.2, 0.2],
            subplot_titles=('Price & Moving Averages', 'RSI', 'MACD', 'Volume')
        )
        
        # Candlestick or line chart
        fig.add_trace(
            go.Scatter(x=df.index, y=df['price'], name='Price', 
                      line=dict(color='#1E88E5', width=2)),
            row=1, col=1
        )
        
        # Moving averages
        if 'SMA_20' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['SMA_20'], name='SMA 20',
                          line=dict(color='#FF6B35', width=1, dash='dash')),
                row=1, col=1
            )
        
        if 'SMA_50' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['SMA_50'], name='SMA 50',
                          line=dict(color='#4CAF50', width=1, dash='dash')),
                row=1, col=1
            )
        
        # Bollinger Bands
        if all(col in df.columns for col in ['BB_Upper', 'BB_Lower', 'BB_Middle']):
            fig.add_trace(
                go.Scatter(x=df.index, y=df['BB_Upper'], name='BB Upper',
                          line=dict(color='rgba(255,255,255,0.2)', width=1),
                          showlegend=False),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=df.index, y=df['BB_Lower'], name='BB Lower',
                          line=dict(color='rgba(255,255,255,0.2)', width=1),
                          fill='tonexty', fillcolor='rgba(30,136,229,0.1)',
                          showlegend=False),
                row=1, col=1
            )
        
        # VWAP
        if show_vwap and 'VWAP' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['VWAP'], name='VWAP',
                          line=dict(color='#9C27B0', width=2, dash='dot')),
                row=1, col=1
            )
        
        # Fibonacci Levels
        if show_fibonacci:
            fib_levels = TechnicalIndicators.calculate_fibonacci_levels(df['price'])
            fib_colors = ['#FF6B35', '#FFA726', '#FFC107', '#4CAF50', '#1E88E5', '#9C27B0', '#E91E63']
            for idx, (level, price) in enumerate(fib_levels.items()):
                fig.add_hline(
                    y=price,
                    line_dash="dash",
                    line_color=fib_colors[idx % len(fib_colors)],
                    opacity=0.4,
                    annotation_text=f"Fib {level}: ${price:,.2f}",
                    annotation_position="right",
                    row=1, col=1
                )
        
        # RSI
        if 'RSI' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['RSI'], name='RSI',
                          line=dict(color='#FFA726', width=2)),
                row=2, col=1
            )
            fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=2, col=1)
        
        # MACD
        if all(col in df.columns for col in ['MACD', 'MACD_Signal', 'MACD_Histogram']):
            fig.add_trace(
                go.Scatter(x=df.index, y=df['MACD'], name='MACD',
                          line=dict(color='#1E88E5', width=2)),
                row=3, col=1
            )
            fig.add_trace(
                go.Scatter(x=df.index, y=df['MACD_Signal'], name='Signal',
                          line=dict(color='#FF6B35', width=2)),
                row=3, col=1
            )
            fig.add_trace(
                go.Bar(x=df.index, y=df['MACD_Histogram'], name='Histogram',
                      marker=dict(color=['#4CAF50' if val > 0 else '#F44336' for val in df['MACD_Histogram']])),
                row=3, col=1
            )
            fig.add_hline(y=0, line_dash="solid", line_color="white", opacity=0.3, row=3, col=1)
        
        # Volume
        if 'volume' in df.columns:
            colors = ['#4CAF50' if df['price'].iloc[i] >= df['price'].iloc[i-1] else '#F44336' 
                     for i in range(1, len(df))]
            colors.insert(0, '#4CAF50')
            
            fig.add_trace(
                go.Bar(x=df.index, y=df['volume'], name='Volume',
                      marker=dict(color=colors)),
                row=4, col=1
            )
        
        # Update layout
        fig.update_layout(
            height=1000,
            showlegend=True,
            hovermode='x unified',
            plot_bgcolor='#0D1421',
            paper_bgcolor='#0D1421',
            font=dict(color='white', family='Roboto Mono'),
            xaxis4=dict(rangeslider=dict(visible=False)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        fig.update_xaxes(gridcolor='#2E3440', showgrid=True)
        fig.update_yaxes(gridcolor='#2E3440', showgrid=True)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Export historical data
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            csv_data = DataExporter.export_to_csv(df, f"{coin_id}_historical")
            if csv_data:
                st.download_button(
                    label="📥 Download Historical Data (CSV)",
                    data=csv_data,
                    file_name=f"{coin_id}_historical_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
    
    with tab2:
        st.subheader("🔮 Price Predictions")
        
        # Generate predictions
        with st.spinner("Generating predictions..."):
            if prediction_method == "Advanced ML":
                predictions, confidence = PricePredictor.advanced_prediction(df, forecast_days)
            elif prediction_method == "Linear Trend":
                predictions, confidence = PricePredictor.linear_trend_prediction(df, forecast_days)
            else:
                predictions, confidence = PricePredictor.moving_average_prediction(df, forecast_days)
        
        if predictions is not None:
            # Metrics
            metrics = PricePredictor.get_prediction_metrics(df, predictions)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Current Price", f"${metrics.get('current_price', 0):,.2f}")
            
            with col2:
                pred_price = metrics.get('predicted_price_7d', 0)
                st.metric(
                    f"{forecast_days}d Prediction", 
                    f"${pred_price:,.2f}",
                    f"{metrics.get('predicted_change', 0):.2f}%"
                )
            
            with col3:
                st.metric("Confidence", f"{confidence:.1f}%")
            
            with col4:
                trend = metrics.get('prediction_trend', 'Neutral')
                trend_color = "🟢" if trend == "Bullish" else "🔴"
                st.metric("Trend", f"{trend_color} {trend}")
            
            # Prediction chart
            future_dates = pd.date_range(
                start=df.index[-1] + timedelta(days=1),
                periods=forecast_days,
                freq='D'
            )
            
            fig_pred = go.Figure()
            
            # Historical prices
            fig_pred.add_trace(
                go.Scatter(x=df.index, y=df['price'], name='Historical',
                          line=dict(color='#1E88E5', width=2))
            )
            
            # Predictions
            fig_pred.add_trace(
                go.Scatter(x=future_dates, y=predictions, name='Predicted',
                          line=dict(color='#FF6B35', width=2, dash='dash'),
                          mode='lines+markers')
            )
            
            # Confidence interval
            if confidence > 0:
                error_margin = (100 - confidence) / 100
                upper_bound = predictions * (1 + error_margin)
                lower_bound = predictions * (1 - error_margin)
                
                fig_pred.add_trace(
                    go.Scatter(x=future_dates, y=upper_bound, name='Upper Bound',
                              line=dict(width=0), showlegend=False,
                              hoverinfo='skip')
                )
                fig_pred.add_trace(
                    go.Scatter(x=future_dates, y=lower_bound, name='Lower Bound',
                              line=dict(width=0), fill='tonexty',
                              fillcolor='rgba(255,107,53,0.2)', showlegend=False,
                              hoverinfo='skip')
                )
            
            fig_pred.update_layout(
                title=f"{coin_info['name']} Price Prediction ({prediction_method})",
                height=500,
                plot_bgcolor='#0D1421',
                paper_bgcolor='#0D1421',
                font=dict(color='white', family='Roboto Mono'),
                hovermode='x unified',
                xaxis=dict(gridcolor='#2E3440'),
                yaxis=dict(gridcolor='#2E3440', title='Price (USD)')
            )
            
            st.plotly_chart(fig_pred, use_container_width=True)
            
            # Prediction details
            st.markdown("### 📊 Detailed Forecast")
            pred_df = pd.DataFrame({
                'Date': future_dates,
                'Predicted Price': [f"${p:,.2f}" for p in predictions],
                'Change from Current': [f"{((p - current_price) / current_price * 100):+.2f}%" for p in predictions]
            })
            st.dataframe(pred_df, use_container_width=True, hide_index=True)
            
            # Export predictions
            st.markdown("---")
            col1, col2 = st.columns(2)
            
            with col1:
                csv_pred_data = DataExporter.export_predictions_csv(
                    predictions, future_dates, current_price, coin_info['name']
                )
                if csv_pred_data:
                    st.download_button(
                        label="📥 Download Predictions (CSV)",
                        data=csv_pred_data,
                        file_name=f"{coin_id}_predictions_{datetime.now().strftime('%Y%m%d')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            
            with col2:
                # Generate PDF report
                current_metrics_pdf = {
                    'price': current_price,
                    'change_24h': change_24h,
                    'volume': volume_24h,
                    'market_cap': market_cap
                }
                
                pdf_data = DataExporter.create_pdf_report(
                    coin_info, current_metrics_pdf, df, 
                    predictions, future_dates, confidence
                )
                
                if pdf_data:
                    st.download_button(
                        label="📄 Download Full Report (PDF)",
                        data=pdf_data,
                        file_name=f"{coin_id}_report_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
        else:
            st.warning("Not enough data to generate predictions. Try a longer timeframe.")
    
    with tab3:
        st.subheader("📉 Technical Analysis Signals")
        
        signals = TechnicalIndicators.get_trading_signals(df)
        
        if signals:
            cols = st.columns(len(signals))
            for idx, (indicator, data) in enumerate(signals.items()):
                with cols[idx]:
                    signal_text = data.get('signal', 'N/A')
                    color = data.get('color', '#FFA726')
                    value = data.get('value', None)
                    
                    st.markdown(f"""
                    <div class="metric-card" style="border-left-color: {color};">
                        <h4>{indicator}</h4>
                        <p style="font-size: 20px; color: {color}; font-weight: 600;">{signal_text}</p>
                        {f'<p style="color: #B0B0B0;">Value: {value:.2f}</p>' if value else ''}
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No trading signals available. Need more historical data.")
        
        # Latest indicator values
        st.markdown("### 📈 Current Indicator Values")
        
        if not df.empty:
            latest = df.iloc[-1]
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**Moving Averages**")
                if 'SMA_20' in df.columns and not pd.isna(latest['SMA_20']):
                    st.write(f"SMA 20: ${latest['SMA_20']:,.2f}")
                if 'SMA_50' in df.columns and not pd.isna(latest['SMA_50']):
                    st.write(f"SMA 50: ${latest['SMA_50']:,.2f}")
            
            with col2:
                st.markdown("**Momentum**")
                if 'RSI' in df.columns and not pd.isna(latest['RSI']):
                    rsi_color = '#F44336' if latest['RSI'] > 70 else ('#4CAF50' if latest['RSI'] < 30 else '#FFA726')
                    st.markdown(f"RSI: <span style='color: {rsi_color}; font-weight: 600;'>{latest['RSI']:.2f}</span>", unsafe_allow_html=True)
            
            with col3:
                st.markdown("**Bollinger Bands**")
                if all(col in df.columns for col in ['BB_Upper', 'BB_Lower']) and not pd.isna(latest['BB_Upper']):
                    st.write(f"Upper: ${latest['BB_Upper']:,.2f}")
                    st.write(f"Lower: ${latest['BB_Lower']:,.2f}")
            
            # Add MACD values
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**MACD Indicator**")
                if 'MACD' in df.columns and not pd.isna(latest['MACD']):
                    macd_color = '#4CAF50' if latest['MACD'] > 0 else '#F44336'
                    st.markdown(f"MACD: <span style='color: {macd_color}; font-weight: 600;'>{latest['MACD']:.4f}</span>", unsafe_allow_html=True)
            
            with col2:
                st.markdown("**Signal Line**")
                if 'MACD_Signal' in df.columns and not pd.isna(latest['MACD_Signal']):
                    st.write(f"Signal: {latest['MACD_Signal']:.4f}")
            
            with col3:
                st.markdown("**Histogram**")
                if 'MACD_Histogram' in df.columns and not pd.isna(latest['MACD_Histogram']):
                    hist_color = '#4CAF50' if latest['MACD_Histogram'] > 0 else '#F44336'
                    st.markdown(f"Histogram: <span style='color: {hist_color}; font-weight: 600;'>{latest['MACD_Histogram']:.4f}</span>", unsafe_allow_html=True)
            
            # Volume Analysis
            st.markdown("---")
            st.markdown("### 📊 Volume Analysis")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**On-Balance Volume (OBV)**")
                if 'OBV' in df.columns and not pd.isna(latest['OBV']):
                    obv_trend = "Accumulation" if len(df) > 1 and latest['OBV'] > df['OBV'].iloc[-2] else "Distribution"
                    obv_color = '#4CAF50' if obv_trend == "Accumulation" else '#F44336'
                    st.markdown(f"Trend: <span style='color: {obv_color}; font-weight: 600;'>{obv_trend}</span>", unsafe_allow_html=True)
                    st.write(f"Value: {latest['OBV']:,.0f}")
            
            with col2:
                st.markdown("**VWAP**")
                if 'VWAP' in df.columns and not pd.isna(latest['VWAP']):
                    vwap_signal = "Above VWAP" if latest['price'] > latest['VWAP'] else "Below VWAP"
                    vwap_color = '#4CAF50' if latest['price'] > latest['VWAP'] else '#F44336'
                    st.markdown(f"Position: <span style='color: {vwap_color}; font-weight: 600;'>{vwap_signal}</span>", unsafe_allow_html=True)
                    st.write(f"VWAP: ${latest['VWAP']:,.2f}")
            
            with col3:
                st.markdown("**Volume Trend**")
                if 'volume' in df.columns and len(df) > 5:
                    avg_volume = df['volume'].tail(5).mean()
                    if avg_volume > 0:
                        vol_change = ((latest['volume'] - avg_volume) / avg_volume) * 100
                        vol_color = '#4CAF50' if vol_change > 0 else '#F44336'
                        st.markdown(f"vs 5-day avg: <span style='color: {vol_color}; font-weight: 600;'>{vol_change:+.1f}%</span>", unsafe_allow_html=True)
                    st.write(f"Current: ${latest['volume']/1e9:.2f}B" if latest['volume'] > 1e9 else f"${latest['volume']/1e6:.2f}M")

else:
    # Comparison View
    st.subheader("📊 Multi-Coin Comparison")
    
    # Fetch all data
    comparison_data = {}
    for coin_id in selected_coins:
        df = fetch_data(coin_id, timeframe)
        if not df.empty:
            comparison_data[coin_id] = df
    
    if not comparison_data:
        st.error("Failed to load comparison data.")
        st.stop()
    
    # Current prices comparison
    st.markdown("### 💰 Current Prices")
    cols = st.columns(len(selected_coins))
    
    for idx, coin_id in enumerate(selected_coins):
        with cols[idx]:
            coin_info = CryptoAPI.SUPPORTED_COINS[coin_id]
            price_data = current_prices.get(coin_id, {})
            current_price = price_data.get('usd', 0)
            change_24h = price_data.get('usd_24h_change', 0)
            
            st.metric(
                f"{coin_info['symbol']}",
                f"${current_price:,.2f}",
                f"{change_24h:.2f}%"
            )
    
    # Comparison charts
    st.markdown("### 📈 Price Comparison (Normalized)")
    
    fig_compare = go.Figure()
    
    for coin_id, df in comparison_data.items():
        coin_info = CryptoAPI.SUPPORTED_COINS[coin_id]
        # Normalize to 100 at start
        normalized = (df['price'] / df['price'].iloc[0]) * 100
        
        fig_compare.add_trace(
            go.Scatter(x=df.index, y=normalized, name=coin_info['symbol'],
                      mode='lines', line=dict(width=2))
        )
    
    fig_compare.update_layout(
        height=500,
        plot_bgcolor='#0D1421',
        paper_bgcolor='#0D1421',
        font=dict(color='white', family='Roboto Mono'),
        hovermode='x unified',
        yaxis=dict(title='Normalized Price (Base 100)', gridcolor='#2E3440'),
        xaxis=dict(gridcolor='#2E3440'),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig_compare, use_container_width=True)
    
    # Individual charts
    st.markdown("### 📉 Individual Price Charts")
    
    cols = st.columns(2)
    for idx, coin_id in enumerate(selected_coins):
        with cols[idx % 2]:
            coin_info = CryptoAPI.SUPPORTED_COINS[coin_id]
            df = comparison_data[coin_id]
            
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(x=df.index, y=df['price'], name=coin_info['symbol'],
                          line=dict(color='#1E88E5', width=2),
                          fill='tozeroy', fillcolor='rgba(30,136,229,0.1)')
            )
            
            fig.update_layout(
                title=f"{coin_info['name']} ({coin_info['symbol']})",
                height=300,
                plot_bgcolor='#0D1421',
                paper_bgcolor='#0D1421',
                font=dict(color='white', family='Roboto Mono'),
                yaxis=dict(title='Price (USD)', gridcolor='#2E3440'),
                xaxis=dict(gridcolor='#2E3440'),
                margin=dict(l=0, r=0, t=30, b=0)
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    # Performance comparison table
    st.markdown("### 📊 Performance Metrics")
    
    perf_data = []
    for coin_id in selected_coins:
        coin_info = CryptoAPI.SUPPORTED_COINS[coin_id]
        df = comparison_data[coin_id]
        price_data = current_prices.get(coin_id, {})
        
        if len(df) > 0:
            total_return = ((df['price'].iloc[-1] - df['price'].iloc[0]) / df['price'].iloc[0]) * 100
            volatility = df['price'].pct_change().std() * np.sqrt(len(df))
            
            perf_data.append({
                'Coin': f"{coin_info['symbol']} - {coin_info['name']}",
                'Current Price': f"${price_data.get('usd', 0):,.2f}",
                '24h Change': f"{price_data.get('usd_24h_change', 0):.2f}%",
                f'{timeframe}d Return': f"{total_return:+.2f}%",
                'Volatility': f"{volatility:.2f}",
                'Market Cap': f"${price_data.get('usd_market_cap', 0)/1e9:.2f}B"
            })
    
    perf_df = pd.DataFrame(perf_data)
    st.dataframe(perf_df, use_container_width=True, hide_index=True)

# Footer
st.markdown("---")
st.caption("📊 Data provided by CoinGecko API | ⚠️ Not financial advice. Do your own research.")
