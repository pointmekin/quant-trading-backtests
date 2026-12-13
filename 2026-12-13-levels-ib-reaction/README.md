# Levels + Initial Balance reaction strategy

Source: [the YouTube video](http://www.youtube.com/watch?v=LfSeAMzKjwM) "my trading strategy is boring, but it made me $100,000 in 2 months".

Report: [levels_ib_reaction_backtest.ipynb](levels_ib_reaction_backtest.ipynb). Section 9 has the verdict.

## Verdict

The written rules do not make a profit as a mechanical system.

Data: 1-minute bars, January 2023 to December 2026. 1R is a fixed risk of $200 per trade.

| | NQ, New York | Gold, Asia | Gold, New York |
|---|---|---|---|
| Trades | 366 | 800 | 313 |
| Win rate | 35 % | 37 % | 35 % |
| Expectancy after costs | -0.09R | -0.04R | -0.13R |
| Total after costs | -33R (-$6.5k) | -29R (-$5.8k) | -40R (-$8.0k) |
| Expectancy before costs | -0.04R | +0.14R | 0.00R |
| Better than random direction | no (p = 0.54) | yes (p = 0.01) | no (p = 0.45) |

## Findings

- NQ and Gold in the New York session have no edge.
- Gold in the Asia session has a small edge before costs (t = 2.7). Most of it comes from the failed-auction long.
- Costs remove that edge. The median stop is about $2.5, so commission and slippage cost 0.12R to 0.17R per trade.
- The confluence filter from the video does not improve the trades.
- The best Gold New York settings gave +0.13R in 2023-24 and -0.21R in 2025-26. This is overfit.
- Each version passes a $50k prop evaluation less often than a control with zero edge.

## Limits

- The test measures the written rules, not the judgement of a trader.
- The data source is Dukascopy: the Nasdaq-100 CFD for NQ and spot gold for GC.
- Gold tick volume is a weak substitute for real volume. The gold volume-profile levels are approximate.
- One lead needs a test on new data: the Gold Asia failed-auction long with a 2R minimum target gave +0.54R per trade. The sample is only 35 trades (t = 1.8), selected from many tests.

## Run

The `data/` cache is not in git. The notebook downloads the data again if the folder is missing. A full run takes about 30 minutes.
