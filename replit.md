# XAUUSD Scalping Signal Bot

## Overview
This is a Telegram signal bot for XAUUSD (Gold) trading using Deriv public WebSocket data. It monitors price movements and sends trading signals based on technical indicators (EMA, RSI, ADX).

## Project Structure
- `bot/main.py` - Main orchestrator that runs the bot
- `bot/config.py` - Configuration settings (instrument, timeframes, strategy parameters)
- `bot/deriv_ws.py` - Deriv WebSocket connector for receiving market data
- `bot/indicators.py` - Technical indicators (EMA, RSI, ADX)
- `bot/strategy.py` - Signal detection logic
- `bot/tracker.py` - Position tracking for TP/SL monitoring
- `bot/stats.py` - Statistics and persistence
- `bot/telegram.py` - Telegram notification handler
- `bot/state_manager.py` - Single active position enforcement
- `bot/admin.py` - Admin HTTP server for manual signals (port 8080)

## Running the Bot

### Option 1: Without Telegram (Console Only)
```bash
python -m bot.main
```
Signals will print to console. Admin endpoint still works on port 8080.

### Option 2: With Telegram Bot (Interactive Commands)
```bash
export TELEGRAM_TOKEN="YOUR_BOT_TOKEN"
export TELEGRAM_CHAT_ID="YOUR_CHAT_ID"
python -m bot.main
```

### Getting Telegram Credentials
1. Create a bot with BotFather: https://t.me/botfather
2. Get token from BotFather
3. Get your chat ID by sending a message to your bot and calling: `https://api.telegram.org/botYOUR_TOKEN/getUpdates`

## Environment Variables
- `TELEGRAM_TOKEN` - Your Telegram bot token (optional, enables /commands)
- `TELEGRAM_CHAT_ID` - Target Telegram chat ID (optional)

If Telegram not configured, bot still works normally - signals go to console only.

## Technical Details
- **Language**: Python 3.11
- **Dependencies**: websockets, aiohttp, pandas, numpy, requests
- **WebSocket**: Connects to Deriv at `wss://ws.derivws.com/websockets/v3?app_id=1089`
- **Strategy**: EMA(50), RSI(3), ADX(14) with minimum threshold of 30
- **Money Management**: TP/SL at +/- 3 USD from entry

## Telegram Bot Commands
When `TELEGRAM_TOKEN` is set, the bot listens for these commands:

- `/start` - Mulai bot
- `/dashboard` - Lihat posisi aktif & status
- `/stats` - Statistik total (win, loss, winrate)
- `/reset` - Reset data statistik
- `/send <direction> <entry> <tp> <sl>` - Kirim sinyal manual
  - Example: `/send BUY 2050.5 2053.5 2047.5`
- `/info` - Info sistem & strategi
- `/help` - Daftar perintah bot

## Admin HTTP Endpoint
For programmatic signal injection, POST to:
```
POST http://localhost:8080/send
Content-Type: application/json

{
  "direction": "BUY",
  "entry": 2050.5,
  "tp": 2053.5,
  "sl": 2047.5
}
```

## Real-Time Price Tracking

When a trade is active, the bot sends **real-time price updates to Telegram every 5 seconds**:

```
🟢 XAUUSD TRACKING

Direction: BUY
Entry: 2050.00
Current: 2050.50
TP: 2053.00
SL: 2047.00

PnL: +0.50 USD
To TP: +2.50
To SL: -3.50
```

Price tracking continues until TP or SL is hit. Once trade closes, final result is sent:
- 🟢 **WIN**: TP hit → +$3 profit
- 🔴 **LOSS**: SL hit → -$3 loss
- Updated winrate

## Notes
- The bot does NOT auto-trade - it only sends informational signals
- Admin server runs on port 8080 for manual signal injection
- Real-time price tracking: Updates every 5 seconds during active trades
- Telegram bot runs in background when TELEGRAM_BOT_TOKEN is configured
- Statistics saved in `bot/stats.json`
