from __future__ import annotations
import typer
from rich import print
from time import sleep
from .config import load_config
from .exchange import ExchangeWrapper
from .data import ohlcv_to_df
from .strategy.base import Strategy
from .strategy.ema_cross import EMA_Cross
from .strategy.rsi_reversion import RSI_Reversion
from .risk import RiskManager
from .backtester import run_backtest

app = typer.Typer(add_completion=False)

def make_strategy(name: str, params: dict) -> Strategy:
    name = name.lower()
    if name in ("ema_cross", "ema", "ema-cross"):
        return EMA_Cross(**params)
    if name in ("rsi_reversion", "rsi", "rsi-reversion"):
        return RSI_Reversion(**params)
    raise typer.BadParameter(f"Unknown strategy: {name}")

@app.command()
def once(config: str = typer.Option(..., "--config", "-c", help="Path to config.yaml")):
    cfg = load_config(config)
    ex = ExchangeWrapper.from_config(cfg)
    strat = make_strategy(cfg.strategy.name, cfg.strategy.params)
    symbol = cfg.symbols[0]
    ohlcv = ex.fetch_ohlcv(symbol, cfg.timeframe, cfg.lookback_candles)
    df = ohlcv_to_df(ohlcv)
    sig = strat.compute(df)
    last = df.iloc[-1]
    print({
        "symbol": symbol,
        "time": str(last['timestamp']),
        "close": float(last['close']),
        "signal": sig.side,
        "reason": sig.reason
    })

@app.command()
def backtest(config: str = typer.Option(..., "--config", "-c")):
    cfg = load_config(config)
    ex = ExchangeWrapper.from_config(cfg)
    strat = make_strategy(cfg.strategy.name, cfg.strategy.params)
    symbol = cfg.symbols[0]
    ohlcv = ex.fetch_ohlcv(symbol, cfg.timeframe, cfg.lookback_candles)
    df = ohlcv_to_df(ohlcv)
    risk = RiskManager(
        max_position_risk_pct=cfg.risk.max_position_risk_pct,
        stop_loss_pct=cfg.risk.stop_loss_pct,
        take_profit_pct=cfg.risk.take_profit_pct,
        trailing_stop_pct=cfg.risk.trailing_stop_pct,
        leverage=cfg.risk.max_leverage
    )
    res = run_backtest(
        df=df,
        strategy=strat,
        risk=risk,
        fee_pct=cfg.risk.fee_pct,
        slippage_pct=cfg.risk.slippage_pct,
        starting_balance=cfg.risk.starting_balance_usdt
    )
    print({"metrics": res["metrics"], "final_balance": res["balance"]})

@app.command()
def run(config: str = typer.Option(..., "--config", "-c")):
    cfg = load_config(config)
    ex = ExchangeWrapper.from_config(cfg)
    strat = make_strategy(cfg.strategy.name, cfg.strategy.params)
    symbol = cfg.symbols[0]

    from .broker.paper import PaperBroker
    from .risk import RiskManager
    risk = RiskManager(
        max_position_risk_pct=cfg.risk.max_position_risk_pct,
        stop_loss_pct=cfg.risk.stop_loss_pct,
        take_profit_pct=cfg.risk.take_profit_pct,
        trailing_stop_pct=cfg.risk.trailing_stop_pct,
        leverage=cfg.risk.max_leverage
    )
    broker = PaperBroker(
        balance_usdt=cfg.risk.starting_balance_usdt,
        fee_pct=cfg.risk.fee_pct,
        slippage_pct=cfg.risk.slippage_pct
    )

    last_ts = None
    print(f"[bold]Running {'PAPER' if cfg.mode.paper else 'LIVE'} on {symbol} {cfg.timeframe}[/bold]")
    while True:
        try:
            ohlcv = ex.fetch_ohlcv(symbol, cfg.timeframe, cfg.lookback_candles)
            df = ohlcv_to_df(ohlcv)
            ts = int(df['timestamp'].iloc[-1].value // 10**9)
            price = float(df['close'].iloc[-1])

            # act only on new candles if requested
            if cfg.loop.align_to_candle and ts == last_ts:
                sleep(cfg.loop.poll_seconds)
                continue

            sig = strat.compute(df)
            if broker.position:
                broker.on_price(price)

            if sig.side in ("long", "short") and not broker.position:
                entry = price
                stop, tp = risk.stops(entry, sig.side)
                qty = risk.size_for_stop(broker.balance_usdt, entry)
                if qty > 0:
                    try:
                        broker.open_position(sig.side, qty, entry, stop, tp)
                        print({"action":"open", "side":sig.side, "qty":qty, "entry":entry, "stop":stop, "tp":tp, "reason":sig.reason})
                    except Exception as e:
                        print({"error": str(e)})
            elif sig.side == "flat" and broker.position:
                broker.close_position(price)
                print({"action":"close", "price":price, "reason":"flat"})
            last_ts = ts
            sleep(cfg.loop.poll_seconds)
        except KeyboardInterrupt:
            print("Exiting...")
            break
        except Exception as e:
            print({"error": str(e)})
            sleep(cfg.loop.poll_seconds)

if __name__ == "__main__":
    app()