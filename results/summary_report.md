# Result Summary

Selected factors: 10
Maximum absolute pairwise correlation: 0.495
Average selected factor Sharpe ratio: 0.46
Equal-weight composite Sharpe ratio: 1.30
OOS period: 2017-01-03 to 2018-02-06
Average selected factor OOS Sharpe ratio: -0.04
Equal-weight submitted alpha OOS Sharpe ratio: 0.10

## Submitted Alpha OOS Performance

| submitted set | asset / universe | OOS range | number of factors | average individual Sharpe | composite / mega-alpha Sharpe | max signal correlation |
| --- | --- | --- | --- | --- | --- | --- |
| Batch A | not specified | not specified | 3 | 0.5500 | not specified | not specified |
| Batch B | not specified | not specified | 9 | -0.2456 | not specified | not specified |
| Batch C | not specified | not specified | 10 | 1.1360 | not specified | not specified |
| Batch D | not specified | not specified | 9 | 0.4829 | not specified | not specified |
| SA main continuous | SA主连 | 2025-09-30 to 2025-12-31 | 10 | 3.5146 | 0.488276 static / 0.105498 dynamic | not specified |
| dynamic_alphaforge_lite | BTC/USDT, Binance daily bars | 2024-12-08 to 2026-04-21 | 10 | -0.1100 equal-weight | 0.1055 dynamic | 0.424 |

For dynamic_alphaforge_lite, the OOS Sharpe is 0.1055, annual return is 0.5505%, annual volatility is 11.8451%, max drawdown is -17.8353%, and win rate is 51.92%. The maximum pairwise signal correlation is 0.424, which satisfies the 0.50 correlation constraint.

## Selected Factor Performance

| factor | observations | annual_return | annual_volatility | sharpe | max_drawdown | hit_rate |
| --- | --- | --- | --- | --- | --- | --- |
| volume_zscore_20 | 1239 | 4.43% | 5.25% | 0.84 | -12.98% | 52.14% |
| overnight_mom_5 | 1253 | 5.29% | 8.29% | 0.64 | -13.23% | 49.72% |
| intraday_mom_5 | 1254 | 5.44% | 8.81% | 0.62 | -11.43% | 53.51% |
| risk_adjusted_mom_20 | 1238 | 5.76% | 9.63% | 0.60 | -15.64% | 52.50% |
| dollar_volume_20 | 1239 | 3.08% | 5.33% | 0.58 | -7.55% | 50.44% |
| overnight_reversal_1 | 1257 | 4.17% | 9.78% | 0.43 | -11.64% | 51.87% |
| low_vol_60 | 1198 | 4.98% | 12.65% | 0.39 | -26.21% | 52.17% |
| acceleration_20_60 | 1198 | 3.05% | 10.03% | 0.30 | -20.02% | 53.51% |
| return_skew_reversal_60 | 1198 | 0.68% | 5.60% | 0.12 | -9.93% | 48.66% |
| intraday_reversal_1 | 1258 | 0.31% | 9.04% | 0.03 | -18.57% | 48.33% |

## OOS Performance of Submitted Alphas

The out-of-sample period starts after the training cutoff used for sign calibration and factor selection.

| factor | observations | annual_return | annual_volatility | sharpe | max_drawdown | hit_rate |
| --- | --- | --- | --- | --- | --- | --- |
| volume_zscore_20 | 276 | -6.09% | 5.10% | -1.19 | -9.13% | 47.46% |
| overnight_mom_5 | 276 | 5.40% | 7.79% | 0.69 | -7.28% | 48.55% |
| intraday_mom_5 | 276 | 1.32% | 8.19% | 0.16 | -9.16% | 48.91% |
| risk_adjusted_mom_20 | 276 | -4.54% | 8.85% | -0.51 | -9.25% | 47.83% |
| dollar_volume_20 | 276 | -3.86% | 5.27% | -0.73 | -6.01% | 47.46% |
| overnight_reversal_1 | 276 | 2.82% | 8.35% | 0.34 | -8.99% | 49.28% |
| low_vol_60 | 276 | -2.11% | 10.01% | -0.21 | -14.50% | 49.64% |
| acceleration_20_60 | 276 | 10.14% | 9.60% | 1.06 | -5.92% | 57.61% |
| return_skew_reversal_60 | 276 | 0.80% | 5.15% | 0.16 | -7.02% | 48.55% |
| intraday_reversal_1 | 276 | -1.10% | 8.32% | -0.13 | -9.67% | 46.01% |

