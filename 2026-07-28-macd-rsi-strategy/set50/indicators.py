"""Technical indicators shared by every algo.

The 10W and 10M SMAs are computed on resampled closes and shifted one period before being
mapped back onto the daily index, so a given day only ever sees *completed* weeks / months and
no future information leaks into the signal.
"""

import pandas as pd
import pandas_ta as ta

from .rules import confirmed

SMA_DAILY_LENGTHS = (10, 25, 200)
SMA_WEEKLY_LENGTH = 10
SMA_MONTHLY_LENGTH = 10

RSI_LENGTH = 14
ATR_LENGTH = 14
VOLUME_LOOKBACK = 5

WEEKLY_RULE = "W-FRI"
MONTHLY_RULE = "ME"

SMA_COLUMNS = ["SMA10D", "SMA25D", "SMA200D", "SMA10W", "SMA10M"]

# Basis for the long-horizon exit, independent of whichever SMA triggered the entry.
LONG_TREND_SMA = "SMA200D"


def resampled_sma(close, rule, length):
    """SMA of a lower-frequency close, reindexed onto the daily index without lookahead."""
    periodic = close.resample(rule).last().rolling(length).mean().shift(1)
    return periodic.reindex(close.index, method="ffill")


def add_indicators(df):
    """Return a new frame with every indicator column appended."""
    out = df.copy()
    close = out["Close"]

    for length in SMA_DAILY_LENGTHS:
        out[f"SMA{length}D"] = close.rolling(length).mean()

    out[f"SMA{SMA_WEEKLY_LENGTH}W"] = resampled_sma(close, WEEKLY_RULE, SMA_WEEKLY_LENGTH)
    out[f"SMA{SMA_MONTHLY_LENGTH}M"] = resampled_sma(close, MONTHLY_RULE, SMA_MONTHLY_LENGTH)

    out["RSI"] = ta.rsi(close, length=RSI_LENGTH)

    macd = ta.macd(close)
    out["MACD"] = macd["MACD_12_26_9"]
    out["MACD_SIGNAL"] = macd["MACDs_12_26_9"]
    out["MACD_HIST"] = macd["MACDh_12_26_9"]

    out["ATR"] = ta.atr(out["High"], out["Low"], close, length=ATR_LENGTH)

    # Previous 5 days only, so the average never includes the day being tested.
    out["VOL_AVG5"] = out["Volume"].shift(1).rolling(VOLUME_LOOKBACK).mean()

    # A long-horizon exit basis that does not depend on which SMA triggered the entry. Tying
    # the exit to the entry SMA means a rule entered off SMA10D also exits off SMA10D, which
    # closes trades within days no matter how wide the stop is.
    #
    # These are *transitions*, not states: the bar the price first confirms below the average,
    # having been above it. As a state it would already be true for a pullback entry taken
    # below SMA200D and would close that trade the very next bar.
    below = confirmed(close < out[LONG_TREND_SMA])
    above = confirmed(close > out[LONG_TREND_SMA])
    out["TrendExitLong"] = (below & ~below.shift(1, fill_value=False)).astype(int)
    out["TrendExitShort"] = (above & ~above.shift(1, fill_value=False)).astype(int)

    return out
