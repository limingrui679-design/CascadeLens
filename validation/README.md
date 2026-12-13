# How far did Baltimore port calls recover?

480 port-weeks · 6 calendar anchors

The gap against a fitted mix of three ports moved from −79.09 percentage points in days 1–28 to −25.54 in days 57–84. The intervening four weeks still show a gap of −76.04 points.

![Baltimore relative to the pre-fitted mix, Gap (percentage points)](comparison.svg)

The fitted pre-event gap was already +13.26 points. Nearby ports may receive diverted traffic. These comparisons describe traffic without identifying a causal effect.

[IMF PortWatch](https://portwatch.imf.org/) · [Replay](replay.py) · [All results](results.json)

## How the comparison works

1. For March 26 each year, index each port to the first six of eight pre-event weeks. Reserve the final two weeks as a pre-check. The earlier study used all eight weeks and cumulative horizons. Here three successive four-week windows isolate recovery.
2. Fit nonnegative weights summing to one on a 0.05 grid. Minimise weekly mean squared discrepancies in indexed levels plus 0.01 times squared distance from equal weights. Freeze before the check. Refit after dropping each donor. Own history assumes an index of one. Median takes the middle donor index in each window.
3. Repeat the fit in 2019–23 on the same calendar dates. Each gap is 100 times the difference of indexed means. The series describes economic context for the network scenario. Intervention benefits remain unmeasured.

[Weekly counts](../examples/observed-port-activity/weeks.csv) · [Earlier protocol](../examples/observed-port-activity/PROTOCOL.md)

Run from the repository root.

```sh
python validation/replay.py --check
```

## Results by condition

### 2024

Weights for New York–New Jersey, Norfolk and Philadelphia are 55%, 45%, 0%.

| Comparison | Own | Median | Fit | Omit-one range |
|---|---:|---:|---:|---:|
| Pre-check | 19.72 | 13.47 | 13.26 | 10.21 to 15.83 |
| Days 1-28 | -78.87 | -80.96 | -79.09 | -81.08 to -77.48 |
| Days 29-56 | -64.08 | -75.37 | -76.04 | -76.04 to -73.33 |
| Days 57-84 | -19.01 | -22.56 | -25.54 | -25.54 to -20.39 |

### 2023

Weights for New York–New Jersey, Norfolk and Philadelphia are 15%, 30%, 55%.

| Comparison | Own | Median | Fit | Omit-one range |
|---|---:|---:|---:|---:|
| Pre-check | -5.41 | 0.98 | 1.26 | -1.92 to 2.16 |
| Days 1-28 | 5.41 | 6.29 | 5.40 | 4.66 to 6.66 |
| Days 29-56 | 1.35 | -3.97 | -1.09 | -7.43 to 0.46 |
| Days 57-84 | 10.14 | 1.62 | 2.35 | 1.58 to 4.67 |

### 2022

Weights for New York–New Jersey, Norfolk and Philadelphia are 65%, 25%, 10%.

| Comparison | Own | Median | Fit | Omit-one range |
|---|---:|---:|---:|---:|
| Pre-check | 0.00 | 3.67 | -4.36 | -5.31 to 4.27 |
| Days 1-28 | 11.94 | 3.40 | 11.08 | -0.81 to 12.58 |
| Days 29-56 | 11.94 | 6.66 | 5.45 | 0.33 to 6.78 |
| Days 57-84 | 7.46 | 2.58 | -4.60 | -6.08 to 6.86 |

### 2021

Weights for New York–New Jersey, Norfolk and Philadelphia are 60%, 10%, 30%.

| Comparison | Own | Median | Fit | Omit-one range |
|---|---:|---:|---:|---:|
| Pre-check | 24.87 | 9.69 | 11.27 | 7.19 to 23.33 |
| Days 1-28 | 15.74 | 10.12 | 11.13 | 9.91 to 12.14 |
| Days 29-56 | 15.74 | 12.87 | 12.96 | 12.31 to 13.84 |
| Days 57-84 | 2.79 | -7.99 | -8.34 | -10.00 to -5.94 |

### 2020

Weights for New York–New Jersey, Norfolk and Philadelphia are 80%, 20%, 0%.

| Comparison | Own | Median | Fit | Omit-one range |
|---|---:|---:|---:|---:|
| Pre-check | 10.94 | 3.42 | 7.14 | 2.68 to 15.36 |
| Days 1-28 | -8.59 | -4.83 | -4.03 | -6.55 to -4.03 |
| Days 29-56 | -21.09 | -21.85 | -17.92 | -21.98 to -6.66 |
| Days 57-84 | -26.56 | -16.85 | -27.00 | -31.08 to -9.51 |

### 2019

Weights for New York–New Jersey, Norfolk and Philadelphia are 15%, 30%, 55%.

| Comparison | Own | Median | Fit | Omit-one range |
|---|---:|---:|---:|---:|
| Pre-check | 6.05 | 1.25 | 2.09 | -0.04 to 2.82 |
| Days 1-28 | 0.47 | -0.73 | -0.21 | -1.85 to 0.53 |
| Days 29-56 | 1.86 | 8.37 | 6.33 | 2.00 to 8.78 |
| Days 57-84 | -0.23 | -8.11 | -3.20 | -8.31 to -1.91 |
