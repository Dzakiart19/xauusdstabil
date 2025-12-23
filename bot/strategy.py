import asyncio
import pandas as pd
from datetime import datetime
from .indicators import ema, rsi, adx
from .config import EMA_PERIOD, RSI_PERIOD, ADX_PERIOD, ADX_MIN_THRESHOLD, TP_DELTA, SL_DELTA
from .state_manager import StateManager
from typing import Dict, Any, Callable, Optional


class Strategy:
    def __init__(self, on_signal: Callable[[Dict[str, Any]], None]):
        self.on_signal = on_signal
        self._data = {1: pd.DataFrame(columns=["time", "open", "high", "low", "close"]),
                      5: pd.DataFrame(columns=["time", "open", "high", "low", "close"])}
        self.state = StateManager()
        self.last_signal = None

    async def feed_candle(self, timeframe: int, candle: Dict[str, Any]):
        df = self._data.get(timeframe)
        if df is None:
            return
        # append candle
        df = pd.concat([df, pd.DataFrame([candle])], ignore_index=True)
        # keep last 500
        df = df.tail(500).reset_index(drop=True)
        self._data[timeframe] = df
        await self._evaluate(timeframe)

    async def _evaluate(self, timeframe: int):
        # Use primary timeframe M1 for signal detection; M5 can be used as filter
        if timeframe != 1:
            return
        df = self._data[1]
        if len(df) < EMA_PERIOD + 5:
            return

        close = df['close'].astype(float)
        high = df['high'].astype(float)
        low = df['low'].astype(float)

        ema50 = ema(close, EMA_PERIOD)
        rsi_series = rsi(close, RSI_PERIOD)
        adx_series = adx(high, low, close, ADX_PERIOD)

        last_idx = len(df) - 1
        last_time = df.at[last_idx, 'time']

        # anti-duplicate candle
        if await self.state.is_duplicate_candle(last_time):
            return

        # ADX filter: only if ADX > ADX_MIN_THRESHOLD
        if float(adx_series.iloc[-1]) <= ADX_MIN_THRESHOLD:
            return

        price = float(close.iloc[-1])

        # determine previous RSI state
        prev_rsi = float(rsi_series.iloc[-2])
        curr_rsi = float(rsi_series.iloc[-1])

        ema_val = float(ema50.iloc[-1])

        # BUY logic
        signal = None
        if price > ema_val and prev_rsi <= 30 and curr_rsi > prev_rsi and 20 <= curr_rsi <= 23:
            # prepare signal
            entry = price
            tp = round(entry + TP_DELTA, 2)
            sl = round(entry - SL_DELTA, 2)
            signal = {
                'instrument': 'XAUUSD',
                'timeframe': 'M1',
                'direction': 'BUY',
                'entry': entry,
                'tp': tp,
                'sl': sl,
                'adx': float(adx_series.iloc[-1]),
                'trend': 'Bullish',
                'time': datetime.utcnow().strftime('%Y-%m-%d %H:%M')
            }

        # SELL logic
        if price < ema_val and prev_rsi >= 70 and curr_rsi < prev_rsi and curr_rsi >= 77:
            entry = price
            tp = round(entry - TP_DELTA, 2)
            sl = round(entry + SL_DELTA, 2)
            signal = {
                'instrument': 'XAUUSD',
                'timeframe': 'M1',
                'direction': 'SELL',
                'entry': entry,
                'tp': tp,
                'sl': sl,
                'adx': float(adx_series.iloc[-1]),
                'trend': 'Bearish',
                'time': datetime.utcnow().strftime('%Y-%m-%d %H:%M')
            }

        if signal is not None:
            # only fire if no active position
            if not await self.state.has_active():
                await self.state.mark_candle(last_time)
                self.last_signal = signal
                await self.on_signal(signal)
    
    async def get_manual_signal(self) -> Optional[Dict[str, Any]]:
        """Generate signal based on current market conditions - for manual /send command"""
        df = self._data[1]
        if len(df) < EMA_PERIOD + 5:
            return None
        
        close = df['close'].astype(float)
        high = df['high'].astype(float)
        low = df['low'].astype(float)
        
        ema50 = ema(close, EMA_PERIOD)
        rsi_series = rsi(close, RSI_PERIOD)
        adx_series = adx(high, low, close, ADX_PERIOD)
        
        # ADX filter
        adx_val = float(adx_series.iloc[-1])
        if adx_val <= ADX_MIN_THRESHOLD:
            return None
        
        price = float(close.iloc[-1])
        prev_rsi = float(rsi_series.iloc[-2])
        curr_rsi = float(rsi_series.iloc[-1])
        ema_val = float(ema50.iloc[-1])
        
        # Determine signal
        signal = None
        
        # BUY: price above EMA, RSI bouncing from oversold
        if price > ema_val and prev_rsi <= 30 and curr_rsi > prev_rsi and 20 <= curr_rsi <= 23:
            entry = price
            tp = round(entry + TP_DELTA, 2)
            sl = round(entry - SL_DELTA, 2)
            signal = {
                'instrument': 'XAUUSD',
                'timeframe': 'MANUAL',
                'direction': 'BUY',
                'entry': entry,
                'tp': tp,
                'sl': sl,
                'adx': adx_val,
                'trend': 'Bullish',
                'time': datetime.utcnow().strftime('%Y-%m-%d %H:%M')
            }
        
        # SELL: price below EMA, RSI falling from overbought
        elif price < ema_val and prev_rsi >= 70 and curr_rsi < prev_rsi and curr_rsi >= 77:
            entry = price
            tp = round(entry - TP_DELTA, 2)
            sl = round(entry + SL_DELTA, 2)
            signal = {
                'instrument': 'XAUUSD',
                'timeframe': 'MANUAL',
                'direction': 'SELL',
                'entry': entry,
                'tp': tp,
                'sl': sl,
                'adx': adx_val,
                'trend': 'Bearish',
                'time': datetime.utcnow().strftime('%Y-%m-%d %H:%M')
            }
        
        return signal
