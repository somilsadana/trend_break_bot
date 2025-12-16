# 🚀 Quick Start Guide (For Non-Developers)

This guide will get you running in **5 minutes** without needing to understand any code.

## Step 1: Install Python

### Windows
1. Download Python from [python.org](https://www.python.org/downloads/)
2. **IMPORTANT**: Check "Add Python to PATH" during installation
3. Click "Install Now"

### Mac
1. Open Terminal (Cmd+Space, type "terminal")
2. Install Homebrew: `/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`
3. Install Python: `brew install python`

### Linux
```bash
sudo apt update
sudo apt install python3 python3-pip
```

## Step 2: Download the Bot

### Option A: Download ZIP
1. Go to the GitHub repository
2. Click green "Code" button
3. Click "Download ZIP"
4. Extract the ZIP file to your Desktop

### Option B: Using Git
```bash
git clone https://github.com/somilsadana/trend_break_bot.git
cd trend_break_bot
```

## Step 3: Install Requirements

Open Terminal/Command Prompt in the bot folder:

### Windows
1. Open the folder where you extracted the bot
2. Type `cmd` in the address bar and press Enter
3. Type: `pip install -r requirements.txt`

### Mac/Linux
```bash
cd /path/to/trend_break_bot
pip3 install -r requirements.txt
```

## Step 4: Configure Settings

1. Open [`config.py`](config.py:1) with any text editor (Notepad, TextEdit, etc.)
2. Change these values:

```python
# For console-only mode (NO Discord needed)
ENABLE_DISCORD = False
ENABLE_CONSOLE = True
SAVE_TO_FILE = True

# How sensitive you want the scanner
PRICE_CHANGE_THRESHOLD = 10.0  # Lower = more signals, Higher = fewer signals

# Scan frequency
SCAN_INTERVAL_MINUTES = 60  # Every hour
```

3. Save the file

## Step 5: Run the Bot

### Windows
```cmd
python scanner_bot.py
```

### Mac/Linux
```bash
python3 scanner_bot.py
```

You should see:
```
============================================================
🚀 HyperLiquid Scanner Bot
============================================================
🔄 Starting scan...
📊 Fetching market data from HyperLiquid...
✅ Fetched data for 300+ markets
🔍 Analyzing markets...
```

## Step 6: Check Results

Results appear in 3 places:
1. **Console** - You see them immediately as they scroll by
2. **File** - Check [`scan_results.txt`](scan_results.txt:1) in the same folder
3. **Discord** - If you set up Discord (see below)

## Optional: Discord Setup

If you want Discord notifications:

### 1. Create a Discord Bot
1. Go to [discord.com/developers/applications](https://discord.com/developers/applications)
2. Click "New Application"
3. Give it a name like "HyperLiquid Scanner"
4. Go to "Bot" tab → Click "Add Bot"
5. Under "Bot Token", click "Reset Token" and copy it
6. Enable "Message Content Intent" under "Privileged Gateway Intents"

### 2. Invite Bot to Your Server
1. Go to "OAuth2" → "URL Generator"
2. Check these boxes:
   - Scopes: `bot`
   - Bot Permissions: `Send Messages`, `Embed Links`
3. Copy the URL at the bottom
4. Open the URL in your browser
5. Select your Discord server
6. Click "Authorize"

### 3. Get Channel ID
1. Open Discord
2. Go to User Settings → Advanced → Enable "Developer Mode"
3. Right-click the channel where you want alerts
4. Click "Copy ID"

### 4. Update config.py
```python
DISCORD_TOKEN = "paste_your_token_here"
DISCORD_CHANNEL_ID = 123456789012345678  # paste your channel ID
ENABLE_DISCORD = True
```

### 5. Restart the Bot
```bash
python scanner_bot.py
```

## Common Issues

### "Python not found"
- Windows: Reinstall Python and check "Add to PATH"
- Mac/Linux: Use `python3` instead of `python`

### "No module named discord"
```bash
pip install discord.py requests
```

### "No signals found"
This is normal! It means no coins are moving ±10% right now. Try:
- Lowering [`PRICE_CHANGE_THRESHOLD`](config.py:17) to 5.0
- Waiting for more volatile market conditions
- Checking [`scan_results.txt`](scan_results.txt:1) to see the scan ran

### Bot stops after one scan
This is normal if you only want one scan. For continuous scanning, just leave it running.

Press `Ctrl+C` to stop the bot anytime.

## What's Next?

- **Customize**: Edit [`config.py`](config.py:1) to match your trading style
- **Automate**: Set it to run 24/7 on a VPS or Raspberry Pi
- **Analyze**: Check [`scan_results.txt`](scan_results.txt:1) for patterns over time

## Support

- Read the full [README.md](README.md:1) for detailed docs
- Check GitHub Issues for common problems
- Each module can be tested individually (see README)

---

**You're all set! The bot will now monitor HyperLiquid and alert you to big price moves. Happy trading! 🚀**
