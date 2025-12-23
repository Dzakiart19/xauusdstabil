import os
import aiohttp
import asyncio
import json
import logging
from typing import Dict, Any, Optional, Callable
from .config import TELEGRAM_TOKEN_ENV, TELEGRAM_CHAT_ID_ENV

logger = logging.getLogger(__name__)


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

    async def send_price_update(self, pos: Dict[str, Any], current_price: float):
        """Send real-time price update during active trade."""
        msg = self._format_price_update(pos, current_price)
        await self._send(msg)

    def _format_price_update(self, pos: Dict[str, Any], current_price: float) -> str:
        direction = pos['direction']
        entry = pos['entry']
        tp = pos['tp']
        sl = pos['sl']
        
        # Calculate distance to TP and SL
        if direction == 'BUY':
            dist_to_tp = tp - current_price
            dist_to_sl = current_price - sl
            pnl = current_price - entry
        else:  # SELL
            dist_to_tp = current_price - tp
            dist_to_sl = sl - current_price
            pnl = entry - current_price
        
        # Status emoji
        status = "🔴" if pnl < 0 else "🟢"
        
        return (f"{status} XAUUSD TRACKING\n\n"
                f"Direction: {direction}\n"
                f"Entry: {entry:.2f}\n"
                f"Current: {current_price:.2f}\n"
                f"TP: {tp:.2f}\n"
                f"SL: {sl:.2f}\n\n"
                f"PnL: {pnl:+.2f} USD\n"
                f"To TP: {dist_to_tp:.2f}\n"
                f"To SL: {dist_to_sl:.2f}")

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
                async with aiohttp.ClientSession() as session:
                    async with session.post(url, json={"chat_id": self.chat_id, "text": text}) as resp:
                        if resp.status != 200:
                            logger.warning(f"Telegram send failed: {resp.status}")
            except Exception as e:
                logger.error(f"Telegram send error: {e}")
                print("Telegram send failed; message:\n", text)
        else:
            # No token: fallback to console
            print(text)


