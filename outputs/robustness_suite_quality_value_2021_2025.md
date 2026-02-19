# Robustness/Sensitivity Report — 2026-02-18 15:43

- Strategy: **quality_value**
- DB: `/Users/bobo/Library/Mobile Documents/com~apple~CloudDocs/main sonet/Báo cáo tài chính/vietnam_stocks.db`
- Holding years: **2021–2025**
- Preset: **small** (runs=256, pass_rate=50.00%)

## Distribution (Net)

- net_cagr quantiles: {'p10': -0.17009163046889708, 'p25': -0.16044127717739828, 'p50': -0.016920138480987945, 'p75': 0.14874263174026742, 'p90': 0.17431388622160182}
- net_sharpe quantiles: {'p10': -0.12334275122514805, 'p25': -0.10800777095084768, 'p50': 0.21205580086551373, 'p75': 0.6129662140863958, 'p90': 0.6697038827365341}
- ic_mean quantiles: {'p10': -0.11256946596627695, 'p25': -0.10895458453279322, 'p50': -0.008123583392916467, 'p75': 0.0930289629405818, 'p90': 0.09921999655496853}

## Top 5 configs (by net CAGR)

| net_cagr | net_sharpe | ic_mean | top_n | formation_lag_years | min_adtv_vnd | robust_method | agg_method | tc_bps | industry_cap | min_signal_coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.191 | 0.752 | 0.098 | 30 | 2 | None | none | mean | 0.0 | None | 2 |
| 0.191 | 0.752 | 0.098 | 30 | 2 | None | winsorize | mean | 0.0 | None | 2 |
| 0.191 | 0.752 | 0.099 | 30 | 2 | None | none | mean | 0.0 | None | 3 |
| 0.191 | 0.752 | 0.099 | 30 | 2 | None | winsorize | mean | 0.0 | None | 3 |
| 0.1897 | 0.748 | 0.098 | 30 | 2 | None | none | mean | 10.0 | None | 2 |

## Bottom 5 configs (by net CAGR)

| net_cagr | net_sharpe | ic_mean | top_n | formation_lag_years | min_adtv_vnd | robust_method | agg_method | tc_bps | industry_cap | min_signal_coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -0.1757 | -0.123 | -0.108 | 20 | 1 | 200000000.0 | winsorize | trimmed_mean | 10.0 | None | 3 |
| -0.1757 | -0.123 | -0.108 | 20 | 1 | 200000000.0 | none | trimmed_mean | 10.0 | None | 3 |
| -0.1757 | -0.123 | -0.107 | 20 | 1 | 200000000.0 | winsorize | trimmed_mean | 10.0 | None | 2 |
| -0.1757 | -0.123 | -0.107 | 20 | 1 | 200000000.0 | none | trimmed_mean | 10.0 | None | 2 |
| -0.1737 | -0.12 | -0.108 | 20 | 1 | 200000000.0 | winsorize | trimmed_mean | 0.0 | None | 3 |

## Sensitivity (median net CAGR by parameter)

### formation_lag_years

| value | runs | median_net_cagr |
| --- | --- | --- |
| 2 | 128 | 0.1505885553112859 |
| 1 | 128 | -0.16067654604105402 |

### top_n

| value | runs | median_net_cagr |
| --- | --- | --- |
| 30 | 128 | -0.007720021313465608 |
| 20 | 128 | -0.019995784998738997 |

### min_adtv_vnd

| value | runs | median_net_cagr |
| --- | --- | --- |
| nan | 128 | -0.016769536036683186 |
| 200000000.0 | 128 | -0.01797706447489633 |

### robust_method

| value | runs | median_net_cagr |
| --- | --- | --- |
| none | 128 | -0.016920138480987945 |
| winsorize | 128 | -0.016920138480987945 |

### agg_method

| value | runs | median_net_cagr |
| --- | --- | --- |
| mean | 128 | -0.00039758121179633843 |
| trimmed_mean | 128 | -0.02275537437029146 |

### tc_bps

| value | runs | median_net_cagr |
| --- | --- | --- |
| 0.0 | 128 | -0.01621853299105902 |
| 10.0 | 128 | -0.01780066044724571 |

### industry_cap

| value | runs | median_net_cagr |
| --- | --- | --- |
| nan | 128 | -0.009280943935520036 |
| 0.3 | 128 | -0.016920138480987945 |

### min_signal_coverage

| value | runs | median_net_cagr |
| --- | --- | --- |
| 2 | 128 | -0.016920138480987945 |
| 3 | 128 | -0.016920138480987945 |
