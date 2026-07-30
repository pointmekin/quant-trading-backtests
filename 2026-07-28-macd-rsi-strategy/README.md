# Technal indicators to use

Data needed

SMA: 10D, 25D, 200D, 10W, 10M

RSI

MACD LINE
MACD Signal
MACD Hist

# Rules

Buy condition

Market price > SMA10D and oversold (RSI < 30) with increasing volume

Volume has to be higher than the average of the last 5 days

Sell condition

Market price < SMA200D and overbought (RSI > 70) with increasing volume

Volume has to be higher than the average of the last 5 days


# Ticker candidates

SET100 stocks

Use tickers from Yahoo finacne.


# Implementation

Refer to the exisitng implementation in "backtests/macd strategy/macd-march-2024-by-ticker.ipynb"

Fetch the data form yfinance for selected SET100 tickets. let's try 10 tickets for now.

Apply the technical signals according to the rules.

Plot the signals in an interactive charts using Plotly for each ticker

Use Backtesitng library to simulate the backtest.

