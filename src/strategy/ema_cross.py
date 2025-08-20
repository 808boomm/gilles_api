from __future__ import annotations
import pandas as pd
from .base import Strategy, Signal

class EMA_Cross(Strategy):
    def name(self) -> str:
        return "EMA_Cross"

    def compute(self, df: pd.DataFrame) -> Signal:
        fast = int(self.params.get("fast", 9))
        slow = int(self.params.get("slow", 21))
        allow_short = bool(self.params.get("allow_short", False))
        if len(df) < slow + 5:
            return Signal("flat", "not_enough_data")
        ema_fast = df["close"].ewm(span=fast, adjust=False).mean()
        ema_slow = df["close"].ewm(span=slow, adjust=False).mean()
        cross = ema_fast.iloc[-2] < ema_slow.iloc[-2] and ema_fast.iloc[-1] > ema_slow.iloc[-1]
        cross_down = ema_fast.iloc[-2] > ema_slow.iloc[-2] and ema_fast.iloc[-1] < ema_slow.iloc[-1]
        if cross:
            return Signal("long", f"fast({fast}) crossed above slow({slow})")
        if allow_short and cross_down:
            return Signal("short", f"fast({fast}) crossed below slow({slow})")
        return Signal("flat", "no_cross")