"""
Coin Analyzer Module
Filters and analyzes coins based on specified criteria
"""

from typing import List, Dict
from dataclasses import dataclass
import config


@dataclass
class CoinSignal:
    """Represents a coin that meets the filtering criteria"""
    symbol: str
    current_price: float
    price_change_24h: float
    prev_day_price: float
    market_cap_usd: float
    volume_24h_usd: float
    open_interest: float
    signal_type: str  # "PUMP" or "DUMP"
    
    def __str__(self):
        direction = "📈" if self.signal_type == "PUMP" else "📉"
        return (
            f"{direction} {self.symbol}\n"
            f"  Price: ${self.current_price:,.6f}\n"
            f"  24h Change: {self.price_change_24h:+.2f}%\n"
            f"  Market Cap: ${self.market_cap_usd:,.0f}\n"
            f"  24h Volume: ${self.volume_24h_usd:,.0f}\n"
            f"  Signal: {self.signal_type}"
        )


class CoinAnalyzer:
    """Analyzes coins and filters based on criteria"""
    
    def __init__(self):
        self.price_threshold = config.PRICE_CHANGE_THRESHOLD
        self.min_market_cap = config.MIN_MARKET_CAP_USD
        self.max_market_cap = config.MAX_MARKET_CAP_USD
    
    def analyze_markets(self, markets: List[Dict]) -> List[CoinSignal]:
        """
        Analyze all markets and return coins that meet the criteria
        
        Args:
            markets: List of market data from HyperLiquid
            
        Returns:
            List of CoinSignal objects for coins that meet criteria
        """
        signals = []
        
        for market in markets:
            signal = self._analyze_single_market(market)
            if signal:
                signals.append(signal)
        
        # Sort by absolute price change (largest moves first)
        signals.sort(key=lambda x: abs(x.price_change_24h), reverse=True)
        
        return signals
    
    def _analyze_single_market(self, market: Dict) -> CoinSignal:
        """
        Analyze a single market and determine if it meets criteria
        
        Args:
            market: Market data dictionary
            
        Returns:
            CoinSignal if criteria is met, None otherwise
        """
        symbol = market.get("symbol", "")
        current_price = market.get("current_price", 0)
        prev_day_price = market.get("prev_day_price", 0)
        open_interest = market.get("open_interest", 0)
        volume_24h = market.get("day_volume_usd", 0)
        
        # Skip if no price data
        if current_price == 0 or prev_day_price == 0:
            return None
        
        # Calculate price change
        price_change = ((current_price - prev_day_price) / prev_day_price) * 100
        
        # Check if price change meets threshold (pump or dump)
        if abs(price_change) < self.price_threshold:
            return None
        
        # Estimate market cap
        # For perpetual contracts, we use open_interest * price as proxy
        market_cap = open_interest * current_price
        
        # Check if market cap is within range
        if market_cap < self.min_market_cap or market_cap > self.max_market_cap:
            return None
        
        # Determine signal type
        signal_type = "PUMP" if price_change > 0 else "DUMP"
        
        return CoinSignal(
            symbol=symbol,
            current_price=current_price,
            price_change_24h=round(price_change, 2),
            prev_day_price=prev_day_price,
            market_cap_usd=market_cap,
            volume_24h_usd=volume_24h,
            open_interest=open_interest,
            signal_type=signal_type
        )
    
    def filter_by_price_change(self, signals: List[CoinSignal], min_change: float) -> List[CoinSignal]:
        """
        Further filter signals by minimum price change
        
        Args:
            signals: List of CoinSignal objects
            min_change: Minimum absolute price change percentage
            
        Returns:
            Filtered list of signals
        """
        return [s for s in signals if abs(s.price_change_24h) >= min_change]
    
    def filter_by_signal_type(self, signals: List[CoinSignal], signal_type: str) -> List[CoinSignal]:
        """
        Filter signals by type (PUMP or DUMP)
        
        Args:
            signals: List of CoinSignal objects
            signal_type: "PUMP" or "DUMP"
            
        Returns:
            Filtered list of signals
        """
        return [s for s in signals if s.signal_type == signal_type]
    
    def get_summary_stats(self, signals: List[CoinSignal]) -> Dict:
        """
        Generate summary statistics for the signals
        
        Args:
            signals: List of CoinSignal objects
            
        Returns:
            Dictionary with summary statistics
        """
        if not signals:
            return {
                "total_signals": 0,
                "pumps": 0,
                "dumps": 0,
                "avg_price_change": 0,
                "max_pump": None,
                "max_dump": None
            }
        
        pumps = [s for s in signals if s.signal_type == "PUMP"]
        dumps = [s for s in signals if s.signal_type == "DUMP"]
        
        avg_change = sum(s.price_change_24h for s in signals) / len(signals)
        
        max_pump = max(pumps, key=lambda x: x.price_change_24h) if pumps else None
        max_dump = min(dumps, key=lambda x: x.price_change_24h) if dumps else None
        
        return {
            "total_signals": len(signals),
            "pumps": len(pumps),
            "dumps": len(dumps),
            "avg_price_change": round(avg_change, 2),
            "max_pump": max_pump,
            "max_dump": max_dump
        }
    
    def format_summary(self, stats: Dict) -> str:
        """
        Format summary statistics as a readable string
        
        Args:
            stats: Dictionary from get_summary_stats()
            
        Returns:
            Formatted summary string
        """
        summary = []
        summary.append(f"📊 Scan Summary")
        summary.append(f"Total Signals: {stats['total_signals']}")
        summary.append(f"Pumps (↗️): {stats['pumps']}")
        summary.append(f"Dumps (↘️): {stats['dumps']}")
        summary.append(f"Avg Change: {stats['avg_price_change']:+.2f}%")
        
        if stats['max_pump']:
            p = stats['max_pump']
            summary.append(f"\nBiggest Pump: {p.symbol} ({p.price_change_24h:+.2f}%)")
        
        if stats['max_dump']:
            d = stats['max_dump']
            summary.append(f"Biggest Dump: {d.symbol} ({d.price_change_24h:+.2f}%)")
        
        return "\n".join(summary)


if __name__ == "__main__":
    # Test the analyzer with sample data
    print("Testing Coin Analyzer...")
    
    sample_markets = [
        {
            "symbol": "TEST1",
            "current_price": 1.1,
            "prev_day_price": 1.0,
            "open_interest": 60000000,
            "day_volume_usd": 1000000
        },
        {
            "symbol": "TEST2",
            "current_price": 0.9,
            "prev_day_price": 1.0,
            "open_interest": 70000000,
            "day_volume_usd": 2000000
        }
    ]
    
    analyzer = CoinAnalyzer()
    signals = analyzer.analyze_markets(sample_markets)
    
    print(f"\nFound {len(signals)} signals:")
    for signal in signals:
        print(f"\n{signal}")
    
    stats = analyzer.get_summary_stats(signals)
    print(f"\n{analyzer.format_summary(stats)}")
