
# Crypto Bot – configurable (paper/live)

> Educational trading bot scaffold with pluggable strategies, YAML config, and paper trading + backtesting.
> **Use at your own risk. Not financial advice.**

## Features
- Config via `config.yaml` (pairs, timeframe, strategy + params, risk, mode).
- Strategies are plugins (`src/strategy/*`). Bundled:
  - `EMA_Cross` (fast/slow EMAs)
  - `RSI_Reversion` (RSI with EMA trend filter)
- Paper broker for safe testing; live broker scaffolding for ccxt exchanges.
- Backtester with basic metrics (CAGR, max drawdown, win rate, Sharpe).
- CLI with Typer:
  - `run` — run live loop (paper or live)
  - `backtest` — run historical simulation
  - `once` — compute a signal on the latest data and print decision

## Quickstart

### 1) Python env
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Copy config and edit
```bash
cp config.example.yaml config.yaml
```
Update:
- `exchange.id` (e.g. `binance`)
- `symbols` (e.g. `["BTC/USDT"]`)
- `mode.paper` (true to simulate)
- API keys only if you enable live trading.

### 3) Backtest
```bash
python -m src.main backtest --config config.yaml
```

### 4) Paper "live" (polls every candle)
```bash
python -m src.main run --config config.yaml
```

### 5) One-shot signal
```bash
python -m src.main once --config config.yaml
```

### Docker (optional)
```bash
docker build -t crypto-bot .
docker run --rm -it -v $PWD/config.yaml:/app/config.yaml crypto-bot python -m src.main backtest --config /app/config.yaml
```

## WARNING
- Paper mode uses simplified fills/fees/slippage; results will differ from reality.
- Live trading is **dangerous**. Start with tiny size. Understand the code.

## Project layout
```
crypto-bot/
  Dockerfile
  requirements.txt
  config.example.yaml
  src/
    main.py
    config.py
    data.py
    exchange.py
    risk.py
    backtester.py
    utils.py
    strategy/
      base.py
      ema_cross.py
      rsi_reversion.py
    broker/
      paper.py
      live.py
```
