from __future__ import annotations
import numpy as np
import pandas as pd
from typing import Callable, Dict, Any
from .broker.paper import PaperBroker
from .risk import RiskManager

def metrics(equity: list[float]) -> dict[str, float]:
    if not equity:
        return {}
    arr = np.array(equity, dtype=float)
    rets = np.diff(arr) / arr[:-1]
    if len(rets) == 0:
        return {"final": float(arr[-1])}
    cagr = (arr[-1] / arr[0]) ** (365*24*60/ max(1, len(rets))) - 1  # rough for minute data
    dd = np.maximum.accumulate(arr) - arr
    mdd = dd.max() / arr.max() if arr.max() else 0.0
    sharpe = (rets.mean() / (rets.std() + 1e-12)) * np.sqrt(365*24*60)
    return {"final": float(arr[-1]), "cagr": float(cagr), "mdd": float(mdd), "sharpe": float(sharpe)}

def run_backtest(df: pd.DataFrame, strategy, risk: RiskManager, fee_pct: float, slippage_pct: float, starting_balance: float) -> dict:
    broker = PaperBroker(balance_usdt=starting_balance, fee_pct=fee_pct, slippage_pct=slippage_pct)
    pos_side = None
    for i in range(len(df)):
        row = df.iloc[i]
        price = float(row["close"])
        # compute signal on rolling window
        window = df.iloc[: i + 1]
        sig = strategy.compute(window)
        if broker.position:
            # manage stops/tp on price tick
            broker.on_price(price)
        if sig.side in ("long", "short"):
            if not broker.position:
                entry = price
                stop, tp = risk.stops(entry, sig.side)
                qty = risk.size_for_stop(broker.balance_usdt, entry)
                if qty > 0:
                    try:
                        broker.open_position(sig.side, qty, entry, stop, tp)
                    except Exception:
                        pass
        elif sig.side == "flat":
            if broker.position:
                broker.close_position(price)
        broker.on_price(price)
    return {"equity": broker.equity_curve, "balance": broker.balance_usdt, "metrics": metrics(broker.equity_curve)}