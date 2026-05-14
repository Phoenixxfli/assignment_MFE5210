# OOS Performance of Submitted Alpha

All performance numbers are calculated without transaction costs. Sharpe ratios are annualized.

## OOS Sharpe Summary

| submitted set | asset / universe | OOS range | number of factors | average individual Sharpe | composite / mega-alpha Sharpe | max signal correlation |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Batch A | not specified | not specified | 3 | 0.5500 | not specified | not specified |
| Batch B | not specified | not specified | 9 | -0.2456 | not specified | not specified |
| Batch C | not specified | not specified | 10 | 1.1360 | not specified | not specified |
| Batch D | not specified | not specified | 9 | 0.4829 | not specified | not specified |
| SA main continuous | SA主连 | 2025-09-30 to 2025-12-31 | 10 | 3.5146 | 0.488276 static / 0.105498 dynamic | not specified |
| dynamic_alphaforge_lite | BTC/USDT, Binance daily bars | 2024-12-08 to 2026-04-21 | 10 | -0.1100 equal-weight | 0.1055 dynamic | 0.424 |

## Individual OOS Sharpe Ratios

| submitted set | individual Sharpe ratios |
| --- | --- |
| Batch A | 0.88, 0.60, 0.17 |
| Batch B | -1.07, 0.24, 0.87, -0.46, -0.36, -0.51, -1.06, -0.07, 0.21 |
| Batch C | 2.00, 1.98, 1.90, 1.03, 0.88, 0.86, 0.84, 0.83, 0.60, 0.44 |
| Batch D | 1.0644, 0.8010, 0.7715, 0.4614, 0.4238, 0.4193, 0.2839, 0.0681, 0.0530 |
| SA main continuous | 6.0367, 5.1114, 4.1243, 3.7798, 3.6248, 3.6103, 3.4076, 1.9238, 1.7936, 1.7339 |

## SA Main Continuous Mega-Alpha

| portfolio | Sharpe | cost assumption | OOS range |
| --- | ---: | --- | --- |
| Static Mega-Alpha, equal-weight | 0.488276 | without cost | 2025-09-30 to 2025-12-31 |
| Dynamic Mega-Alpha, rolling IC/ICIR + Ridge | 0.105498 | without cost | 2025-09-30 to 2025-12-31 |

## dynamic_alphaforge_lite

| metric | value |
| --- | ---: |
| Sharpe | 0.1055 |
| Annual Return | 0.5505% |
| Annual Volatility | 11.8451% |
| Max Drawdown | -17.8353% |
| Win Rate | 51.92% |
| Asset | BTC/USDT, Binance daily bars |
| OOS range | 2024-12-08 to 2026-04-21 |
| Cost assumption | without transaction cost |
| Average Sharpe, equal-weight all 10 factors | -0.11 |
| Max pairwise signal correlation | 0.424 |

| factor | OOS Sharpe |
| --- | ---: |
| Momentum | 0.644 |
| DayOfWeek Seasonality | -1.365 |
| OBV Divergence | -0.034 |
| Return Autocorrelation | 0.217 |
| Hurst Exponent | -0.960 |
| Overnight Gap | 0.253 |
| Williams %R ROC | -0.393 |
| Intrabar CLV | -1.743 |
| Amihud Illiquidity | 0.594 |
| Volatility Regime | 1.688 |

The maximum pairwise signal correlation is 0.424, which satisfies the 0.50 correlation constraint.

