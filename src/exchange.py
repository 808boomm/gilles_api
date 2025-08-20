from __future__ import annotations
import ccxt
from typing import List
from dataclasses import dataclass

@dataclass
class ExchangeWrapper:
    ex: ccxt.Exchange

    @classmethod
    def from_config(cls, cfg) -> "ExchangeWrapper":
        ex_cls = getattr(ccxt, cfg.exchange.id)
        ex = ex_cls({
            "apiKey": cfg.exchange.api_key or None,
            "secret": cfg.exchange.secret or None,
            "password": cfg.exchange.password or None,
            "enableRateLimit": True,
            "options": {"defaultType": "spot"},
        })
        if cfg.exchange.sandbox and hasattr(ex, "set_sandbox_mode"):
            ex.set_sandbox_mode(True)
        return cls(ex)

    def fetch_ohlcv(self, symbol: str, timeframe: str, limit: int):
        return self.ex.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)

    def markets(self) -> List[str]:
        self.ex.load_markets()
        return list(self.ex.markets.keys())

    def price(self, symbol: str) -> float:
        ticker = self.ex.fetch_ticker(symbol)
        return float(ticker["last"])