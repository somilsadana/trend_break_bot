# 🚀 HyperLiquid Scanner Bot

A fully automated cryptocurrency scanner that monitors the HyperLiquid decentralized perpetual exchange for significant price movements (pumps and dumps) within specific market cap ranges.

## 📋 What This Bot Does

This bot automatically:
1. **Scans** all coins on HyperLiquid exchange every hour (configurable)
2. **Filters** coins that have moved ±10% or more in the last 24 hours
3. **Checks** if the coin's market cap is between $50M - $250M (configurable)
4. **Notifies** you via Discord, console output, and/or text file

## ✨ Key Features

- ✅ **Modular Architecture** - Each component works independently
- ✅ **No API Key Required** - HyperLiquid API is public
- ✅ **Multiple Notification Channels** - Discord, console, and file output
- ✅ **Fully Configurable** - Customize thresholds, intervals, and filters
- ✅ **Automatic Scheduling** - Runs continuously in the background
- ✅ **Error Handling** - Robust retry logic and error notifications
- ✅ **Beginner Friendly** - Simple setup with clear instructions

## 🏗️ Architecture

The bot is split into **4 independent modules** that work together:

```
┌─────────────────────────────────────────────────────────┐
│                    scanner_bot.py                       │
│                   (Main Orchestrator)                   │
└─────────────┬───────────────────────────────────────────┘
              │
    ┌─────────┴─────────┬──────────────┬──────────────┐
    │                   │              │              │
┌───▼────────┐  ┌──────▼──────┐  ┌───▼──────┐  ┌────▼─────┐
│hyperliquid_│  │coin_analyzer│  │ notifier │  │  config  │
│fetcher.py  │  │    .py      │  │   .py    │  │   .py    │
└────────────┘  └─────────────┘  └──────────┘  └──────────┘
  (Step 1)         (Step 2)        (Step 3)     (Settings)
```

### Module Breakdown

1. **`hyperliquid_fetcher.py`** - Fetches data from HyperLiquid API
2. **`coin_analyzer.py`** - Analyzes and filters coins based on criteria
3. **`notifier.py`** - Sends alerts via Discord/console/file
4. **`scanner_bot.py`** - Orchestrates everything and schedules scans
5. **`config.py`** - All configuration settings in one place

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- Internet connection

### Step 1: Clone or Download

If you have git:
```bash
git clone https://github.com/somilsadana/trend_break_bot.git
cd trend_break_bot
```

Or download and extract the ZIP file.

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `discord.py` - For Discord bot functionality
- `requests` - For API calls

### Step 3: Configure the Bot

Open [`config.py`](config.py:1) and customize these settings:

```python
# Discord Configuration (REQUIRED if you want Discord notifications)
DISCORD_TOKEN = "YOUR_DISCORD_BOT_TOKEN"  # Get from Discord Developer Portal
DISCORD_CHANNEL_ID = 0  # Your Discord channel ID (right-click channel > Copy ID)

# Scanner Configuration
PRICE_CHANGE_THRESHOLD = 10.0  # Minimum % change (e.g., 10 = ±10%)
MIN_MARKET_CAP_USD = 50_000_000  # $50M minimum
MAX_MARKET_CAP_USD = 250_000_000  # $250M maximum
SCAN_INTERVAL_MINUTES = 60  # Run every 60 minutes

# Notification Settings
ENABLE_DISCORD = True  # Set False if you don't want Discord
ENABLE_CONSOLE = True  # Set False to disable console output
SAVE_TO_FILE = True  # Set False to disable file output
```

## 🤖 Setting Up Discord Bot (Optional)

If you want Discord notifications:

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to "Bot" section and click "Add Bot"
4. Copy the bot token and paste it in [`config.py`](config.py:6)
5. Under "Privileged Gateway Intents", enable "Message Content Intent"
6. Go to "OAuth2" > "URL Generator"
7. Select scopes: `bot`
8. Select permissions: `Send Messages`, `Embed Links`
9. Copy the generated URL and open it to invite the bot to your server
10. Right-click your Discord channel > "Copy ID" and paste it in [`config.py`](config.py:7)

**Note:** You need "Developer Mode" enabled in Discord Settings > Advanced > Developer Mode

## 🚀 Running the Bot

### Normal Mode (Continuous Running)

```bash
python scanner_bot.py
```

The bot will:
- Start immediately
- Run a scan right away
- Continue scanning every hour (or your configured interval)
- Keep running until you stop it (Ctrl+C)

### Console-Only Mode (No Discord)

If you don't want to set up Discord, you can run in console-only mode:

1. In [`config.py`](config.py:23), set `ENABLE_DISCORD = False`
2. Run: `python scanner_bot.py`

Results will be printed to console and saved to [`scan_results.txt`](scan_results.txt:1)

### Testing Individual Modules

Test the fetcher:
```bash
python hyperliquid_fetcher.py
```

Test the analyzer:
```bash
python coin_analyzer.py
```

## 📊 Understanding the Output

### Console Output Example

