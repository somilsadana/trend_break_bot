"""
Notification Module
Handles sending alerts via Discord, console, and file output
"""

from typing import List
from datetime import datetime
import config
from coin_analyzer import CoinSignal

# Try to import discord, but make it optional
try:
    import discord
    from discord.ext import commands
    DISCORD_AVAILABLE = True
except ImportError:
    DISCORD_AVAILABLE = False
    print("⚠️ Discord.py not available. Discord notifications will be disabled.")


class Notifier:
    """Handles notifications through various channels"""
    
    def __init__(self):
        self.enable_discord = config.ENABLE_DISCORD and DISCORD_AVAILABLE
        self.enable_console = config.ENABLE_CONSOLE
        self.save_to_file = config.SAVE_TO_FILE
        self.output_file = config.OUTPUT_FILE
        self.discord_client = None
        self.discord_channel = None
        
        if config.ENABLE_DISCORD and not DISCORD_AVAILABLE:
            print("⚠️ Discord is enabled in config but discord.py is not available.")
            print("   Install with: pip install discord.py")
            print("   Discord notifications will be disabled.")
    
    async def initialize_discord(self):
        """Initialize Discord bot connection"""
        if not self.enable_discord:
            return
        
        try:
            intents = discord.Intents.default()
            self.discord_client = discord.Client(intents=intents)
            
            @self.discord_client.event
            async def on_ready():
                print(f"✅ Discord bot logged in as {self.discord_client.user}")
                self.discord_channel = self.discord_client.get_channel(config.DISCORD_CHANNEL_ID)
                if not self.discord_channel:
                    print(f"⚠️ Warning: Could not find Discord channel with ID {config.DISCORD_CHANNEL_ID}")
            
            # Don't start the bot here, it will be started by the main bot
        except Exception as e:
            print(f"Failed to initialize Discord: {e}")
            self.enable_discord = False
    
    async def send_signals(self, signals: List[CoinSignal], summary: str):
        """
        Send signals through all enabled notification channels
        
        Args:
            signals: List of CoinSignal objects to notify about
            summary: Summary statistics string
        """
        if not signals:
            await self._send_no_signals_message()
            return
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
        
        # Send to console
        if self.enable_console:
            self._send_to_console(signals, summary, timestamp)
        
        # Send to Discord
        if self.enable_discord and self.discord_channel:
            await self._send_to_discord(signals, summary, timestamp)
        
        # Save to file
        if self.save_to_file:
            self._save_to_file(signals, summary, timestamp)
    
    def _send_to_console(self, signals: List[CoinSignal], summary: str, timestamp: str):
        """Print signals to console"""
        print(f"\n{'='*60}")
        print(f"🔍 HyperLiquid Scan Results - {timestamp}")
        print(f"{'='*60}")
        print(f"\n{summary}\n")
        
        if signals:
            print(f"{'='*60}")
            print("Detected Signals:")
            print(f"{'='*60}")
            for i, signal in enumerate(signals, 1):
                print(f"\n[{i}] {signal}")
        
        print(f"\n{'='*60}\n")
    
    async def _send_to_discord(self, signals: List[CoinSignal], summary: str, timestamp: str):
        """Send signals to Discord channel"""
        try:
            # Send summary first
            embed = discord.Embed(
                title="🔍 HyperLiquid Scan Results",
                description=summary,
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )
            embed.set_footer(text="HyperLiquid Scanner Bot")
            await self.discord_channel.send(embed=embed)
            
            # Send individual signals (limit to avoid spam)
            max_signals_to_send = min(len(signals), 10)
            
            for signal in signals[:max_signals_to_send]:
                color = discord.Color.green() if signal.signal_type == "PUMP" else discord.Color.red()
                emoji = "📈" if signal.signal_type == "PUMP" else "📉"
                
                embed = discord.Embed(
                    title=f"{emoji} {signal.symbol} - {signal.signal_type}",
                    color=color
                )
                embed.add_field(
                    name="Price",
                    value=f"${signal.current_price:,.6f}",
                    inline=True
                )
                embed.add_field(
                    name="24h Change",
                    value=f"{signal.price_change_24h:+.2f}%",
                    inline=True
                )
                embed.add_field(
                    name="Market Cap",
                    value=f"${signal.market_cap_usd:,.0f}",
                    inline=True
                )
                embed.add_field(
                    name="24h Volume",
                    value=f"${signal.volume_24h_usd:,.0f}",
                    inline=True
                )
                embed.add_field(
                    name="Open Interest",
                    value=f"{signal.open_interest:,.0f}",
                    inline=True
                )
                
                await self.discord_channel.send(embed=embed)
            
            # If there are more signals, mention it
            if len(signals) > max_signals_to_send:
                remaining = len(signals) - max_signals_to_send
                await self.discord_channel.send(
                    f"_...and {remaining} more signal(s). Check the log file for full details._"
                )
                
        except Exception as e:
            print(f"Failed to send Discord message: {e}")
    
    def _save_to_file(self, signals: List[CoinSignal], summary: str, timestamp: str):
        """Save signals to a text file"""
        try:
            with open(self.output_file, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*60}\n")
                f.write(f"Scan Time: {timestamp}\n")
                f.write(f"{'='*60}\n\n")
                f.write(f"{summary}\n\n")
                
                if signals:
                    f.write(f"{'='*60}\n")
                    f.write("Detected Signals:\n")
                    f.write(f"{'='*60}\n")
                    for i, signal in enumerate(signals, 1):
                        f.write(f"\n[{i}] {signal}\n")
                
                f.write(f"\n{'='*60}\n\n")
            
            print(f"✅ Results saved to {self.output_file}")
        except Exception as e:
            print(f"Failed to save to file: {e}")
    
    async def _send_no_signals_message(self):
        """Send a message when no signals are found"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
        message = f"⏳ No signals found at {timestamp}"
        
        if self.enable_console:
            print(f"\n{message}\n")
        
        if self.enable_discord and self.discord_channel:
            try:
                await self.discord_channel.send(message)
            except Exception as e:
                print(f"Failed to send Discord message: {e}")
        
        if self.save_to_file:
            try:
                with open(self.output_file, 'a', encoding='utf-8') as f:
                    f.write(f"\n{message}\n")
            except Exception as e:
                print(f"Failed to save to file: {e}")
    
    async def send_error(self, error_message: str):
        """Send an error message through notification channels"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
        message = f"❌ Error at {timestamp}: {error_message}"
        
        if self.enable_console:
            print(f"\n{message}\n")
        
        if self.enable_discord and self.discord_channel:
            try:
                await self.discord_channel.send(message)
            except Exception as e:
                print(f"Failed to send Discord error message: {e}")


if __name__ == "__main__":
    print("Notifier module - run via main bot")
