import requests
import pandas as pd
from datetime import datetime, timedelta
import time

class CryptoDataFetcher:
    """Fetch cryptocurrency data from CoinGecko API"""
    
    BASE_URL = "https://api.coingecko.com/api/v3"
    
    CRYPTO_IDS = {
        'Bitcoin': 'bitcoin',
        'Ethereum': 'ethereum',
        'Solana': 'solana',
        'BNB': 'binancecoin',
        'XRP': 'ripple',
        'Cardano': 'cardano',
        'Dogecoin': 'dogecoin',
        'Polygon': 'matic-network',
        'Chainlink': 'chainlink',
        'Litecoin': 'litecoin'
    }
    
    @staticmethod
    def get_current_prices(coin_ids):
        """Get current prices for multiple cryptocurrencies"""
        try:
            ids_str = ','.join([CryptoDataFetcher.CRYPTO_IDS.get(coin, coin) for coin in coin_ids])
            url = f"{CryptoDataFetcher.BASE_URL}/simple/price"
            params = {
                'ids': ids_str,
                'vs_currencies': 'usd',
                'include_24hr_change': 'true',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true'
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching current prices: {e}")
            return {}
    
    @staticmethod
    def get_historical_data(coin_name, days=30):
        """Get historical price data for a cryptocurrency"""
        try:
            coin_id = CryptoDataFetcher.CRYPTO_IDS.get(coin_name, coin_name.lower())
            url = f"{CryptoDataFetcher.BASE_URL}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': 'usd',
                'days': days,
                'interval': 'daily' if days > 1 else 'hourly'
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            df = pd.DataFrame(data['prices'], columns=['timestamp', 'price'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df['volume'] = [v[1] for v in data['total_volumes']]
            df = df.set_index('timestamp')
            
            return df
        except Exception as e:
            print(f"Error fetching historical data for {coin_name}: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def get_coin_details(coin_name):
        """Get detailed information about a cryptocurrency"""
        try:
            coin_id = CryptoDataFetcher.CRYPTO_IDS.get(coin_name, coin_name.lower())
            url = f"{CryptoDataFetcher.BASE_URL}/coins/{coin_id}"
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
            print(f"Error fetching coin details for {coin_name}: {e}")
            return {}
