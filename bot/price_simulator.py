"""
Price simulator untuk testing real-time tracking
Digunakan saat Deriv WebSocket tidak mengirim ticks.
"""
import asyncio
import random
import logging
from typing import Callable

logger = logging.getLogger(__name__)


class PriceSimulator:
    """Simulate realistic XAUUSD price movement"""
    
    def __init__(self, on_price_update: Callable):
        self.on_price_update = on_price_update
        self.current_price = 2050.0  # Starting price
        self.running = False
    
    async def start(self, initial_price: float = None):
        """Start simulating price movement"""
        if initial_price:
            self.current_price = initial_price
        
        self.running = True
        logger.info(f"Price simulator started at {self.current_price}")
        
        while self.running:
            # Realistic XAUUSD movement: ±0.01 to ±0.05 per tick
            change = random.uniform(-0.05, 0.05)
            self.current_price += change
            
            # Update price
            await self.on_price_update(self.current_price)
            
            # Update every 0.5 seconds (simulates tick frequency)
            await asyncio.sleep(0.5)
    
    async def stop(self):
        """Stop price simulation"""
        self.running = False
        logger.info("Price simulator stopped")
