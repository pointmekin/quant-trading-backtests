"""Summary and inspection tables."""

import pandas as pd

from .rules import add_signals, with_thresholds

INSPECT_COLUMNS = [
    "Open", "High", "Low", "Close", "Volume", "VOL_AVG5",
    "SMA10D", "SMA25D", "SMA200D", "SMA10W", "SMA10M",
    "RSI", "MACD", "MACD_SIGNAL", "MACD_HIST", "ATR",
    "BuySignal", "SellSignal", "TotalSignal",
]

TOTAL_ROW_LABEL = "TOTAL"


def view_ticker(signals, ticker, rows=20, signals_only=False,
                start=None, end=None, columns=INSPECT_COLUMNS):
    """Return one ticker's indicator/signal table, most recent ``rows`` last.

    ``rows=None`` returns the whole history; ``signals_only=True`` keeps only days that fired.
    """
    if ticker not in signals:
        raise KeyError(f"{ticker!r} not loaded. Available: {sorted(signals)}")

    df = signals[ticker].loc[start:end, columns]
    if signals_only:
        df = df[df["TotalSignal"] != 0]
    return df if rows is None else df.tail(rows)


def signal_summary(signals_by_algo):
    """Per-ticker buy/sell counts for every algo, with a totals row appended.

    ``signals_by_algo`` maps algo name -> {ticker -> signal frame}.
    """
    counts = {}
    for algo_name, per_ticker in signals_by_algo.items():
        counts[f"{algo_name}_buy"] = {
            ticker: int(df["BuySignal"].sum()) for ticker, df in per_ticker.items()
        }
        counts[f"{algo_name}_sell"] = {
            ticker: int(df["SellSignal"].sum()) for ticker, df in per_ticker.items()
        }

    summary = pd.DataFrame(counts).fillna(0).astype(int).sort_index()
    summary.index.name = "ticker"

    totals = summary.sum().to_frame(TOTAL_ROW_LABEL).T
    return pd.concat([summary, totals])


def threshold_sweep(frames, spec, threshold_pairs):
    """Signal counts for one spec across several RSI threshold pairs."""
    rows = []
    for oversold, overbought in threshold_pairs:
        swept = with_thresholds(spec, oversold, overbought)
        signals = [add_signals(df, swept) for df in frames.values()]
        firing = sum(1 for df in signals if df["BuySignal"].any())
        rows.append({
            "algo": spec.name,
            "rsi_oversold": oversold,
            "rsi_overbought": overbought,
            "buy_signals": int(sum(df["BuySignal"].sum() for df in signals)),
            "sell_signals": int(sum(df["SellSignal"].sum() for df in signals)),
            "tickers_with_buy": f"{firing}/{len(signals)}",
        })
    return pd.DataFrame(rows)
