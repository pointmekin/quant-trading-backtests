"""Algo 5 - buy oversold dips *inside* a long-term uptrend.

Same shape as algos 1-3, but the buy leg is guarded by the 200-day SMA instead of the 10-day.
That removes the near-contradiction that makes algo 1 degenerate: price above its 200-day
average while RSI is oversold is an ordinary pullback-in-an-uptrend, not a rarity.

Its sell leg is *identical* to algo 2's, so **algo 5 vs algo 2 isolates the buy-side SMA**
(SMA200D vs SMA10D) exactly, the same way algo 2 vs algo 3 isolates the sell-side one.

Thresholds are 40/60 to match algos 2 and 3 so those comparisons stay controlled. At the
stricter 30/70 the buy leg still works well (42 signals across 19 of 50 tickers) but the sell
leg dies completely - `Close < SMA10W` while RSI > 65 does not happen on this universe, the
same SMA10W starvation documented in algo2.py.
"""

from .rules import AlgoSpec

ALGO5 = AlgoSpec(
    name="algo5",
    description="SMA200D buy / SMA10W sell with 40-60 RSI",
    buy_sma="SMA200D",
    sell_sma="SMA10W",
    rsi_oversold=40,
    rsi_overbought=60,
)
