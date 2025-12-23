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
        # Default: attempt to subscribe to ticks and candles for INSTRUMENT.
        # Users may modify payload according to Deriv naming for XAUUSD.
        try:
            # subscribe to ticks
            ticks_req = {"ticks": INSTRUMENT}
            await self._ws.send(json.dumps(ticks_req))
            # subscribe to candles for each timeframe (Deriv uses 'candles' request)
            for tf in TIMEFRAMES:
                candles_req = {"candles": INSTRUMENT, "granularity": tf}
                await self._ws.send(json.dumps(candles_req))
        except Exception:
            logger.exception("Failed to send subscribe messages; verify instrument name.")

    async def _handle_message(self, data: Dict[str, Any]):
        # pass through to callback
        try:
            await self.on_message(data)
        except Exception:
            logger.exception("Error in on_message callback")

    async def stop(self):
        self._running = False
        if self._ws:
            await self._ws.close()
