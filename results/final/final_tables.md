### Table 1a. SOH MAE (%), NASA/CALCE ablation

|                                |   LSTM |   RandomForest |   XGBoost |
|:-------------------------------|-------:|---------------:|----------:|
| ('CALCE', 'All features')      |   2.1  |           0.05 |      0.12 |
| ('CALCE', 'No capacity-proxy') |   2.35 |           1.03 |      1.16 |
| ('CALCE', 'Voltage+IR only')   |   3.31 |           3.49 |      3.24 |
| ('NASA', 'All features')       |   4.36 |           2.18 |      1.82 |
| ('NASA', 'No capacity-proxy')  |   6.33 |           3.5  |      3.38 |
| ('NASA', 'Voltage+temp only')  |   7.75 |           5.03 |      4.86 |

### Table 1b. SOH R2

|                                |   LSTM |   RandomForest |   XGBoost |
|:-------------------------------|-------:|---------------:|----------:|
| ('CALCE', 'All features')      |  0.951 |          1     |     1     |
| ('CALCE', 'No capacity-proxy') |  0.898 |          0.992 |     0.988 |
| ('CALCE', 'Voltage+IR only')   |  0.86  |          0.88  |     0.906 |
| ('NASA', 'All features')       |  0.693 |          0.932 |     0.948 |
| ('NASA', 'No capacity-proxy')  |  0.386 |          0.825 |     0.836 |
| ('NASA', 'Voltage+temp only')  |  0.148 |          0.65  |     0.658 |

### Table 2. RUL, NASA/CALCE

|                                               |   MAE_cycles |   RMSE_cycles |    R2 |
|:----------------------------------------------|-------------:|--------------:|------:|
| ('CALCE', 'GBR-quantile')                     |       83.25  |        88.172 | 0.786 |
| ('CALCE', 'RandomForest')                     |       77.672 |        82.911 | 0.811 |
| ('NASA', 'GBR-quantile')                      |       17.529 |        20.562 | 0.454 |
| ('NASA', 'RandomForest')                      |       17.379 |        20.408 | 0.442 |
| ('CALCE', 'Kalman twin v2 (mean of 4 cells)') |       56.972 |        64.92  | 0.862 |

### Table 3. MIT/Stanford (124 cells)

|                                                         |    MAE |   RMSE |     R2 |
|:--------------------------------------------------------|-------:|-------:|-------:|
| ('SOH (%)', 'pooled_5fold', 'cycle_only')               |   2.25 |   3.13 |  0.482 |
| ('SOH (%)', 'pooled_5fold', 'sensors_absolute')         |   1.18 |   1.66 |  0.855 |
| ('SOH (%)', 'pooled_5fold', 'sensors_relative')         |   0.97 |   1.47 |  0.886 |
| ('SOH (%)', 'leave_batch_out', 'cycle_only')            |   2.65 |   3.62 |  0.31  |
| ('SOH (%)', 'leave_batch_out', 'sensors_absolute')      |   2.94 |   3.93 |  0.185 |
| ('SOH (%)', 'leave_batch_out', 'sensors_relative')      |   1.63 |   2.35 |  0.709 |
| ('RUL (cycles)', 'pooled_5fold', 'cycle_only')          | 243.77 | 325.29 |  0.178 |
| ('RUL (cycles)', 'pooled_5fold', 'sensors_absolute')    | 163.6  | 267.14 |  0.445 |
| ('RUL (cycles)', 'pooled_5fold', 'sensors_relative')    | 158.83 | 250.5  |  0.512 |
| ('RUL (cycles)', 'leave_batch_out', 'cycle_only')       | 299.36 | 385.18 | -0.153 |
| ('RUL (cycles)', 'leave_batch_out', 'sensors_absolute') | 288.94 | 390.79 | -0.187 |
| ('RUL (cycles)', 'leave_batch_out', 'sensors_relative') | 227.52 | 331.3  |  0.147 |

### Table 4. Conformal intervals

|                                |   coverage_90 |   mean_width |   MAE_cycles |
|:-------------------------------|--------------:|-------------:|-------------:|
| ('CALCE', False, 'Absolute')   |         0.904 |      388.37  |      108.633 |
| ('CALCE', False, 'Normalized') |         0.916 |      589.954 |      108.633 |
| ('CALCE', True, 'Absolute')    |         0.747 |      200.247 |       77.665 |
| ('CALCE', True, 'Normalized')  |         0.928 |      503.065 |       77.665 |
| ('NASA', False, 'Absolute')    |         0.863 |       54.473 |       16.193 |
| ('NASA', False, 'Normalized')  |         0.761 |       64.609 |       16.193 |
| ('NASA', True, 'Absolute')     |         0.78  |       56.673 |       17.515 |
| ('NASA', True, 'Normalized')   |         0.734 |       79.738 |       17.515 |

