import json
import os
from datetime import datetime, date
from typing import Optional, Dict, Any

STATS_FILE = os.path.join(os.path.dirname(__file__), 'stats.json')


class Stats:
    def __init__(self):
        self._data = {
            'total_signals': 0,
            'wins': 0,
            'losses': 0,
            'daily': {},
            'last_price': None,
        }
        self._load()

    def _load(self):
        try:
            if os.path.exists(STATS_FILE):
                with open(STATS_FILE, 'r') as f:
                    self._data.update(json.load(f))
        except Exception:
            pass

    def _save(self):
        try:
            with open(STATS_FILE, 'w') as f:
                json.dump(self._data, f, default=str)
        except Exception:
            pass

    def set_last_price(self, price: float):
        self._data['last_price'] = float(price)
        self._save()

    def get_last_price(self) -> Optional[float]:
        v = self._data.get('last_price')
        return float(v) if v is not None else None

    async def record_signal(self, signal: Dict[str, Any]):
        self._data['total_signals'] += 1
        day = date.today().isoformat()
        self._data['daily'].setdefault(day, {'signals': 0, 'wins': 0, 'losses': 0})
        self._data['daily'][day]['signals'] += 1
        self._save()

    async def record_result(self, res: Dict[str, Any]):
        if res['result'] == 'WIN':
            self._data['wins'] += 1
            self._data['daily'].setdefault(date.today().isoformat(), {'signals': 0, 'wins': 0, 'losses': 0})
            self._data['daily'][date.today().isoformat()]['wins'] += 1
        else:
            self._data['losses'] += 1
            self._data['daily'].setdefault(date.today().isoformat(), {'signals': 0, 'wins': 0, 'losses': 0})
            self._data['daily'][date.today().isoformat()]['losses'] += 1
        self._save()

    def totals(self) -> Dict[str, Any]:
        return {
            'total_signals': self._data['total_signals'],
            'wins': self._data['wins'],
            'losses': self._data['losses'],
            'winrate': self.winrate()
        }

    def winrate(self) -> float:
        total = self._data['wins'] + self._data['losses']
        if total == 0:
            return 0.0
        return round(100.0 * self._data['wins'] / total, 2)

    def reset(self):
        self._data = {'total_signals': 0, 'wins': 0, 'losses': 0, 'daily': {}, 'last_price': None}
        self._save()
