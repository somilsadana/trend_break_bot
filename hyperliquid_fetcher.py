"""
HyperLiquid Data Fetcher Module
Handles all API interactions with HyperLiquid exchange
"""

import requests
import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import config


class HyperLiquidFetcher:
    """Fetches data from HyperLiquid API"""
    
    def __init__(self):
        self.api_url = config.HYPERLIQUID_API_URL
        self.retry_attempts = config.RETRY_ATTEMPTS
        self.retry_delay = config.RETRY_DELAY_SECONDS
    
    def _make_request(self, payload: Dict) -> Optional[Dict]:
        """
        Make a POST request to HyperLiquid API with retry logic
        
        Args:
            payload: JSON payload for the API request
            
        Returns:
            Response data or None if all retries fail
        """
        for attempt in range(self.retry_attempts):
            try:
                response = requests.post(
                    self.api_url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                print(f"API request failed (attempt {attempt + 1}/{self.retry_attempts}): {e}")
                if attempt < self.retry_attempts - 1:
                    time.sleep(self.retry_delay)
                else:
                    print(f"All retry attempts failed for payload: {payload}")
                    return None
    
    def get_all_markets(self) -> Optional[List[Dict]]:
        """
        Fetch all available markets with current prices and metadata
        
        Returns:
            List of market data dictionaries or None if request fails
        """
        payload = {"type": "metaAndAssetCtxs"}
        data = self._make_request(payload)
        
        if not data or len(data) < 2:
            print("Failed to fetch market data")
            return None
        
        # Extract universe (coin metadata) and asset contexts (price data)
        universe = data[0].get("universe", [])
        asset_ctxs = data[1] if len(data) > 1 else []
        
        # Combine metadata with current price data
        markets = []
        for i, coin_meta in enumerate(universe):
            # Skip delisted coins
            if coin_meta.get("isDelisted", False):
                continue
            
            market_info = {
                "symbol": coin_meta.get("name", ""),
                "max_leverage": coin_meta.get("maxLeverage", 0),
                "sz_decimals": coin_meta.get("szDecimals", 0),
            }
            
            # Add price data if available
            if i < len(asset_ctxs):
                ctx = asset_ctxs[i]
                market_info.update({
                    "current_price": float(ctx.get("markPx", 0)),
                    "oracle_price": float(ctx.get("oraclePx", 0)),
                    "prev_day_price": float(ctx.get("prevDayPx", 0)),
                    "open_interest": float(ctx.get("openInterest", 0)),
                    "day_volume_usd": float(ctx.get("dayNtlVlm", 0)),
                    "funding_rate": float(ctx.get("funding", 0)),
                })
            
            markets.append(market_info)
        
        return markets
    
    def get_candles(self, symbol: str, interval: str = "1h", lookback_hours: int = 24) -> Optional[List[Dict]]:
        """
        Fetch historical candle data for a symbol
        
        Args:
            symbol: Trading pair symbol (e.g., "BTC")
            interval: Candle interval (e.g., "1h", "4h", "1d")
            lookback_hours: How many hours of history to fetch
            
        Returns:
            List of candle data or None if request fails
        """
        # Calculate timestamp range
        end_time = int(datetime.now().timestamp() * 1000)
        start_time = int((datetime.now() - timedelta(hours=lookback_hours)).timestamp() * 1000)
        
        payload = {
            "type": "candleSnapshot",
            "req": {
                "coin": symbol,
                "interval": interval,
                "startTime": start_time,
                "endTime": end_time
            }
        }
        
        data = self._make_request(payload)
        
        if not data:
            return None
        
        # Parse candle data
        candles = []
        for candle in data:
            try:
                candles.append({
                    "timestamp": candle.get("t", 0),
                    "open": float(candle.get("o", 0)),
                    "high": float(candle.get("h", 0)),
                    "low": float(candle.get("l", 0)),
                    "close": float(candle.get("c", 0)),
                    "volume": float(candle.get("v", 0)),
                })
            except (ValueError, TypeError) as e:
                print(f"Error parsing candle data for {symbol}: {e}")
                continue
        
        return candles
    
    def calculate_price_change_24h(self, current_price: float, prev_day_price: float) -> float:
        """
        Calculate 24-hour price change percentage
        
        Args:
            current_price: Current market price
            prev_day_price: Price 24 hours ago
            
        Returns:
            Price change percentage (can be positive or negative)
        """
        if prev_day_price == 0:
            return 0.0
        
        change_percent = ((current_price - prev_day_price) / prev_day_price) * 100
        return round(change_percent, 2)
    
    def estimate_market_cap(self, symbol: str, current_price: float, open_interest: float) -> float:
        """
        Estimate market cap based on open interest and price
        
        Note: This is an approximation since HyperLiquid is a perpetuals exchange
        and doesn't provide spot market caps directly. We use open interest as a proxy.
        
        Args:
            symbol: Trading pair symbol
            current_price: Current market price
            open_interest: Open interest in the contract
            
        Returns:
            Estimated market cap in USD
        """
        # For perpetual contracts, we estimate based on open interest
        # This is a rough approximation
        estimated_market_cap = open_interest * current_price
        
        return estimated_market_cap


if __name__ == "__main__":
    # Test the fetcher
    print("Testing HyperLiquid Fetcher...")
    fetcher = HyperLiquidFetcher()
    
    print("\nFetching all markets...")
    markets = fetcher.get_all_markets()
    if markets:
        print(f"Found {len(markets)} markets")
        print(f"Sample market: {markets[0]}")
    else:
        print("Failed to fetch markets")
    
    print("\nFetching BTC candles...")
    candles = fetcher.get_candles("BTC", interval="1h", lookback_hours=24)
    if candles:
        print(f"Found {len(candles)} candles")
        print(f"Latest candle: {candles[-1]}")
    else:
        print("Failed to fetch candles")
