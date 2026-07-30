"""Algo 4 - MACD crossover confirmed by an RSI extreme.

A bullish signal is the MACD line crossing above its signal line *while RSI(14) is oversold*;
a bearish signal is it crossing below *while RSI is overbought*. The crossover is detected via
the sign flip of the histogram (MACD - signal), which is the same event and is what
``backtests/macd strategy/macd-march-2024-by-ticker.ipynb`` used.

Unlike algos 1-3 there is **no volume filter** and no SMA trend filter - momentum turn plus RSI
extreme is the whole rule. The RSI confirmation is a heavy cut: across 50 SET50 tickers over
5 years the bare crossover fires 2276 times, and requiring RSI < 30 / > 70 alongside it leaves
28 buys and 22 sells.

Charts still draw every SMA for context; this algo does not trade off them, so no SMA line is
emphasised.
"""

from dataclasses import dataclass

import pandas as pd

from .rules import assign_signals

RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70


@dataclass(frozen=True)
class MacdCrossSpec:
    """A MACD crossover gated by RSI.

    ``buy_sma`` / ``sell_sma`` are None because no SMA gates this algo; the charts read them
    only to decide which lines to draw heavier.
    """

    name: str
    description: str
    rsi_oversold: int = RSI_OVERSOLD
    rsi_overbought: int = RSI_OVERBOUGHT
    buy_sma: str | None = None
    sell_sma: str | None = None
    buy_label: str = "bullish MACD cross"
    sell_label: str = "bearish MACD cross"

    @property
    def buy_rule(self) -> str:
        return f"MACD crosses above signal and RSI < {self.rsi_oversold} (no volume filter)"

    @property
    def sell_rule(self) -> str:
        return f"MACD crosses below signal and RSI > {self.rsi_overbought} (no volume filter)"

    def build_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        required = sorted({"MACD_HIST", "RSI"} - set(df.columns))
        if required:
            raise KeyError(f"{self.name}: frame is missing {required}; run add_indicators first")

        histogram = df["MACD_HIST"]
        previous = histogram.shift(1)
        rsi = df["RSI"]

        # Comparisons against the leading NaN are False, so the warmup period is excluded.
        crosses_up = (previous < 0) & (histogram > 0)
        crosses_down = (previous > 0) & (histogram < 0)

        is_buy = crosses_up & (rsi < self.rsi_oversold)
        is_sell = crosses_down & (rsi > self.rsi_overbought)

        # There is no SMA to invalidate against, so a long is invalidated by the momentum
        # turning back over - the opposite crossover, without the RSI condition.
        return assign_signals(df, is_buy, is_sell, crosses_down, crosses_up)


ALGO4 = MacdCrossSpec(
    name="algo4",
    description="MACD crossover confirmed by RSI(14) 30/70, no volume filter",
    buy_label="bullish cross + oversold",
    sell_label="bearish cross + overbought",
)
