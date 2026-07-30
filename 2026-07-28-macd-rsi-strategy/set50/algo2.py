"""Algo 2 - loosened RSI, sell guarded by the 10-week SMA.

Note the sell leg is structurally thin: the 10-week SMA tracks price closely, so being below
it while RSI is above 60 is rare (13 occurrences across a 15-ticker sample over 5 years, and
zero above RSI 65). Algo 2 is effectively long-only. This is reported rather than tuned away -
compare against algo 3, which differs only in using the 200-day SMA on the sell side.
"""

from .rules import AlgoSpec

ALGO2 = AlgoSpec(
    name="algo2",
    description="SMA10D buy / SMA10W sell with loosened 40-60 RSI",
    buy_sma="SMA10D",
    sell_sma="SMA10W",
    rsi_oversold=40,
    rsi_overbought=60,
)
