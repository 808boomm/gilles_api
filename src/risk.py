from __future__ import annotations
from dataclasses import dataclass

@dataclass
class RiskManager:
    max_position_risk_pct: float
    stop_loss_pct: float
    take_profit_pct: float
    trailing_stop_pct: float
    leverage: int = 1

    def size_for_stop(self, balance_usdt: float, entry: float) -> float:
        risk_usdt = balance_usdt * (self.max_position_risk_pct / 100.0)
        stop_dist = entry * (self.stop_loss_pct / 100.0)
        if stop_dist <= 0:
            return 0.0
        qty = (risk_usdt / stop_dist) * self.leverage
        return max(qty, 0.0)

    def stops(self, entry: float, side: str) -> tuple[float, float]:
        if side == "long":
            stop = entry * (1 - self.stop_loss_pct / 100.0)
            tp = entry * (1 + self.take_profit_pct / 100.0)
        else:
            stop = entry * (1 + self.stop_loss_pct / 100.0)
            tp = entry * (1 - self.take_profit_pct / 100.0)
        return stop, tp