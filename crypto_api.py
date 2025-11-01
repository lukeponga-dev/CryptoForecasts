import requests
import pandas as pd
from datetime import datetime, timedelta
import time

class CryptoAPI:
    """Fetch cryptocurrency data from CoinGecko API"""
    
    BASE_URL = "https://api.coingecko.com/api/v3"
    
    SUPPORTED_COINS = {
        'bitcoin': {'symbol': 'BTC', 'name': 'Bitcoin'},
        'ethereum': {'symbol': 'ETH', 'name': 'Ethereum'},
        'solana': {'symbol': 'SOL', 'name': 'Solana'},
        'binancecoin': {'symbol': 'BNB', 'name': 'BNB'},
        'ripple': {'symbol': 'XRP', 'name': 'XRP'},
        'cardano': {'symbol': 'ADA', 'name': 'Cardano'},
        'dogecoin': {'symbol': 'DOGE', 'name': 'Dogecoin'},
        'polkadot': {'symbol': 'DOT', 'name': 'Polkadot'},
        'avalanche-2': {'symbol': 'AVAX', 'name': 'Avalanche'},
        'chainlink': {'symbol': 'LINK', 'name': 'Chainlink'}
    }
    
    @staticmethod
    def get_current_price(coin_ids):
        """Get current prices for multiple coins"""
        try:
            url = f"{CryptoAPI.BASE_URL}/simple/price"
            params = {
                'ids': ','.join(coin_ids),
                'vs_currencies': 'usd',
                'include_24hr_change': 'true',
                'include_24hr_vol': 'true',
                'include_market_cap': 'true'
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching current prices: {e}")
            return {}
    
    @staticmethod
    def get_historical_data(coin_id, days=30):
        """Get historical market data"""
        try:
            url = f"{CryptoAPI.BASE_URL}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': days,
                'interval': 'daily' if days > 1 else 'hourly'
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            # Convert to DataFrame
            prices = data.get('prices', [])
            volumes = data.get('total_volumes', [])
            market_caps = data.get('market_caps', [])
            
            df = pd.DataFrame({
                'timestamp': [p[0] for p in prices],
                'price': [p[1] for p in prices],
                'volume': [v[1] for v in volumes] if volumes else [0] * len(prices),
                'market_cap': [m[1] for m in market_caps] if market_caps else [0] * len(prices)
            })
            
            df['date'] = pd.to_datetime(df['timestamp'], unit='ms')
            df = df.set_index('date')
            
            return df
        except Exception as e:
            print(f"Error fetching historical data for {coin_id}: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def get_coin_info(coin_id):
        """Get detailed coin information"""
        try:
            url = f"{CryptoAPI.BASE_URL}/coins/{coin_id}"
            params = {
                'localization': 'false',
                'tickers': 'false',
                'community_data': 'false',
                'developer_data': 'false'
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching coin info: {e}")
            return {}
