"""Backtest wiring.

Entries come from TotalSignal. Exits are governed by an ExitPolicy - see exits.py for why
there are two of them.
"""

import numpy as np
import pandas as pd
from backtesting import Backtest, Strategy

from .exits import ATR_EXIT, ExitPolicy
from .rules import LONG_SIGNAL, SHORT_SIGNAL

MAX_CONCURRENT_TRADES = 1

INITIAL_CASH = 1_000_000
COMMISSION = 0.001


def is_valid_price(price):
    """backtesting.py rejects any stop / target outside (0, inf)."""
    return np.isfinite(price) and price > 0


class MacdRsiStrategy(Strategy):
    size = ATR_EXIT.position_size
    sl_atr_coef = ATR_EXIT.sl_atr_coef
    tp_sl_ratio = ATR_EXIT.tp_sl_ratio
    exit_on_invalidation = ATR_EXIT.exit_on_invalidation
    long_only = ATR_EXIT.long_only
    long_trend_exit = ATR_EXIT.long_trend_exit
    exit_on_sell_signal = ATR_EXIT.exit_on_sell_signal
    trail_atr_coef = ATR_EXIT.trail_atr_coef
    trail_activate_atr = ATR_EXIT.trail_activate_atr
    max_trades = MAX_CONCURRENT_TRADES

    def init(self):
        super().init()
        self.signal = self.I(lambda: self.data.TotalSignal, name="TotalSignal")
        self.exit_long = self.I(lambda: self.data.ExitLong, name="ExitLong")
        self.exit_short = self.I(lambda: self.data.ExitShort, name="ExitShort")
        self.trend_exit_long = self.I(lambda: self.data.TrendExitLong, name="TrendExitLong")
        self.trend_exit_short = self.I(lambda: self.data.TrendExitShort, name="TrendExitShort")

    def next(self):
        super().next()

        # Long only: a sell signal is an exit, not a short entry.
        if self.long_only and self.exit_on_sell_signal and self.signal[-1] == SHORT_SIGNAL:
            self.position.close()

        # Invalidation exits run before entries so a position freed this bar can be replaced.
        if self.exit_on_invalidation:
            leave_long = self.trend_exit_long if self.long_trend_exit else self.exit_long
            leave_short = self.trend_exit_short if self.long_trend_exit else self.exit_short
            for trade in list(self.trades):
                if trade.is_long and leave_long[-1]:
                    trade.close()
                elif not trade.is_long and leave_short[-1]:
                    trade.close()

        atr = self.data.ATR[-1]
        if self.trail_atr_coef and is_valid_price(atr):
            self._trail_stops(atr)

        if len(self.trades) >= self.max_trades:
            return

        if not is_valid_price(atr):
            return

        close = self.data.Close[-1]
        stop_distance = self.sl_atr_coef * atr

        if self.signal[-1] == LONG_SIGNAL:
            self._enter(long=True, stop=close - stop_distance,
                        target=close + stop_distance * self.tp_sl_ratio
                        if self.tp_sl_ratio else None)

        elif self.signal[-1] == SHORT_SIGNAL and not self.long_only:
            self._enter(long=False, stop=close + stop_distance,
                        target=close - stop_distance * self.tp_sl_ratio
                        if self.tp_sl_ratio else None)

    def _trail_stops(self, atr):
        """Ratchet each open trade's stop toward the best price seen since it opened.

        The stop only ever moves in the trade's favour, so this locks in part of the peak
        instead of waiting for a slow trend break to hand the whole move back.
        """
        distance = self.trail_atr_coef * atr
        activation = self.trail_activate_atr * atr

        for trade in self.trades:
            bars_held = len(self.data) - trade.entry_bar
            if bars_held < 1:
                continue

            if trade.is_long:
                best = self.data.High[-bars_held:].max()
                if best - trade.entry_price < activation:
                    continue
                new_stop = best - distance
                if is_valid_price(new_stop) and (trade.sl is None or new_stop > trade.sl):
                    trade.sl = new_stop
            else:
                best = self.data.Low[-bars_held:].min()
                if trade.entry_price - best < activation:
                    continue
                new_stop = best + distance
                if is_valid_price(new_stop) and (trade.sl is None or new_stop < trade.sl):
                    trade.sl = new_stop

    def _enter(self, long, stop, target):
        if not is_valid_price(stop):
            return
        if target is not None and not is_valid_price(target):
            return

        order = self.buy if long else self.sell
        order(sl=stop, tp=target, size=self.size)


def run_backtest(df, policy: ExitPolicy = ATR_EXIT, cash=INITIAL_CASH, commission=COMMISSION):
    """Run one ticker under one algo's signals and one exit policy. Returns ``(stats, bt)``."""
    bt = Backtest(df.dropna(subset=["ATR"]), MacdRsiStrategy, cash=cash, commission=commission)
    stats = bt.run(
        size=policy.position_size,
        sl_atr_coef=policy.sl_atr_coef,
        tp_sl_ratio=policy.tp_sl_ratio,
        exit_on_invalidation=policy.exit_on_invalidation,
        long_only=policy.long_only,
        long_trend_exit=policy.long_trend_exit,
        exit_on_sell_signal=policy.exit_on_sell_signal,
        trail_atr_coef=policy.trail_atr_coef,
        trail_activate_atr=policy.trail_activate_atr,
    )
    return stats, bt


def deployed_return_pct(trades: pd.DataFrame) -> float:
    """Compounded return on capital actually deployed, independent of position sizing.

    The headline Return [%] is a whole-account figure, and the account sits 85-98% idle, so it
    understates what the rule itself did. This compounds each trade's own return instead.
    """
    if trades.empty:
        return 0.0
    return float((np.prod(1 + trades["ReturnPct"]) - 1) * 100)