```
============================================================
🔍 HyperLiquid Scan Results - 2024-12-16 06:50:00 UTC
============================================================

📊 Scan Summary
Total Signals: 3
Pumps (↗️): 2
Dumps (↘️): 1
Avg Change: +8.33%

Biggest Pump: XYZ (+15.50%)
Biggest Dump: ABC (-12.30%)

============================================================
Detected Signals:
============================================================

[1] 📈 XYZ
  Price: $0.123456
  24h Change: +15.50%
  Market Cap: $75,000,000
  24h Volume: $5,000,000
  Signal: PUMP

[2] 📈 DEF
  Price: $1.234567
  24h Change: +11.20%
  Market Cap: $100,000,000
  24h Volume: $8,000,000
  Signal: PUMP

[3] 📉 ABC
  Price: $0.056789
  24h Change: -12.30%
  Market Cap: $60,000,000
  24h Volume: $3,000,000
  Signal: DUMP
```

## ⚙️ Configuration Options

### Price Thresholds

```python
PRICE_CHANGE_THRESHOLD = 10.0  # Find coins with ±10% or more movement
```

Want more aggressive signals? Lower it to 5.0
Want only huge moves? Increase to 20.0

### Market Cap Range

```python
MIN_MARKET_CAP_USD = 50_000_000    # $50M
MAX_MARKET_CAP_USD = 250_000_000   # $250M
```

These filter out:
- Micro-caps (too risky/low liquidity)
- Large caps (less volatile)

### Scan Frequency

```python
SCAN_INTERVAL_MINUTES = 60  # Every hour
```

Options:
- 15 = Every 15 minutes (very frequent)
- 60 = Every hour (balanced)
- 240 = Every 4 hours (conservative)

## 📁 Project Structure

```
trend_break_bot/
├── scanner_bot.py           # Main bot (run this)
├── hyperliquid_fetcher.py   # API data fetcher
├── coin_analyzer.py         # Signal analyzer
├── notifier.py              # Notification handler
├── config.py                # Configuration file
├── requirements.txt         # Python dependencies
├── README.md                # This file
└── scan_results.txt         # Output file (created automatically)
```

## 🔧 Troubleshooting

### "Failed to fetch market data"
- Check your internet connection
- HyperLiquid API might be down (wait and retry)

### "Discord channel not found"
- Make sure you copied the channel ID correctly
- Enable Developer Mode in Discord
- Ensure the bot is in your server

### "No signals found"
- This is normal! It means no coins met your criteria
- Try lowering [`PRICE_CHANGE_THRESHOLD`](config.py:17)
- Check if your market cap range is too restrictive

### Import Errors
```bash
pip install -r requirements.txt --upgrade
```

## 🎯 Use Cases

### Day Trader
```python
PRICE_CHANGE_THRESHOLD = 5.0
SCAN_INTERVAL_MINUTES = 15
MIN_MARKET_CAP_USD = 10_000_000
MAX_MARKET_CAP_USD = 100_000_000
```

### Swing Trader
```python
PRICE_CHANGE_THRESHOLD = 15.0
SCAN_INTERVAL_MINUTES = 240
MIN_MARKET_CAP_USD = 50_000_000
MAX_MARKET_CAP_USD = 500_000_000
```

### Research/Analysis
```python
ENABLE_DISCORD = False
ENABLE_CONSOLE = True
SAVE_TO_FILE = True
SCAN_INTERVAL_MINUTES = 60
```

## 🔐 Important Notes

### Market Cap Calculation
HyperLiquid is a **perpetuals exchange**, not a spot exchange. We estimate market cap using:
```
Market Cap = Open Interest × Current Price
```

This is an approximation. For exact market caps, cross-reference with CoinGecko or CoinMarketCap.

### Rate Limits
HyperLiquid's public API has no strict rate limits, but don't set [`SCAN_INTERVAL_MINUTES`](config.py:18) too low (<15 minutes) to be respectful.

### Data Accuracy
- Prices are real-time from HyperLiquid
- 24h change is calculated from HyperLiquid's `prevDayPx` field
- Always verify signals before trading

## 🆘 Need Help?

### For Non-Developers

1. **Error messages**: Copy the full error and search it online
2. **Discord setup**: Follow the "Setting Up Discord Bot" section step-by-step
3. **Configuration**: Only edit [`config.py`](config.py:1), don't touch other files
4. **Testing**: Run `python scanner_bot.py` and check the console output

### For Developers

- All modules can be imported and used independently
- Check docstrings in each file for API documentation
- Run individual module files for testing
- Extend [`CoinAnalyzer`](coin_analyzer.py:23) class for custom filters

## 📈 Roadmap / Future Features

- [ ] Add Telegram notifications
- [ ] Include technical indicators (RSI, MACD)
- [ ] Web dashboard for visualization
- [ ] Database storage for historical tracking
- [ ] Multi-exchange support
- [ ] ML-based signal scoring

## 📄 License

MIT License - Feel free to use and modify

## 🙏 Credits

- HyperLiquid for providing public API
- Discord.py community
- You for using this bot!

---

**⚠️ Disclaimer**: This bot is for informational purposes only. Not financial advice. Always DYOR (Do Your Own Research) before trading.

**Made with ❤️ by the Trend Break Bot Team**
