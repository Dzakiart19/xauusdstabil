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
The bot runs as a console application with the command:
```
python -m bot.main
```

## Environment Variables
- `TELEGRAM_TOKEN` - Your Telegram bot token (optional, for notifications)
- `TELEGRAM_CHAT_ID` - Target Telegram chat ID (optional)

If Telegram credentials are not provided, signals are printed to console.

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

## Notes
- The bot does NOT auto-trade - it only sends informational signals
- Admin server runs on port 8080 for manual signal injection
- Telegram bot runs in background when TELEGRAM_TOKEN is configured
- Statistics saved in `bot/stats.json`
