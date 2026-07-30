"""Exit policies.

The original policy closes trades on a 2xATR stop with a 1.5R target. That produced a realized
payoff of ~1.45, which needs a 40.7% win rate to break even against actual win rates of 33-40%,
and a 13-18 day median hold against entry signals built on 200-day and 10-week averages.

The trend policy addresses those directly: a wider stop so ordinary retracements do not close
the position, no take-profit so winners are not truncated, and an exit when the signal that
justified the entry is invalidated - so the holding period is set by the thesis rather than by
a fixed ATR distance.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExitPolicy:
    """How a trade is closed. ``tp_sl_ratio=None`` means no take-profit at all.

    ``long_only`` turns sell signals into *exits* rather than short entries. That matters here
    because the rules are short-heavy - algo1 is 97% sell signals - while shorting individual
    Thai equities is impractical for most retail accounts and carries a borrow cost this
    backtest does not model. Long-only is therefore the tradeable subset.
    """

    name: str
    description: str
    sl_atr_coef: float
    tp_sl_ratio: float | None
    exit_on_invalidation: bool
    position_size: float = 0.1
    long_only: bool = False
    # False: invalidation is measured against the SMA that triggered the entry (so a rule
    # entered off SMA10D also exits off SMA10D, closing within days). True: measured against
    # the long-horizon SMA200D instead, so the hold matches a long-term thesis.
    long_trend_exit: bool = False
    # Sell signals fire constantly on some rules (algo3 has 1179), which chops a long-term
    # hold short. False lets the trend exit alone decide when to leave.
    exit_on_sell_signal: bool = True
    # Chandelier trailing stop: ratchet the stop to (highest high since entry - N x ATR).
    # Without one, waiting for a slow trend break gives the whole move back - algo3 longs
    # peaked at +15.99% on average and realised -0.94%, capturing 0% of the peak at the median.
    trail_atr_coef: float | None = None
    # Only start trailing once the trade has run this far in its favour. Trailing from bar one
    # drags holds back down to ~7 bars; waiting lets the position breathe first, which keeps
    # holds long *and* roughly doubles the share of the peak that is kept.
    trail_activate_atr: float = 0.0


ATR_EXIT = ExitPolicy(
    name="atr",
    description="2xATR stop, 1.5R target (original)",
    sl_atr_coef=2.0,
    tp_sl_ratio=1.5,
    exit_on_invalidation=False,
)

TREND_EXIT = ExitPolicy(
    name="trend",
    description="3.5xATR stop, no target, exit when the entry signal is invalidated",
    sl_atr_coef=3.5,
    tp_sl_ratio=None,
    exit_on_invalidation=True,
)

ATR_LONG_EXIT = ExitPolicy(
    name="atr_long",
    description="long only; 2xATR stop, 1.5R target, sell signal closes the long",
    sl_atr_coef=2.0,
    tp_sl_ratio=1.5,
    exit_on_invalidation=False,
    long_only=True,
)

TREND_LONG_EXIT = ExitPolicy(
    name="trend_long",
    description="long only; 3.5xATR stop, no target, exits on sell signal or invalidation",
    sl_atr_coef=3.5,
    tp_sl_ratio=None,
    exit_on_invalidation=True,
    long_only=True,
)

HOLD_LONG_EXIT = ExitPolicy(
    name="hold_long",
    description="long only; 6xATR stop, no target, holds until price loses SMA200D",
    sl_atr_coef=6.0,
    tp_sl_ratio=None,
    exit_on_invalidation=True,
    long_only=True,
    long_trend_exit=True,
    exit_on_sell_signal=False,
)

PEAK_LONG_EXIT = ExitPolicy(
    name="peak_long",
    description="long only; holds until SMA200D breaks, but ratchets a 3xATR trail once +5xATR",
    sl_atr_coef=6.0,
    tp_sl_ratio=None,
    exit_on_invalidation=True,
    long_only=True,
    long_trend_exit=True,
    exit_on_sell_signal=False,
    trail_atr_coef=3.0,
    trail_activate_atr=5.0,
)

ALL_EXIT_POLICIES = (ATR_EXIT, TREND_EXIT, ATR_LONG_EXIT, TREND_LONG_EXIT,
                     HOLD_LONG_EXIT, PEAK_LONG_EXIT)