class TelegramBotHandler:
    def __init__(self, token: str, stats, state_manager, notifier: TelegramNotifier, strategy=None):
        self.token = token
        self.stats = stats
        self.state = state_manager
        self.notifier = notifier
        self.strategy = strategy
        self.last_update_id = 0
        self.api_url = f"https://api.telegram.org/bot{token}"
        self.running = False
        logger.info("TelegramBotHandler initialized")

    async def start(self):
        self.running = True
        logger.info("Telegram bot handler started, polling for updates...")
        while self.running:
            try:
                await self._poll_updates()
                await asyncio.sleep(1)
            except Exception as e:
                logger.error(f"Bot polling error: {e}", exc_info=True)
                await asyncio.sleep(5)

    async def stop(self):
        self.running = False
        logger.info("Telegram bot handler stopped")

    async def _poll_updates(self):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_url}/getUpdates", params={"offset": self.last_update_id, "timeout": 10}) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        if data.get('ok'):
                            for update in data.get('result', []):
                                self.last_update_id = update['update_id'] + 1
                                await self._handle_update(update)
                    else:
                        logger.warning(f"getUpdates failed: {resp.status}")
        except asyncio.TimeoutError:
            pass
        except Exception as e:
            logger.error(f"_poll_updates error: {e}", exc_info=True)

    async def _handle_update(self, update: Dict[str, Any]):
        msg = update.get('message', {})
        text = msg.get('text', '')
        chat_id = msg.get('chat', {}).get('id')

        if not text or not chat_id:
            return

        logger.info(f"Got message from {chat_id}: {text[:50]}")
        cmd = text.split()[0].lower()
        
        if cmd == '/start':
            await self._cmd_start(chat_id)
        elif cmd == '/dashboard':
            await self._cmd_dashboard(chat_id)
        elif cmd == '/stats':
            await self._cmd_stats(chat_id)
        elif cmd == '/reset':
            await self._cmd_reset(chat_id)
        elif cmd == '/send':
            await self._cmd_send(chat_id, text)
        elif cmd == '/info':
            await self._cmd_info(chat_id)
        elif cmd == '/help':
            await self._cmd_help(chat_id)
        else:
            await self._send_message(chat_id, f"❌ Perintah tidak dikenal: {cmd}\nGunakan /help untuk melihat daftar perintah")

    async def _send_message(self, chat_id: int, text: str):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(f"{self.api_url}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    data = await resp.text()
                    logger.info(f"Message sent to {chat_id}: status={resp.status}")
                    if resp.status != 200:
                        logger.error(f"Failed to send: {resp.status} - {data}")
                    else:
                        logger.info(f"✓ Response sent successfully")
        except Exception as e:
            logger.error(f"Failed to send message to {chat_id}: {e}", exc_info=True)

    async def _cmd_start(self, chat_id: int):
        msg = "🤖 XAUUSD Signal Bot Started!\n\nBot siap mengirim sinyal trading XAUUSD.\nGunakan /help untuk melihat daftar perintah."
        await self._send_message(chat_id, msg)

    async def _cmd_dashboard(self, chat_id: int):
        active = await self.state.get_active()
        if active:
            msg = f"📊 POSISI AKTIF\n\nArah: {active['direction']}\nEntry: {active['entry']}\nTP: {active['tp']}\nSL: {active['sl']}\nStatus: Open"
        else:
            msg = "📊 DASHBOARD\n\nTidak ada posisi aktif saat ini."
        await self._send_message(chat_id, msg)

    async def _cmd_stats(self, chat_id: int):
        totals = self.stats.totals()
        msg = (f"📈 STATISTIK TOTAL\n\n"
               f"Total Sinyal: {totals['total_signals']}\n"
               f"Win: {totals['wins']}\n"
               f"Loss: {totals['losses']}\n"
               f"Winrate: {totals['winrate']:.2f}%")
        await self._send_message(chat_id, msg)

    async def _cmd_reset(self, chat_id: int):
        self.stats.reset()
        msg = "✅ Statistik berhasil direset ke 0"
        await self._send_message(chat_id, msg)

    async def _cmd_send(self, chat_id: int, text: str):
        """Send signal based on current strategy - just /send"""
        if not self.strategy:
            msg = "❌ Strategy tidak tersedia"
            await self._send_message(chat_id, msg)
            return
        
        try:
            signal = await self.strategy.get_manual_signal()
            if not signal:
                msg = "⚠️  Tidak ada sinyal sekarang (ADX/RSI tidak sesuai)\nTunggu kondisi market yang tepat."
                await self._send_message(chat_id, msg)
                return
            
            # Fire signal
            msg = (f"✅ SINYAL TERDETEKSI\n\n"
                   f"Arah: {signal['direction']}\n"
                   f"Entry: {signal['entry']:.2f}\n"
                   f"TP: {signal['tp']:.2f}\n"
                   f"SL: {signal['sl']:.2f}\n"
                   f"ADX: {signal['adx']:.2f}\n"
                   f"Trend: {signal['trend']}")
            await self._send_message(chat_id, msg)
            
            # Open position
            if hasattr(self, '_on_signal_callback'):
                await self._on_signal_callback(signal)
        except Exception as e:
            logger.error(f"Error in /send: {e}")
            msg = f"❌ Error: {str(e)}"
            await self._send_message(chat_id, msg)

    async def _cmd_info(self, chat_id: int):
        price = self.stats.get_last_price()
        price_str = f"{price:.2f}" if price else "N/A"
        msg = (f"ℹ️ INFO SISTEM\n\n"
               f"Instrument: XAUUSD\n"
               f"Last Price: {price_str}\n"
               f"Timeframes: 1m, 5m\n"
               f"Strategy: EMA50 + RSI3 + ADX14\n"
               f"Admin Endpoint: :8080/send")
        await self._send_message(chat_id, msg)

    async def _cmd_help(self, chat_id: int):
        msg = (f"📋 DAFTAR PERINTAH\n\n"
               f"/start - Mulai bot\n"
               f"/dashboard - Posisi aktif & status\n"
               f"/stats - Statistik total (win/loss)\n"
               f"/reset - Reset statistik\n"
               f"/send - Kirim sinyal (auto dari strategi)\n"
               f"/info - Info sistem & strategi\n"
               f"/help - Daftar perintah\n\n"
               f"💡 Cukup ketik /send tanpa parameter!")
        await self._send_message(chat_id, msg)
