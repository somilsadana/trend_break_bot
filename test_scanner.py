"""
Test script to run a single scan without Discord
"""

import asyncio
from hyperliquid_fetcher import HyperLiquidFetcher
from coin_analyzer import CoinAnalyzer
from notifier import Notifier
import config

async def test_scan():
    """Run a single test scan"""
    print("="*60)
    print("🧪 Testing HyperLiquid Scanner")
    print("="*60)
    
    # Disable Discord for testing
    config.ENABLE_DISCORD = False
    config.ENABLE_CONSOLE = True
    config.SAVE_TO_FILE = True
    
    # Initialize components
    fetcher = HyperLiquidFetcher()
    analyzer = CoinAnalyzer()
    notifier = Notifier()
    
    # Fetch data
    print("\n📊 Fetching market data...")
    markets = fetcher.get_all_markets()
    
    if not markets:
        print("❌ Failed to fetch markets")
        return
    
    print(f"✅ Fetched {len(markets)} markets")
    
    # Analyze
    print(f"\n🔍 Analyzing markets (threshold: ±{config.PRICE_CHANGE_THRESHOLD}%)...")
    signals = analyzer.analyze_markets(markets)
    
    print(f"✅ Found {len(signals)} signals")
    
    # Generate stats
    stats = analyzer.get_summary_stats(signals)
    summary = analyzer.format_summary(stats)
    
    # Send notifications
    print("\n📤 Sending notifications...")
    await notifier.send_signals(signals, summary)
    
    print("\n✅ Test completed successfully!")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(test_scan())
