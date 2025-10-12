# FVG Confirmation Strategy Plan

## Original Strategy

1.  Use the 5m timeframe.
2.  Identify Fair Value Gaps (FVGs).
3.  Wait for price to retrace to the FVG, respect it, and close in the intended direction.
4.  Enter on the next candle.
5.  Set SL at the high/low of the signal candle and TP at a 2:1 ratio.

## Analysis of Initial Results

The initial strategy generates a high number of trades with a low win rate. The Stop Loss is too tight, causing many trades to be stopped out by normal market volatility before they have a chance to play out.

## Proposed Improvements

To improve the strategy's performance, we will focus on increasing signal quality and using a more robust Stop Loss placement.

1.  **Add a Trend Filter:**
    *   We will introduce a 200-period Exponential Moving Average (EMA) to define the long-term trend.
    *   **Buy signals** (from bullish FVGs) will only be considered if the closing price is **above** the 200 EMA.
    *   **Sell signals** (from bearish FVGs) will only be considered if the closing price is **below** the 200 EMA.
    *   This ensures we are trading with the trend, which should increase the probability of success.

2.  **Improve Stop Loss Placement:**
    *   The Stop Loss will be moved from the signal candle's wick to the other side of the Fair Value Gap.
    *   For a **sell trade**, the SL will be placed at the **top** of the bearish FVG.
    *   For a **buy trade**, the SL will be placed at the **bottom** of the bullish FVG.
    *   This provides the trade more room to breathe and is logically consistent, as the trade idea is invalidated if the entire FVG is reclaimed by price.
    *   The Take Profit will remain a multiple of the new, wider Stop Loss distance. We can optimize the TP/SL ratio.
