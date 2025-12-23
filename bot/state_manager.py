import asyncio
from typing import Optional, Dict, Any

class StateManager:
    """Maintain single active position and prevent duplicate signals."""

    def __init__(self):
        self._active_position: Optional[Dict[str, Any]] = None
        self._last_signal_candle_time: Optional[str] = None
        self._lock = asyncio.Lock()

    async def has_active(self) -> bool:
        async with self._lock:
            return self._active_position is not None

    async def set_active(self, pos: Dict[str, Any]):
        async with self._lock:
            self._active_position = pos

    async def clear_active(self):
        async with self._lock:
            self._active_position = None

    async def get_active(self) -> Optional[Dict[str, Any]]:
        async with self._lock:
            return self._active_position

    async def mark_candle(self, candle_time: str):
        async with self._lock:
            self._last_signal_candle_time = candle_time

    async def is_duplicate_candle(self, candle_time: str) -> bool:
        async with self._lock:
            return self._last_signal_candle_time == candle_time
