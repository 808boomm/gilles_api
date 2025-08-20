from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import yaml

class ExchangeCfg(BaseModel):
    id: str = "binance"
    api_key: str = ""
    secret: str = ""
    password: str = ""
    sandbox: bool = False

class ModeCfg(BaseModel):
    paper: bool = True
    dry_run: bool = True

class StrategyCfg(BaseModel):
    name: str = "EMA_Cross"
    params: Dict[str, Any] = Field(default_factory=dict)

class RiskCfg(BaseModel):
    starting_balance_usdt: float = 10000.0
    max_position_risk_pct: float = 1.0
    max_leverage: int = 1
    fee_pct: float = 0.05
    slippage_pct: float = 0.02
    stop_loss_pct: float = 0.5
    take_profit_pct: float = 1.0
    trailing_stop_pct: float = 0.0

class LoopCfg(BaseModel):
    poll_seconds: int = 5
    align_to_candle: bool = True

class AppCfg(BaseModel):
    exchange: ExchangeCfg = ExchangeCfg()
    mode: ModeCfg = ModeCfg()
    symbols: List[str] = ["BTC/USDT"]
    timeframe: str = "1m"
    lookback_candles: int = 500
    strategy: StrategyCfg = StrategyCfg()
    risk: RiskCfg = RiskCfg()
    loop: LoopCfg = LoopCfg()

def load_config(path: str) -> AppCfg:
    with open(path, "r") as f:
        data = yaml.safe_load(f)
    return AppCfg(**data)