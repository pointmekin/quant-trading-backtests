"""MACD + RSI strategy variants backtested across the SET50."""

from .algo1 import ALGO1
from .algo2 import ALGO2
from .algo3 import ALGO3
from .algo4 import ALGO4, MacdCrossSpec
from .algo5 import ALGO5
from .algo6 import ALGO6, SmaCrossSpec
from .backtest import MacdRsiStrategy, deployed_return_pct, run_backtest
from .data import load_universe
from .exits import (ALL_EXIT_POLICIES, ATR_EXIT, ATR_LONG_EXIT, HOLD_LONG_EXIT, PEAK_LONG_EXIT, TREND_EXIT,
                    TREND_LONG_EXIT,
                    ExitPolicy)
from .indicators import add_indicators
from .plotting import plot_ticker
from .rules import AlgoSpec, SignalSpec, add_signals, with_thresholds
from .tables import signal_summary, threshold_sweep, view_ticker
from .tickers import SET50_TICKERS

ALL_ALGOS = (ALGO1, ALGO2, ALGO3, ALGO4, ALGO5, ALGO6)

# Only the RSI-threshold algos can be swept; algos 4 and 6 have no thresholds to vary.
SWEEPABLE_ALGOS = (ALGO2, ALGO3, ALGO5)

__all__ = [
    "ALGO1", "ALGO2", "ALGO3", "ALGO4", "ALGO5", "ALGO6", "ALL_ALGOS", "ALL_EXIT_POLICIES",
    "ATR_EXIT", "ATR_LONG_EXIT", "HOLD_LONG_EXIT", "PEAK_LONG_EXIT", "TREND_EXIT", "TREND_LONG_EXIT", "SWEEPABLE_ALGOS", "AlgoSpec", "ExitPolicy", "MacdCrossSpec",
    "MacdRsiStrategy", "SET50_TICKERS", "SignalSpec", "SmaCrossSpec", "add_indicators",
    "add_signals", "deployed_return_pct", "load_universe", "plot_ticker", "run_backtest",
    "signal_summary", "threshold_sweep", "view_ticker", "with_thresholds",
]