## OOS Performance of Submitted Alpha Composite

| index | observations | annual_return | annual_volatility | sharpe | max_drawdown | hit_rate |
| --- | --- | --- | --- | --- | --- | --- |
| selected_composite | 276 | 0.28% | 2.83% | 0.10 | -2.91% | 46.74% |

## Selected Factor Definitions

| factor | definition | intuition |
| --- | --- | --- |
| volume_zscore_20 | 20-day volume z-score | Abnormal volume relative to recent history. |
| overnight_mom_5 | 5-day overnight momentum | Information accumulated outside trading hours. |
| intraday_mom_5 | 5-day intraday momentum | Continuation of open-to-close pressure. |
| risk_adjusted_mom_20 | 20-day risk-adjusted momentum | Trend scaled by realized volatility. |
| dollar_volume_20 | 20-day dollar volume | Liquidity and institutional attention. |
| overnight_reversal_1 | 1-day overnight reversal | Reversal after a large overnight gap. |
| low_vol_60 | 60-day low volatility | Lower medium-term volatility is treated as higher quality. |
| acceleration_20_60 | 20-vs-60 day acceleration | Recent trend improvement versus older trend. |
| return_skew_reversal_60 | 60-day skewness reversal | Positive return skew can be overpriced. |
| intraday_reversal_1 | 1-day intraday reversal | Reversal after same-day pressure. |

## Correlation Matrix

| factor | volume_zscore_20 | overnight_mom_5 | intraday_mom_5 | risk_adjusted_mom_20 | dollar_volume_20 | overnight_reversal_1 | low_vol_60 | acceleration_20_60 | return_skew_reversal_60 | intraday_reversal_1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| volume_zscore_20 | 1.0 | -0.06 | 0.07 | 0.09 | -0.02 | -0.03 | 0.08 | 0.02 | -0.03 | -0.01 |
| overnight_mom_5 | -0.06 | 1.0 | 0.27 | 0.26 | 0.03 | 0.48 | 0.0 | -0.08 | 0.24 | -0.19 |
| intraday_mom_5 | 0.07 | 0.27 | 1.0 | 0.48 | -0.13 | 0.17 | 0.18 | -0.02 | 0.08 | -0.5 |
| risk_adjusted_mom_20 | 0.09 | 0.26 | 0.48 | 1.0 | -0.1 | 0.14 | 0.37 | -0.23 | 0.29 | -0.24 |
| dollar_volume_20 | -0.02 | 0.03 | -0.13 | -0.1 | 1.0 | 0.03 | -0.32 | 0.01 | 0.12 | 0.03 |
| overnight_reversal_1 | -0.03 | 0.48 | 0.17 | 0.14 | 0.03 | 1.0 | 0.06 | -0.02 | 0.12 | -0.26 |
| low_vol_60 | 0.08 | 0.0 | 0.18 | 0.37 | -0.32 | 0.06 | 1.0 | -0.35 | -0.12 | -0.09 |
| acceleration_20_60 | 0.02 | -0.08 | -0.02 | -0.23 | 0.01 | -0.02 | -0.35 | 1.0 | -0.28 | -0.02 |
| return_skew_reversal_60 | -0.03 | 0.24 | 0.08 | 0.29 | 0.12 | 0.12 | -0.12 | -0.28 | 1.0 | -0.05 |
| intraday_reversal_1 | -0.01 | -0.19 | -0.5 | -0.24 | 0.03 | -0.26 | -0.09 | -0.02 | -0.05 | 1.0 |
