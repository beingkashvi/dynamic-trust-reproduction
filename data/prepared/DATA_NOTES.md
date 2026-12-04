# Prepared Intel Berkeley Lab data (Window A, development)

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

- 5-minute rounds; 7 days = 2016 rounds, from 2004-02-29 08:50:00 to 2004-03-07 08:45:00 (round start times)
- Training window (days 1-2, calibration only): rounds 0-575, up to 2004-03-02 08:45:00
- Evaluation window (days 3-7): rounds 576-2015
- Chosen by temperature: the 7-day span where the most sensors have at least 90% of rounds present (ties: highest total coverage, then earliest). Humidity uses the same window and sensors.
- Sensors: 48

| Sensor | x (m) | y (m) | temperature rounds present (%) | humidity rounds present (%) |
|---|---|---|---|---|
| 1 | 21.5 | 23.0 | 100.0 | 100.0 |
| 2 | 24.5 | 20.0 | 98.909 | 98.909 |
| 3 | 19.5 | 19.0 | 100.0 | 100.0 |
| 4 | 22.5 | 15.0 | 99.802 | 99.802 |
| 6 | 19.5 | 12.0 | 99.256 | 99.256 |
| 7 | 22.5 | 8.0 | 100.0 | 100.0 |
| 8 | 24.5 | 4.0 | 96.379 | 96.379 |
| 9 | 21.5 | 2.0 | 95.486 | 95.486 |
| 10 | 19.5 | 5.0 | 99.901 | 99.901 |
| 11 | 16.5 | 3.0 | 99.901 | 99.901 |
| 12 | 13.5 | 1.0 | 92.708 | 92.708 |
| 13 | 12.5 | 5.0 | 90.03 | 90.03 |
| 16 | 1.5 | 2.0 | 99.752 | 99.752 |
| 17 | 1.5 | 8.0 | 99.603 | 99.603 |
| 18 | 5.5 | 10.0 | 91.716 | 91.716 |
| 19 | 3.5 | 13.0 | 99.752 | 99.752 |
| 20 | 0.5 | 17.0 | 100.0 | 100.0 |
| 21 | 4.5 | 18.0 | 100.0 | 100.0 |
| 22 | 1.5 | 23.0 | 100.0 | 100.0 |
| 23 | 6.0 | 24.0 | 99.95 | 99.95 |
| 24 | 1.5 | 30.0 | 99.405 | 99.405 |
| 25 | 4.5 | 30.0 | 99.901 | 99.901 |
| 26 | 7.5 | 31.0 | 100.0 | 100.0 |
| 27 | 8.5 | 26.0 | 92.758 | 92.758 |
| 29 | 12.5 | 26.0 | 97.817 | 97.768 |
| 30 | 13.5 | 31.0 | 93.006 | 93.006 |
| 31 | 15.5 | 28.0 | 100.0 | 100.0 |
| 32 | 17.5 | 31.0 | 95.437 | 95.387 |
| 33 | 19.5 | 26.0 | 95.188 | 95.188 |
| 34 | 21.5 | 30.0 | 98.81 | 98.81 |
| 35 | 24.5 | 27.0 | 100.0 | 100.0 |
| 36 | 26.5 | 31.0 | 94.742 | 94.742 |
| 37 | 27.5 | 26.0 | 99.95 | 99.95 |
| 38 | 30.5 | 31.0 | 99.95 | 99.95 |
| 39 | 30.5 | 26.0 | 98.313 | 98.313 |
| 40 | 33.5 | 28.0 | 99.95 | 99.95 |
| 41 | 36.5 | 30.0 | 99.454 | 99.454 |
| 42 | 39.5 | 30.0 | 99.95 | 99.95 |
| 43 | 35.5 | 24.0 | 94.494 | 94.494 |
| 44 | 40.5 | 22.0 | 96.726 | 96.677 |
| 45 | 37.5 | 19.0 | 100.0 | 100.0 |
| 46 | 34.5 | 16.0 | 100.0 | 100.0 |
| 47 | 39.5 | 14.0 | 100.0 | 100.0 |
| 48 | 35.5 | 10.0 | 100.0 | 100.0 |
| 49 | 39.5 | 6.0 | 90.873 | 90.873 |
| 50 | 38.5 | 1.0 | 98.958 | 98.909 |
| 51 | 35.5 | 4.0 | 99.901 | 99.901 |
| 52 | 31.5 | 6.0 | 99.107 | 99.107 |

## Basic statistics over the window (available readings)

| Variable | Missing node-rounds (%) | Mean | Std | Min | Max | Median daily range per sensor | Median cross-sensor std per round | 95th pct cross-sensor std |
|---|---|---|---|---|---|---|---|---|
| temperature | 1.92 | 21.534 | 3.326 | 13.927 | 36.619 | 8.965 | 0.899 | 3.779 |
| humidity | 1.924 | 37.614 | 6.73 | 14.492 | 55.826 | 14.736 | 2.205 | 6.071 |

