DERIV_WS_URL = "wss://ws.derivws.com/websockets/v3?app_id=1089"

# Instrument identifier — adjust if your broker uses different symbol name for XAUUSD.
# Examples you may need to try: "frxXAUUSD", "XAUUSD", "R_50" — keep configurable.
INSTRUMENT = "XAUUSD"

# Timeframes to maintain (minutes)
TIMEFRAMES = [1, 5]

# Strategy parameters
EMA_PERIOD = 50
RSI_PERIOD = 3
ADX_PERIOD = 14
ADX_MIN_THRESHOLD = 30.0

# Money management (USD)
TP_DELTA = 3.0
SL_DELTA = 3.0

# Telegram: provide via env vars TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to enable
# Note: Replit secrets use TELEGRAM_BOT_TOKEN, not TELEGRAM_TOKEN
TELEGRAM_TOKEN_ENV = "TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID_ENV = "TELEGRAM_CHAT_ID"
