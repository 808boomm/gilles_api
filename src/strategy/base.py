from __future__ import annotations
from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any

class Signal:
    # side: "long", "short", "flat"
    def __init__(self, side: str, reason: str = ""):
        assert side in ("long", "short", "flat")
        self.side = side
        self.reason = reason

class Strategy(ABC):
    def __init__(self, **params):
        self.params = params

    @abstractmethod
    def compute(self, df: pd.DataFrame) -> Signal:
        ...

    @abstractmethod
    def name(self) -> str:
        ...