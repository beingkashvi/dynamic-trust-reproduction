# Prepared Intel Berkeley Lab data (Window B, held-out test)

Written by `iot/prepare_data.py`. Source: https://db.csail.mit.edu/labdata/labdata.html

## Raw files (SHA-256)

- `data.txt.gz`: d99288c8f406ca6604d359ceaa0d8adfffa79e7095061a1e27dc4399f48c7225
- `mote_locs.txt`: 3865c0263110c24c40e3377690cecaa552e0575cf56cdb9f5f8bd17130b6bf04

## Cleaning (rows removed by each rule, applied in this order)

### temperature

| Rule | Rows |
|---|---|
| rows read | 2313682 |
| missing or unreadable values | 93879 |
| moteid outside 1-54 | 9719 |
| temperature outside [5.0, 50.0] C | 400683 |
| voltage below 2.3 V | 23395 |
| more than 5.0 C from the 30-minute rolling median | 28 |
| rows kept | 1785978 |

### humidity

| Rule | Rows |
|---|---|
| rows read | 2313682 |
| missing or unreadable values | 93879 |
| moteid outside 1-54 | 9719 |
| humidity outside [0.0, 100.0] % | 289176 |
| voltage below 2.3 V | 102948 |
| more than 5.0 % from the 30-minute rolling median | 371 |
| rows kept | 1817589 |

## Window

- 5-minute rounds; 7 days = 2016 rounds, from 2004-03-08 08:50:00 to 2004-03-15 08:45:00 (round start times)
- Training window (days 1-2, calibration only): rounds 0-575, up to 2004-03-10 08:45:00
- Evaluation window (days 3-7): rounds 576-2015
- Same rule as Window A with the presence threshold lowered to 80% (P5-3: at 90% only 9 sensors qualify after Window A, because motes fail through March), restricted to start at least 1 day after Window A ends (earliest start 2004-03-08 08:50:00). Humidity uses the same window and sensors. Calibrated on its own first 2 days. Used once, for the final comparison; nothing may be tuned on it.
- Sensors: 39

| Sensor | x (m) | y (m) | temperature rounds present (%) | humidity rounds present (%) |
|---|---|---|---|---|
| 1 | 21.5 | 23.0 | 84.573 | 84.573 |
| 2 | 24.5 | 20.0 | 85.367 | 85.367 |
| 3 | 19.5 | 19.0 | 85.169 | 85.169 |
| 4 | 22.5 | 15.0 | 85.317 | 85.317 |
| 6 | 19.5 | 12.0 | 85.169 | 85.169 |
| 7 | 22.5 | 8.0 | 84.573 | 84.573 |
| 10 | 19.5 | 5.0 | 85.516 | 85.516 |
| 11 | 16.5 | 3.0 | 84.97 | 84.97 |
| 16 | 1.5 | 2.0 | 84.375 | 84.325 |
| 17 | 1.5 | 8.0 | 85.367 | 85.367 |
| 19 | 3.5 | 13.0 | 85.169 | 85.169 |
| 21 | 4.5 | 18.0 | 84.474 | 84.474 |
| 22 | 1.5 | 23.0 | 85.466 | 85.466 |
| 23 | 6.0 | 24.0 | 85.466 | 85.466 |
| 24 | 1.5 | 30.0 | 84.871 | 84.871 |
| 25 | 4.5 | 30.0 | 85.466 | 85.466 |
| 26 | 7.5 | 31.0 | 85.02 | 85.02 |
| 27 | 8.5 | 26.0 | 84.921 | 84.921 |
| 29 | 12.5 | 26.0 | 85.516 | 85.516 |
| 31 | 15.5 | 28.0 | 85.516 | 85.516 |
| 32 | 17.5 | 31.0 | 84.623 | 84.573 |
| 33 | 19.5 | 26.0 | 84.871 | 84.772 |
| 34 | 21.5 | 30.0 | 85.417 | 85.367 |
| 35 | 24.5 | 27.0 | 84.375 | 84.325 |
| 36 | 26.5 | 31.0 | 83.433 | 83.433 |
| 37 | 27.5 | 26.0 | 85.169 | 85.169 |
| 38 | 30.5 | 31.0 | 85.119 | 85.119 |
| 39 | 30.5 | 26.0 | 83.73 | 83.73 |
| 40 | 33.5 | 28.0 | 85.417 | 85.367 |
| 41 | 36.5 | 30.0 | 84.821 | 84.821 |
| 42 | 39.5 | 30.0 | 85.169 | 85.119 |
| 43 | 35.5 | 24.0 | 82.192 | 82.192 |
| 44 | 40.5 | 22.0 | 81.895 | 81.895 |
| 45 | 37.5 | 19.0 | 85.417 | 85.367 |
| 46 | 34.5 | 16.0 | 84.177 | 84.177 |
| 47 | 39.5 | 14.0 | 84.524 | 84.474 |
| 48 | 35.5 | 10.0 | 84.177 | 84.177 |
| 51 | 35.5 | 4.0 | 84.97 | 84.97 |
| 52 | 31.5 | 6.0 | 85.367 | 85.367 |

## Basic statistics over the window (available readings)

| Variable | Missing node-rounds (%) | Mean | Std | Min | Max | Median daily range per sensor | Median cross-sensor std per round | 95th pct cross-sensor std |
|---|---|---|---|---|---|---|---|---|
| temperature | 15.201 | 22.992 | 2.947 | 14.412 | 37.638 | 6.576 | 0.812 | 3.628 |
| humidity | 15.214 | 39.95 | 5.691 | 14.87 | 64.298 | 14.927 | 2.143 | 6.973 |

