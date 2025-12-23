import asyncio
import json
import logging
import websockets
import os
from typing import Callable, Dict, Any
from .config import DERIV_WS_URL, INSTRUMENT, TIMEFRAMES

logger = logging.getLogger(__name__)


class DerivWS:
    """Deriv WebSocket connector for real-time XAUUSD prices.
    
    Supports both authenticated (with token) and public connections.
    Authenticated: Receives real tick prices
    Public: Receives subscription confirmations only
    """

    def __init__(self, on_message: Callable[[Dict[str, Any]], None]):
        self.url = DERIV_WS_URL
        self.on_message = on_message
        self._ws = None
        self._running = False
        self.token = os.getenv("DERIV_TOKEN")
        self.authenticated = False

    async def connect(self):
        self._running = True
        while self._running:
            try:
                async with websockets.connect(self.url) as ws:
                    self._ws = ws
                    logger.info("Connected to Deriv WebSocket")
                    
                    # Authenticate if token available
                    if self.token:
                        await self._authenticate()
                    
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
    
    async def _authenticate(self):
        """Authenticate with Deriv API using token for real price data"""
        try:
            auth_req = {
                "authorize": self.token
            }
            await self._ws.send(json.dumps(auth_req))
            
            # Wait for auth response
            auth_response = await asyncio.wait_for(self._ws.recv(), timeout=5.0)
            data = json.loads(auth_response)
            
            if data.get("authorize"):
                self.authenticated = True
                logger.info("✅ Authenticated with Deriv API - Real prices enabled!")
            else:
                logger.error("❌ Deriv authentication failed")
                self.authenticated = False
        except Exception as e:
            logger.warning(f"Authentication failed (will use public mode): {e}")
            self.authenticated = False

    async def _subscribe_defaults(self):
        # Subscribe to real-time XAUUSD price data
        try:
            if self.authenticated:
                # Authenticated: subscribe to high-frequency ticks
                logger.info("Subscribing to real-time XAUUSD ticks (authenticated)")
                ticks_req = {
                    "ticks": "frxXAUUSD",
                    "subscribe": 1
                }
                await self._ws.send(json.dumps(ticks_req))
                logger.info("✅ Real-time tick subscription sent")
            else:
                # Public mode: try basic subscription
                logger.warning("Public mode: Basic subscription (may not receive ticks)")
                symbols = [INSTRUMENT, "frxXAUUSD", "XAUUSD"]
                
                for symbol in symbols:
                    ticks_req = {
                        "ticks": symbol,
                        "subscribe": 1
                    }
                    await self._ws.send(json.dumps(ticks_req))
                    
        except Exception as e:
            logger.exception(f"Failed to subscribe: {e}")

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
