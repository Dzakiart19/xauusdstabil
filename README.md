# XAUUSD Scalping Signal Bot (Deriv WebSocket → Telegram)

Overview
--
This project is a reference implementation of a Telegram signal bot for XAUUSD (Gold) using Deriv public WebSocket data. It follows the user's specification: EMA(50), RSI(3), ADX threshold, single active position, tracking TP/SL ±3 USD, and required Telegram message formats.

Important notes
--
- This project does NOT store credentials. If you want Telegram notifications, set `TELEGRAM_TOKEN` and `TELEGRAM_CHAT_ID` as environment variables before running. If not provided, the bot will print signals to console and save logs locally.
- The bot uses Deriv public websocket endpoint: `wss://ws.derivws.com/websockets/v3?app_id=1089` and requires the user to configure the subscription symbol payload for XAUUSD (some brokers use different instrument names). See `bot/config.py`.

Quick start
--
1. Create a Python venv and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Optional: export Telegram env vars:

```bash
export TELEGRAM_TOKEN="<your_bot_token>"
export TELEGRAM_CHAT_ID="<chat_id>"
```

3. Run the bot:

```bash
python -m bot.main
```

Files
--
- `bot/deriv_ws.py` — Deriv WebSocket connector and event emitter
- `bot/indicators.py` — EMA, RSI, ADX implementations
- `bot/strategy.py` — Signal detection logic
- `bot/tracker.py` — Position tracking until TP/SL
- `bot/stats.py` — Statistics and persistence
- `bot/telegram.py` — Telegram notifier (optional)
- `bot/state_manager.py` — Enforce single active position and anti-spam
- `bot/admin.py` — Admin manual signal endpoint (HTTP)
- `bot/main.py` — Orchestrator

Customization
--
- Configure symbol subscription and Deriv payload in `bot/config.py` if necessary.

Security & Limits
--
- No auto-trading. The bot only sends informational signals.
- Do not commit your Telegram token to source control.

License
--
Reference implementation — adapt to your needs.
# xauusdstabil