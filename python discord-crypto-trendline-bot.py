import discord
from discord.ext import tasks
import config
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import io
import datetime as dt
import requests

# -----------------------------
# Discord Bot Setup
# -----------------------------
intents = discord.Intents.default()
bot = discord.Client(intents=intents)

# -----------------------------
# Binance Klines Fetcher
# -----------------------------
def fetch_klines(symbol, interval, limit=200):
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    response = requests.get(url, params=params)
    data = response.json()

    if not isinstance(data, list):
        return pd.DataFrame()

    df = pd.DataFrame(data, columns=[
        "timestamp","open","high","low","close","volume",
        "close_time","qav","num_trades","taker_base_vol","taker_quote_vol","ignore"
    ])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df["close"] = df["close"].astype(float)
    return df[["timestamp", "close"]]

# -----------------------------
# RSI Calculation
# -----------------------------
def compute_rsi(prices, period=14):
    delta = prices.diff()
    gain = np.where(delta > 0, delta, 0)
    loss = np.where(delta < 0, -delta, 0)
    avg_gain = pd.Series(gain).rolling(period).mean()
    avg_loss = pd.Series(loss).rolling(period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

# -----------------------------
# Trendline + Breakout Detection
# -----------------------------
def plot_trend(df, symbol, interval):
    if df.empty or len(df) < 20:
        return None, False

    closes = df["close"].values
    x = np.arange(len(closes))

    coeffs = np.polyfit(x, closes, 1)
    trendline = np.polyval(coeffs, x)

    # breakout condition
    last_close = closes[-1]
    last_trend = trendline[-1]
    breakout = last_close > last_trend * 1.01 or last_close < last_trend * 0.99

    # RSI filter
    rsi = compute_rsi(df["close"])
    if rsi.iloc[-1] > 70 or rsi.iloc[-1] < 30:
        breakout = False  # filter out false signals

    # --- Plot ---
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8,6), gridspec_kw={'height_ratios':[2,1]})
    ax1.plot(df["timestamp"], closes, label="Close Price")
    ax1.plot(df["timestamp"], trendline, label="Trendline", linestyle="--")
    ax1.set_title(f"{symbol} - {interval}")
    ax1.legend()

    ax2.plot(df["timestamp"], rsi, label="RSI", color="orange")
    ax2.axhline(70, color="red", linestyle="--", alpha=0.5)
    ax2.axhline(30, color="green", linestyle="--", alpha=0.5)
    ax2.set_title("RSI")
    ax2.legend()

    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format="png")
    buf.seek(0)
    plt.close(fig)

    return buf, breakout

# -----------------------------
# Auto Task - Every 2 hours
# -----------------------------
@tasks.loop(minutes=120)
async def auto_alerts():
    channel = bot.get_channel(config.DISCORD_CHANNEL_ID)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    signals_found = False

    for symbol in config.TOP_COINS:
        for interval in config.INTERVALS:
            df = fetch_klines(symbol, interval)
            if df.empty:
                continue

            buf, breakout = plot_trend(df, symbol, interval)
            if buf and breakout:
                signals_found = True
                file = discord.File(buf, filename=f"{symbol}_{interval}.png")
                await channel.send(
                    f"📈 **{symbol} {interval} Breakout Detected!** ({now})",
                    file=file
                )

    if not signals_found:
        await channel.send(f"⏳ No signals found at {now}")

# -----------------------------
# Bot Events
# -----------------------------
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    auto_alerts.start()

# -----------------------------
# Run Bot
# -----------------------------
bot.run(config.DISCORD_TOKEN)
