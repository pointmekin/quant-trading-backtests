"""Algo 1 - the original README rules.

Kept verbatim as the baseline. The strict 30/70 thresholds mean this almost never fires: the
buy leg needs price above its 10-day average *and* RSI deeply oversold at the same moment,
which measured 2 occurrences across 10 tickers over 5 years.
"""

from .rules import AlgoSpec

ALGO1 = AlgoSpec(
    name="algo1",
    description="README baseline: SMA10D / SMA200D with strict 30-70 RSI",
    buy_sma="SMA10D",
    sell_sma="SMA200D",
    rsi_oversold=30,
    rsi_overbought=70,
)
