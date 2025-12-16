"""
HyperLiquid Scanner Bot - Main Orchestrator
Coordinates all components and runs scheduled scans
"""

import discord
from discord.ext import tasks
import asyncio
from datetime import datetime
import config
from hyperliquid_fetcher import HyperLiquidFetcher
from coin_analyzer import CoinAnalyzer
from notifier import Notifier


class HyperLiquidScannerBot:
    """Main bot that orchestrates the scanning process"""
    
    def __init__(self):
        self.fetcher = HyperLiquidFetcher()
        self.analyzer = CoinAnalyzer()
        self.notifier = Notifier()
        
        # Discord bot setup
        intents = discord.Intents.default()
        self.bot = discord.Client(intents=intents)
        
        # Setup event handlers
        @self.bot.event
        async def on_ready():
            print(f"✅ Discord bot logged in as {self.bot.user}")
            print(f"🔧 Configuration:")
            print(f"   - Price threshold: ±{config.PRICE_CHANGE_THRESHOLD}%")
            print(f"   - Market cap range: ${config.MIN_MARKET_CAP_USD:,.0f} - ${config.MAX_MARKET_CAP_USD:,.0f}")
            print(f"   - Scan interval: {config.SCAN_INTERVAL_MINUTES} minutes")
            print(f"   - Timeframe: {config.TIMEFRAME_HOURS} hours")
            
            # Set notifier's discord channel
            self.notifier.discord_client = self.bot
            self.notifier.discord_channel = self.bot.get_channel(config.DISCORD_CHANNEL_ID)
            
            if not self.notifier.discord_channel and config.ENABLE_DISCORD:
                print(f"⚠️ Warning: Discord channel {config.DISCORD_CHANNEL_ID} not found!")
                print(f"   Discord notifications will be disabled.")
                self.notifier.enable_discord = False
            
            # Start the scanning task
            self.scan_task.start()
            print(f"\n🚀 Scanner started! Running every {config.SCAN_INTERVAL_MINUTES} minutes...\n")
    
    @tasks.loop(minutes=config.SCAN_INTERVAL_MINUTES)
    async def scan_task(self):
        """Main scanning task that runs on schedule"""
        try:
            await self.run_scan()
        except Exception as e:
            error_msg = f"Scan failed: {str(e)}"
            print(f"❌ {error_msg}")
            await self.notifier.send_error(error_msg)
    
    async def run_scan(self):
        """
        Execute a complete scan cycle:
        1. Fetch market data
        2. Analyze and filter
        3. Send notifications
        """
        print(f"\n{'='*60}")
        print(f"🔄 Starting scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        print(f"{'='*60}")
        
        # Step 1: Fetch market data
        print("📊 Fetching market data from HyperLiquid...")
        markets = self.fetcher.get_all_markets()
        
        if not markets:
            error_msg = "Failed to fetch market data from HyperLiquid API"
            print(f"❌ {error_msg}")
            await self.notifier.send_error(error_msg)
            return
        
        print(f"✅ Fetched data for {len(markets)} markets")
        
        # Step 2: Analyze markets
        print(f"🔍 Analyzing markets (looking for ±{config.PRICE_CHANGE_THRESHOLD}% moves)...")
        signals = self.analyzer.analyze_markets(markets)
        
        print(f"✅ Found {len(signals)} signals matching criteria")
        
        # Step 3: Generate summary statistics
        stats = self.analyzer.get_summary_stats(signals)
        summary = self.analyzer.format_summary(stats)
        
        # Step 4: Send notifications
        print("📤 Sending notifications...")
        await self.notifier.send_signals(signals, summary)
        
        print(f"✅ Scan completed successfully")
        print(f"{'='*60}\n")
    
    async def run_single_scan_and_exit(self):
        """Run a single scan and exit (for testing)"""
        await self.run_scan()
    
    def start(self):
        """Start the bot"""
        try:
            if config.ENABLE_DISCORD and config.DISCORD_TOKEN != "YOUR_DISCORD_BOT_TOKEN":
                print("🤖 Starting Discord bot...")
                self.bot.run(config.DISCORD_TOKEN)
            else:
                print("⚠️ Discord is disabled or token not configured")
                print("Running in console-only mode...")
                asyncio.run(self._run_without_discord())
        except KeyboardInterrupt:
            print("\n👋 Bot stopped by user")
        except Exception as e:
            print(f"❌ Fatal error: {e}")
    
    async def _run_without_discord(self):
        """Run the bot without Discord (console/file output only)"""
        self.notifier.enable_discord = False
        
        print(f"🔧 Configuration:")
        print(f"   - Price threshold: ±{config.PRICE_CHANGE_THRESHOLD}%")
        print(f"   - Market cap range: ${config.MIN_MARKET_CAP_USD:,.0f} - ${config.MAX_MARKET_CAP_USD:,.0f}")
        print(f"   - Scan interval: {config.SCAN_INTERVAL_MINUTES} minutes")
        print(f"   - Timeframe: {config.TIMEFRAME_HOURS} hours")
        print(f"\n🚀 Scanner started! Running every {config.SCAN_INTERVAL_MINUTES} minutes...\n")
        
        # Run initial scan
        await self.run_scan()
        
        # Continue scanning on schedule
        while True:
            await asyncio.sleep(config.SCAN_INTERVAL_MINUTES * 60)
            await self.run_scan()


def main():
    """Main entry point"""
    print("="*60)
    print("🚀 HyperLiquid Scanner Bot")
    print("="*60)
    print(f"Version: 1.0.0")
    print(f"Author: Trend Break Bot")
    print("="*60)
    
    bot = HyperLiquidScannerBot()
    bot.start()


if __name__ == "__main__":
    main()
