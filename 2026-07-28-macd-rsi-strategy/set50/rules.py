"""Signal rules.

Algos 1-3 share one shape - buy when price is above a short trend SMA while RSI is oversold,
sell when price is below a longer trend SMA while RSI is overbought, both confirmed by rising
volume. They differ only in which SMA guards the sell side and where the RSI thresholds sit,
so that logic lives here once and each algo module is just a spec.

Algo 4 has a different shape entirely (a MACD crossover, no SMA/RSI/volume terms), so specs
build their own signals via ``build_signals`` rather than sharing one function with flags.
Anything implementing the ``SignalSpec`` protocol drops into the notebook loop unchanged.
"""

from dataclasses import dataclass, replace
from typing import Protocol

import numpy as np
import pandas as pd

LONG_SIGNAL = 2
SHORT_SIGNAL = 1
NO_SIGNAL = 0

DEFAULT_BUY_LABEL = "buy signal"
DEFAULT_SELL_LABEL = "sell signal"

# An entry taken *at* a moving average sits right on the line, so a single close on the wrong
# side is noise rather than invalidation. Requiring two consecutive closes stops the exit
# firing on the bar after entry and collapsing the holding period it was meant to lengthen.
EXIT_CONFIRM_BARS = 2


def confirmed(condition: pd.Series, bars: int = EXIT_CONFIRM_BARS) -> pd.Series:
    """True once ``condition`` has held for ``bars`` consecutive rows."""
    return condition.rolling(bars).sum() >= bars


class SignalSpec(Protocol):
    """What the notebook, tables and charts need from any algo.

    The SMA and RSI members are here because the charts read them to decide which lines to
    emphasise and where to draw reference levels - an algo that ignores them entirely (algo 4)
    still reports them as None / conventional defaults.
    """

    name: str
    description: str
    buy_sma: str | None
    sell_sma: str | None
    rsi_oversold: int
    rsi_overbought: int
    buy_label: str
    sell_label: str

    def build_signals(self, df: pd.DataFrame) -> pd.DataFrame: ...


def assign_signals(df: pd.DataFrame, is_buy: pd.Series, is_sell: pd.Series,
                   exit_long: pd.Series, exit_short: pd.Series) -> pd.DataFrame:
    """Attach the entry and exit signal columns to a copy of ``df``.

    TotalSignal follows the reference notebook's convention: 2 = long entry, 1 = short entry.
    ExitLong / ExitShort are stored as ints because backtesting.py indicators must be numeric.
    """
    out = df.copy()
    out["BuySignal"] = is_buy
    out["SellSignal"] = is_sell
    out["TotalSignal"] = np.select(
        [is_buy, is_sell], [LONG_SIGNAL, SHORT_SIGNAL], default=NO_SIGNAL
    )
    out["ExitLong"] = exit_long.astype(int)
    out["ExitShort"] = exit_short.astype(int)
    return out


@dataclass(frozen=True)
class AlgoSpec:
    """A trend-SMA + RSI + volume rule. Frozen so a spec cannot be edited mid-run."""

    name: str
    description: str
    buy_sma: str
    sell_sma: str
    rsi_oversold: int
    rsi_overbought: int
    require_volume: bool = True
    buy_label: str = DEFAULT_BUY_LABEL
    sell_label: str = DEFAULT_SELL_LABEL

    @property
    def buy_rule(self) -> str:
        volume = " and Volume > VOL_AVG5" if self.require_volume else ""
        return f"Close > {self.buy_sma} and RSI < {self.rsi_oversold}{volume}"

    @property
    def sell_rule(self) -> str:
        volume = " and Volume > VOL_AVG5" if self.require_volume else ""
        return f"Close < {self.sell_sma} and RSI > {self.rsi_overbought}{volume}"

    def build_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        required = {self.buy_sma, self.sell_sma, "RSI", "VOL_AVG5", "Close", "Volume"}
        missing = sorted(required - set(df.columns))
        if missing:
            raise KeyError(f"{self.name}: frame is missing {missing}; run add_indicators first")

        is_volume_rising = df["Volume"] > df["VOL_AVG5"] if self.require_volume else True
        is_buy = (
            (df["Close"] > df[self.buy_sma])
            & (df["RSI"] < self.rsi_oversold)
            & is_volume_rising
        )
        is_sell = (
            (df["Close"] < df[self.sell_sma])
            & (df["RSI"] > self.rsi_overbought)
            & is_volume_rising
        )
        # A long was justified by price holding above buy_sma, so losing it invalidates the
        # trade; the mirror holds for shorts. This ties the hold to the entry's own horizon.
        exit_long = confirmed(df["Close"] < df[self.buy_sma])
        exit_short = confirmed(df["Close"] > df[self.sell_sma])
        return assign_signals(df, is_buy, is_sell, exit_long, exit_short)


def add_signals(df: pd.DataFrame, spec: SignalSpec) -> pd.DataFrame:
    """Return a new frame with BuySignal / SellSignal / TotalSignal for one spec."""
    return spec.build_signals(df)


def with_thresholds(spec: AlgoSpec, rsi_oversold: int, rsi_overbought: int) -> AlgoSpec:
    """Return a copy of ``spec`` with different RSI thresholds, for sensitivity sweeps."""
    return replace(spec, rsi_oversold=rsi_oversold, rsi_overbought=rsi_overbought)
