import os
import requests
from typing import Dict, Any
from .config import TELEGRAM_TOKEN_ENV, TELEGRAM_CHAT_ID_ENV


class TelegramNotifier:
    def __init__(self):
        self.token = os.getenv(TELEGRAM_TOKEN_ENV)
        self.chat_id = os.getenv(TELEGRAM_CHAT_ID_ENV)

    async def send_signal(self, signal: Dict[str, Any]):
        msg = self._format_signal(signal)
        await self._send(msg)

    async def send_result(self, res: Dict[str, Any]):
        msg = self._format_result(res)
        await self._send(msg)

    def _format_signal(self, s: Dict[str, Any]) -> str:
        return (f"XAUUSD GOLD\nTimeframe: {s['timeframe']}\nSignal: {s['direction']}\n"
                f"Entry: {s['entry']}\nStop Loss: {s['sl']}\nTake Profit: {s['tp']}\n"
                f"Trend: {s['trend']}\nADX: {s['adx']:.2f}\nStatus: Active\nTime: {s['time']}")

    def _format_result(self, r: Dict[str, Any]) -> str:
        pnl_str = f"{r['pnl']:+.2f} USD"
        return (f"XAUUSD GOLD - RESULT\nSignal: {r['signal']}\nEntry: {r['entry']}\n"
                f"TP: {r['tp']}\nSL: {r['sl']}\nResult: {r['result']}\nPnL: {pnl_str}\n"
                f"Winrate: {r['winrate']:.2f} %\nTime Closed: {r['time_closed']}")

    async def _send(self, text: str):
        if self.token and self.chat_id:
            url = f"https://api.telegram.org/bot{self.token}/sendMessage"
            try:
                requests.post(url, json={"chat_id": self.chat_id, "text": text})
            except Exception:
                print("Telegram send failed; message:\n", text)
        else:
            # No token: fallback to console
            print(text)
