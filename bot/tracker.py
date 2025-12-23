import asyncio
from datetime import datetime
from typing import Dict, Any
from .state_manager import StateManager
from .stats import Stats
from .telegram import TelegramNotifier
from .config import TP_DELTA, SL_DELTA


class Tracker:
    def __init__(self, notifier: TelegramNotifier, stats: Stats, state: StateManager):
        self.notifier = notifier
        self.stats = stats
        self.state = state
        self._monitor_task = None

    async def open_position(self, signal: Dict[str, Any]):
        # record active position
        pos = {
            'entry': float(signal['entry']),
            'tp': float(signal['tp']),
            'sl': float(signal['sl']),
            'direction': signal['direction'],
            'time_opened': signal['time']
        }
        await self.state.set_active(pos)
        await self.stats.record_signal(signal)
        # notify
        await self.notifier.send_signal(signal)
        # start monitor
        if self._monitor_task is None or self._monitor_task.done():
            self._monitor_task = asyncio.create_task(self._monitor_price())

    async def _monitor_price(self):
        # In this reference implementation, we poll latest market price from stats (could be updated by WS)
        while await self.state.has_active():
            pos = await self.state.get_active()
            # The Stats module holds last_price updated by deriv_ws feed
            last_price = self.stats.get_last_price()
            if last_price is None:
                await asyncio.sleep(0.5)
                continue

            entry = pos['entry']
            tp = pos['tp']
            sl = pos['sl']
            direction = pos['direction']

            closed = False
            result = None
            pnl = 0.0
            if direction == 'BUY':
                if last_price >= tp:
                    closed = True
                    result = 'WIN'
                    pnl = TP_DELTA
                elif last_price <= sl:
                    closed = True
                    result = 'LOSS'
                    pnl = -SL_DELTA
            else:
                if last_price <= tp:
                    closed = True
                    result = 'WIN'
                    pnl = TP_DELTA
                elif last_price >= sl:
                    closed = True
                    result = 'LOSS'
                    pnl = -SL_DELTA

            if closed:
                time_closed = datetime.utcnow().strftime('%Y-%m-%d %H:%M')
                res_msg = {
                    'instrument': 'XAUUSD',
                    'signal': direction,
                    'entry': entry,
                    'tp': tp,
                    'sl': sl,
                    'result': result,
                    'pnl': pnl,
                    'winrate': self.stats.winrate(),
                    'time_closed': time_closed
                }
                await self.stats.record_result(res_msg)
                await self.notifier.send_result(res_msg)
                await self.state.clear_active()
                break

            await asyncio.sleep(0.5)
