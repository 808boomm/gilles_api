from __future__ import annotations
import pandas as pd
import numpy as np
from .base import Strategy, Signal

def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = (delta.where(delta > 0, 0.0)).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0.0)).rolling(period).mean()
    rs = gain / (loss + 1e-12)
    return 100 - (100 / (1 + rs))

class RSI_Reversion(Strategy):
    def name(self) -> str:
        return "RSI_Reversion"

    def compute(self, df: pd.DataFrame) -> Signal:
        period = int(self.params.get("period", 14))
        ema_len = int(self.params.get("ema", 200))
        lower = float(self.params.get("lower", 30))
        upper = float(self.params.get("upper", 70))
        allow_short = bool(self.params.get("allow_short", False))
        if len(df) < max(period, ema_len) + 5:
            return Signal("flat", "not_enough_data")
        r = rsi(df["close"], period)
        ema = df["close"].ewm(span=ema_len, adjust=False).mean()
        bullish = df["close"].iloc[-1] > ema.iloc[-1]
        if bullish and r.iloc[-2] < lower and r.iloc[-1] > lower:
            return Signal("long", f"RSI crossed up {lower} with bullish trend")
        if allow_short and (not bullish) and r.iloc[-2] > upper and r.iloc[-1] < upper:
            return Signal("short", f"RSI crossed down {upper} with bearish trend")
        return Signal("flat", "no_signal")