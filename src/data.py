from __future__ import annotations
import pandas as pd

COLS = ["timestamp", "open", "high", "low", "close", "volume"]

def ohlcv_to_df(ohlcv):
    df = pd.DataFrame(ohlcv, columns=COLS)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    return df