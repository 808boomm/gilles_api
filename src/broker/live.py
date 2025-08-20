from __future__ import annotations
from dataclasses import dataclass

@dataclass
class LiveBroker:
    exchange
    dry_run: bool = True

    # TODO: implement create/cancel orders and position tracking using ccxt for your exchange.
    # For now we only print the intention.
    def market(self, symbol: str, side: str, qty: float):
        if self.dry_run:
            print(f"[DRY-RUN] Would place {side} {qty} {symbol}")
            return
        raise NotImplementedError("Live trading not implemented. Please implement with ccxt.")