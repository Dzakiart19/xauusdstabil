import asyncio
import json
import logging
import websockets
from typing import Callable, Dict, Any
from .config import DERIV_WS_URL, INSTRUMENT, TIMEFRAMES

logger = logging.getLogger(__name__)


class DerivWS:
    """Simple Deriv WebSocket connector. Emits raw messages to subscribers.

    Note: The exact subscription payload for XAUUSD may vary. Configure in calling code.
    """

    def __init__(self, on_message: Callable[[Dict[str, Any]], None]):
        self.url = DERIV_WS_URL
        self.on_message = on_message
        self._ws = None
        self._running = False

    async def connect(self):
        self._running = True
        while self._running:
            try:
                async with websockets.connect(self.url) as ws:
                    self._ws = ws
                    logger.info("Connected to Deriv WebSocket")
                    await self._subscribe_defaults()
                    async for message in ws:
                        try:
                            data = json.loads(message)
                        except Exception:
                            data = {"raw": message}
                        await self._handle_message(data)
            except Exception as e:
                logger.exception("DerivWS connection error: %s", e)
                await asyncio.sleep(5)

    async def _subscribe_defaults(self):
        # Subscribe to real-time ticks and candles from Deriv
        # Using proper Deriv API v3 format for XAUUSD
        try:
            # Subscribe to real-time ticks (highest frequency price updates)
            # Try multiple symbol formats that Deriv might use
            symbols = [INSTRUMENT, f"forex/{INSTRUMENT}", "XAUUSD", "forex/XAUUSD"]
            
            for symbol in symbols:
                ticks_req = {
                    "ticks": symbol,
                    "subscribe": 1
                }
                await self._ws.send(json.dumps(ticks_req))
                logger.info(f"Subscribed to ticks: {symbol}")
            
            # Subscribe to candles for each timeframe
            for tf in TIMEFRAMES:
                for symbol in symbols:
                    candles_req = {
                        "candles": symbol,
                        "granularity": tf,
                        "subscribe": 1
                    }
                    await self._ws.send(json.dumps(candles_req))
                    logger.info(f"Subscribed to candles: {symbol} tf={tf}")
                    
        except Exception as e:
            logger.exception(f"Failed to subscribe; verify XAUUSD instrument format: {e}")

    async def _handle_message(self, data: Dict[str, Any]):
        # Log received price updates
        if 'tick' in data:
            tick = data.get('tick', {})
            price = tick.get('quote') or tick.get('bid')
            if price:
                logger.debug(f"Tick received: {price}")
        elif 'candles' in data:
            candle = data.get('candles', {})
            close = candle.get('close') if isinstance(candle, dict) else None
            if close:
                logger.debug(f"Candle received: {close}")
        
        # pass through to callback
        try:
            await self.on_message(data)
        except Exception:
            logger.exception("Error in on_message callback")

    async def stop(self):
        self._running = False
        if self._ws:
            await self._ws.close()
