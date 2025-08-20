from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Optional

@dataclass
class Position:
    side: str           # "long" or "short"
    qty: float
    entry: float
    stop: float
    tp: float

@dataclass
class PaperBroker:
    balance_usdt: float
    fee_pct: float = 0.05
    slippage_pct: float = 0.02
    position: Optional[Position] = None
    equity_curve: list = field(default_factory=list)

    def _apply_fee(self, notional: float) -> float:
        return notional * (self.fee_pct / 100.0)

    def _apply_slippage(self, price: float, side: str) -> float:
        slip = price * (self.slippage_pct / 100.0)
        return price + slip if side == "buy" else price - slip

    def market_buy(self, price: float, qty: float):
        px = self._apply_slippage(price, "buy")
        cost = px * qty
        fee = self._apply_fee(cost)
        if cost + fee > self.balance_usdt:
            raise ValueError("Insufficient balance")
        self.balance_usdt -= (cost + fee)
        return px, fee

    def market_sell(self, price: float, qty: float):
        px = self._apply_slippage(price, "sell")
        proceeds = px * qty
        fee = self._apply_fee(proceeds)
        self.balance_usdt += (proceeds - fee)
        return px, fee

    def open_position(self, side: str, qty: float, price: float, stop: float, tp: float):
        if self.position:
            raise ValueError("Position already open")
        if side == "long":
            px, fee = self.market_buy(price, qty)
        else:
            px, fee = self.market_sell(price, qty)  # short borrow simulated as immediate credit
        self.position = Position(side=side, qty=qty, entry=px, stop=stop, tp=tp)

    def close_position(self, price: float):
        if not self.position:
            return
        pos = self.position
        if pos.side == "long":
            self.market_sell(price, pos.qty)
        else:
            self.market_buy(price, pos.qty)
        self.position = None

    def on_price(self, price: float):
        # evaluate stops/tp
        if not self.position:
            self.equity_curve.append(self.balance_usdt)
            return
        pos = self.position
        hit = False
        if pos.side == "long":
            if price <= pos.stop or price >= pos.tp:
                hit = True
        else:
            if price >= pos.tp or price <= pos.stop:
                hit = True
        if hit:
            self.close_position(price)
        self.equity_curve.append(self.balance_usdt)