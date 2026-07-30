"""Interactive Plotly charts, rendered on demand.

50 tickers x 3 algos is 150 possible figures at roughly 0.3 MB each, so the notebook renders
only a small sample and calls this per ticker for anything else.
"""

import pandas as pd
import plotly.graph_objects as go
from plotly.graph_objects import Figure
from plotly.subplots import make_subplots

from .indicators import SMA_COLUMNS
from .rules import SignalSpec

DEFAULT_MONTHS = 24


def _add_trades(fig: Figure, trades: pd.DataFrame, start) -> None:
    """Draw each trade as an entry->exit segment, green if profitable, red if not.

    Wins and losses go into one trace each with None breaks between segments, so 500 trades
    stay two traces rather than 500.
    """
    visible = trades[trades["ExitTime"] >= start]
    if visible.empty:
        return

    for is_win, colour, label in ((True, "green", "winning trade"), (False, "red", "losing trade")):
        subset = visible[(visible["PnL"] > 0) == is_win]
        if subset.empty:
            continue

        xs, ys = [], []
        for _, trade in subset.iterrows():
            xs += [trade["EntryTime"], trade["ExitTime"], None]
            ys += [trade["EntryPrice"], trade["ExitPrice"], None]

        fig.add_trace(
            go.Scatter(x=xs, y=ys, mode="lines+markers", name=label,
                       line=dict(color=colour, width=1.5, dash="dot"),
                       marker=dict(size=7, symbol="circle-open", color=colour),
                       legendgroup=label, hovertemplate="%{y:.2f}<extra></extra>"),
            row=1, col=1,
        )


def plot_ticker(ticker: str, df: pd.DataFrame, spec: SignalSpec,
                months: int = DEFAULT_MONTHS, trades: pd.DataFrame | None = None) -> Figure:
    """Price + SMAs + signals, RSI, and MACD for one ticker under one algo."""
    start = df.index.max() - pd.DateOffset(months=months)
    dfp = df.loc[df.index >= start]

    fig = make_subplots(
        rows=3, cols=1, shared_xaxes=True,
        row_heights=[0.55, 0.225, 0.225], vertical_spacing=0.03,
        subplot_titles=(f"{ticker} price & SMAs", "RSI", "MACD"),
    )

    fig.add_trace(
        go.Candlestick(
            x=dfp.index, open=dfp["Open"], high=dfp["High"],
            low=dfp["Low"], close=dfp["Close"], name="price",
        ),
        row=1, col=1,
    )

    # The SMAs this algo trades on are drawn heavier than the context lines. An algo that
    # trades off none of them (algo 4) has nothing to emphasise, so they all stay uniform.
    traded_smas = {sma for sma in (spec.buy_sma, spec.sell_sma) if sma}
    for column in SMA_COLUMNS:
        is_traded = column in traded_smas
        fig.add_trace(
            go.Scatter(x=dfp.index, y=dfp[column], name=column, mode="lines",
                       line=dict(width=2.5 if is_traded else 1),
                       opacity=1.0 if is_traded or not traded_smas else 0.45),
            row=1, col=1,
        )

    buys = dfp[dfp["BuySignal"]]
    sells = dfp[dfp["SellSignal"]]
    fig.add_trace(
        go.Scatter(x=buys.index, y=buys["Low"] * 0.98, name=spec.buy_label, mode="markers",
                   marker=dict(symbol="triangle-up", size=12, color="green")),
        row=1, col=1,
    )
    fig.add_trace(
        go.Scatter(x=sells.index, y=sells["High"] * 1.02, name=spec.sell_label, mode="markers",
                   marker=dict(symbol="triangle-down", size=12, color="red")),
        row=1, col=1,
    )

    if trades is not None and not trades.empty:
        _add_trades(fig, trades, dfp.index.min())

    fig.add_trace(go.Scatter(x=dfp.index, y=dfp["RSI"], name="RSI", mode="lines"), row=2, col=1)
    fig.add_hline(y=spec.rsi_overbought, line=dict(color="red", dash="dot"), row=2, col=1)
    fig.add_hline(y=spec.rsi_oversold, line=dict(color="green", dash="dot"), row=2, col=1)

    fig.add_trace(
        go.Bar(x=dfp.index, y=dfp["MACD_HIST"], name="MACD hist", marker_color="grey"),
        row=3, col=1,
    )
    fig.add_trace(go.Scatter(x=dfp.index, y=dfp["MACD"], name="MACD", mode="lines"), row=3, col=1)
    fig.add_trace(
        go.Scatter(x=dfp.index, y=dfp["MACD_SIGNAL"], name="MACD signal", mode="lines"),
        row=3, col=1,
    )

    fig.update_layout(
        height=850,
        title=f"{ticker} — {spec.name}: {spec.description}",
        xaxis_rangeslider_visible=False, hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig
