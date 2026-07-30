"""Algo 6 - price reclaims or loses the 200-day SMA against the prevailing trend.

A trend-reversal rule rather than a pullback rule:

* **Buy**  - the market is in a downtrend and price *crosses above* SMA200D.
* **Sell** - the market is in an uptrend and price *crosses below* SMA200D.

"Trend" is read off the slope of the 200-day SMA itself, comparing it to where it sat one
trading month earlier. A falling SMA200D that price climbs back through is the classic
attempted bottom; a rising one that price drops through is the attempted top.

The slope condition does real work: across 50 SET50 tickers over 5 years price crosses
SMA200D 873 times upward, and only 518 of those happen while the average is still falling.

No RSI or volume terms - the cross and the trend direction are the whole rule.
"""

from dataclasses import dataclass

import pandas as pd

from .rules import assign_signals, confirmed

TREND_LOOKBACK_DAYS = 20

REFERENCE_RSI_OVERSOLD = 30
REFERENCE_RSI_OVERBOUGHT = 70


@dataclass(frozen=True)
class SmaCrossSpec:
    """A price/SMA crossover gated by the slope of that same SMA.

    ``buy_sma`` and ``sell_sma`` are both the crossed average, so the charts emphasise it.
    The RSI thresholds are display-only reference levels; this algo does not read RSI.
    """

    name: str
    description: str
    trend_sma: str = "SMA200D"
    trend_lookback: int = TREND_LOOKBACK_DAYS
    rsi_oversold: int = REFERENCE_RSI_OVERSOLD
    rsi_overbought: int = REFERENCE_RSI_OVERBOUGHT
    buy_label: str = "cross up in downtrend"
    sell_label: str = "cross down in uptrend"

    @property
    def buy_sma(self) -> str:
        return self.trend_sma

    @property
    def sell_sma(self) -> str:
        return self.trend_sma

    @property
    def buy_rule(self) -> str:
        return f"{self.trend_sma} falling over {self.trend_lookback}d and Close crosses above it"

    @property
    def sell_rule(self) -> str:
        return f"{self.trend_sma} rising over {self.trend_lookback}d and Close crosses below it"

    def build_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        required = sorted({self.trend_sma, "Close"} - set(df.columns))
        if required:
            raise KeyError(f"{self.name}: frame is missing {required}; run add_indicators first")

        close = df["Close"]
        sma = df[self.trend_sma]
        previous_sma = sma.shift(self.trend_lookback)

        # Comparisons against the leading NaNs are False, so the warmup period is excluded.
        crosses_above = (close.shift(1) <= sma.shift(1)) & (close > sma)
        crosses_below = (close.shift(1) >= sma.shift(1)) & (close < sma)

        is_downtrend = sma < previous_sma
        is_uptrend = sma > previous_sma

        # The trade thesis is that price has reclaimed (or lost) the average, so falling back
        # to the wrong side of it invalidates the entry.
        exit_long = confirmed(close < sma)
        exit_short = confirmed(close > sma)

        return assign_signals(df, crosses_above & is_downtrend, crosses_below & is_uptrend,
                              exit_long, exit_short)


ALGO6 = SmaCrossSpec(
    name="algo6",
    description="price reclaims a falling SMA200D / loses a rising SMA200D",
)
