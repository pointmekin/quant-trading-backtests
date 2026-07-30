"""Algo 3 - loosened RSI, sell guarded by the 200-day SMA.

Differs from algo 2 only in the sell-side SMA, and from algo 1 only in the RSI thresholds, so
the two comparisons each isolate a single variable.
"""

from .rules import AlgoSpec

ALGO3 = AlgoSpec(
    name="algo3",
    description="SMA10D buy / SMA200D sell with loosened 40-60 RSI",
    buy_sma="SMA10D",
    sell_sma="SMA200D",
    rsi_oversold=40,
    rsi_overbought=60,
)
