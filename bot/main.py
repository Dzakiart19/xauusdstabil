import asyncio
import logging
import signal
import os
from .deriv_ws import DerivWS
from .strategy import Strategy
from .tracker import Tracker
from .stats import Stats
from .telegram import TelegramNotifier, TelegramBotHandler
from .admin import AdminServer
from .state_manager import StateManager
from .price_simulator import PriceSimulator
from .config import INSTRUMENT, TELEGRAM_TOKEN_ENV, TELEGRAM_CHAT_ID_ENV

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('xau_bot')


async def main_loop():
    stats = Stats()
    notifier = TelegramNotifier()
    state = StateManager()
    tracker = Tracker(notifier, stats, state)

    async def on_signal(sig):
        await tracker.open_position(sig)

    strategy = Strategy(on_signal)

    async def on_message(msg):
        # This simple handler attempts to extract candle or tick info from Deriv response.
        # Deriv message formats may vary; users should adapt parsing here to match their instrument.
        if isinstance(msg, dict) and 'candles' in msg:
            # example expected structure: {"candles": {"instrument": ..., "data": [{...}]}}
            try:
                c = msg['candles']
                # support different shapes
                if 'data' in c and len(c['data']) > 0:
                    raw = c['data'][-1]
                else:
                    raw = c
                candle = {
                    'time': raw.get('epoch') or raw.get('time') or raw.get('start'),
                    'open': float(raw.get('open', raw.get('bid'))),
                    'high': float(raw.get('high', raw.get('high', raw.get('open', 0)))),
                    'low': float(raw.get('low', raw.get('low', raw.get('open', 0)))),
                    'close': float(raw.get('close', raw.get('ask', raw.get('open', 0))))
                }
                # Determine timeframe: try to read granularity
                tf = int(msg['candles'].get('granularity', 1)) if isinstance(msg.get('candles'), dict) else 1
                await strategy.feed_candle(tf, candle)
                stats.set_last_price(candle['close'])
            except Exception:
                pass
        elif isinstance(msg, dict) and 'tick' in msg:
            # ticks provide last price (REAL-TIME)
            try:
                t = msg['tick']
                price = float(t.get('quote') or t.get('price') or t.get('bid'))
                stats.set_last_price(price)
                logger.debug(f"Price update from tick: {price}")
            except Exception as e:
                logger.error(f"Failed to parse tick: {e}")

    ws = DerivWS(on_message)

    # Admin server for manual /send
    async def on_manual(data):
        # normalize and fire same path
        signal = {
            'instrument': INSTRUMENT,
            'timeframe': 'MANUAL',
            'direction': data['direction'],
            'entry': float(data['entry']),
            'tp': float(data['tp']),
            'sl': float(data['sl']),
            'adx': data.get('adx', 0.0),
            'trend': data.get('trend', 'Manual'),
            'time': data.get('time')
        }
        await on_signal(signal)

    admin = AdminServer(on_manual)

    # Initialize Telegram bot if token is available
    tg_token = os.getenv(TELEGRAM_TOKEN_ENV)
    tg_bot = None
    if tg_token:
        logger.info('TELEGRAM_TOKEN found, initializing bot handler...')
        tg_bot = TelegramBotHandler(tg_token, stats, state, notifier)
    else:
        logger.warning('TELEGRAM_TOKEN not set! Telegram commands disabled. Set env var to enable.')
        logger.info('Signals will be printed to console only.')

    loop = asyncio.get_running_loop()
    
    # Priority: Try real Deriv WebSocket, fallback to simulator
    deriv_token = os.getenv("DERIV_TOKEN")
    
    if deriv_token:
        logger.info("🚀 Using REAL Deriv WebSocket prices")
        logger.info(f"Starting WebSocket connection to Deriv...")
        loop.create_task(ws.connect())
    else:
        logger.warning("⚠️  DERIV_TOKEN not set - using price simulator for testing")
        logger.warning("For REAL Deriv prices: export DERIV_TOKEN='your_api_token'")
        logger.info("Simulator: Price movement ±0.01-0.05 per tick (realistic)")
        
        # Use price simulator for testing
        async def on_simulated_price(price):
            stats.set_last_price(price)
        
        simulator = PriceSimulator(on_simulated_price)
        loop.create_task(simulator.start(initial_price=2050.0))
    
    logger.info('Starting admin HTTP server on 0.0.0.0:8080...')
    await admin.start(host='0.0.0.0', port=8080)
    logger.info('Admin server started! Ready for POST /send requests')

    # Start Telegram bot in background if available
    if tg_bot:
        logger.info('Starting Telegram bot polling handler...')
        loop.create_task(tg_bot.start())
    else:
        logger.info('Telegram bot handler not started (no token set)')

    # graceful shutdown
    stop_event = asyncio.Event()

    def _stop(*_):
        stop_event.set()

    loop.add_signal_handler(signal.SIGINT, _stop)
    loop.add_signal_handler(signal.SIGTERM, _stop)

    await stop_event.wait()
    if tg_bot:
        await tg_bot.stop()
    await admin.stop()
    await ws.stop()


if __name__ == '__main__':
    asyncio.run(main_loop())
