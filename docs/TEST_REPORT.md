# DrawingScale 测试报告

> 本文件由 `pytest --write-report` 自动生成，请勿手工修改。

## 运行环境

| 项目 | 值 |
|---|---|
| 日期 | 2026-12-08 21:43 |
| 平台 | Darwin 25.5.0 (arm64) |
| Python | 3.12.16 |
| DrawingScale | 0.1.0 |
| PyMuPDF | 2.2 (MuPDF 1.28.6) |
| NumPy | 2.5.5 |
| PySide6 / Qt | 6.12.1 / 6.12.1 |

## 汇总

- 测试用例：通过 **413**，失败 **0**，跳过 0
- 数值比对：通过 **502**，失败 **0**（共 502 项）
- 误差恰好为 0 的项写作「低于分辨率」：表示在 float64 精度下无法区分，不代表测量没有误差。

## 数值比对明细

### `tests/core/test_calibration.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| k(1:100) | 35.27777778 | 35.27777778 | 7.11e-15 | 2.01e-16 | 1e-12 | mm/pt | 通过 |  |
| 87 mm @1:100 | 8700 | 8700 | 低于分辨率 | 低于分辨率 | 1e-09 | mm | 通过 |  |
| 113100 grid -> 1:250 | 250 | 250 | 2.84e-14 | 1.14e-16 | 2.5e-07 | 1:N | 通过 |  |
| 8700 bay @1:250 | 8700 | 8700 | 1.82e-12 | 2.09e-16 | 1e-09 | mm | 通过 |  |
| 69600 (8 bays) @1:250 | 69600 | 69600 | 1.46e-11 | 2.09e-16 | 1e-08 | mm | 通过 |  |
| 113100 grid -> 1:300 | 300 | 300 | 低于分辨率 | 低于分辨率 | 3e-07 | 1:N | 通过 |  |
| 8700 bay @1:300 | 8700 | 8700 | 低于分辨率 | 低于分辨率 | 1e-09 | mm | 通过 |  |
| 69600 (8 bays) @1:300 | 69600 | 69600 | 低于分辨率 | 低于分辨率 | 1e-08 | mm | 通过 |  |
| 50% print: derived N | 200 | 200 | 2.84e-14 | 1.42e-16 | 1e-09 | 1:N | 通过 |  |
| 50% print: deviation | 1 | 1 | 2.22e-16 | 2.22e-16 | 1e-12 | ratio | 通过 |  |
| 50% print: check derived N | 200 | 200 | 2.84e-14 | 1.42e-16 | 1e-09 | 1:N | 通过 |  |

### `tests/core/test_measure.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| paper length | 87 | 87 | 低于分辨率 | 低于分辨率 | 1e-12 | mm | 通过 |  |
| paper dX | 87 | 87 | 低于分辨率 | 低于分辨率 | 1e-12 | mm | 通过 |  |
| paper dY | 0 | 0 | 低于分辨率 | — | 1e-12 | mm | 通过 |  |
| real length | 8700 | 8700 | 低于分辨率 | 低于分辨率 | 1e-09 | mm | 通过 |  |
| real dX | 8700 | 8700 | 低于分辨率 | 低于分辨率 | 1e-09 | mm | 通过 |  |
| real dY | 0 | 0 | 低于分辨率 | — | 1e-12 | mm | 通过 |  |
| sigma(real) | 18.72908437 | 18.72908437 | 低于分辨率 | 低于分辨率 | 1e-12 | mm | 通过 |  |
| U(real) k=2 | 37.458166 | 37.45816874 | 2.74e-06 | 7.32e-08 | 1e-05 | mm | 通过 |  |
| U paper @zoom 1 | 0.3741773384 | 0.3741773384 | 1.11e-16 | 2.97e-16 | 1e-15 | mm | 通过 |  |
| U paper @zoom 1.5 | 0.2494515589 | 0.2494515589 | 低于分辨率 | 低于分辨率 | 1e-15 | mm | 通过 |  |
| U paper @zoom 2 | 0.1870886692 | 0.1870886692 | 5.55e-17 | 2.97e-16 | 1e-15 | mm | 通过 |  |

### `tests/core/test_units.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| PT_TO_MM | 0.3527777778 | 0.3527777778 | 低于分辨率 | 低于分辨率 | 0 | mm/pt | 通过 |  |

### `tests/gui/test_app.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| E2E paper length M1-M2 | 102.8803473 | 102.7907688 | 0.0896 | 0.000871 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 84.00004069 | 83.87291667 | 0.127 | 0.00151 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.42454043 | 0.0245 | 0.000413 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.0 |
| E2E paper length M1-M2 | 102.8791398 | 102.8595462 | 0.0196 | 0.00019 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.4173299 | 0.017 | 0.000286 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 83.99831814 | 83.96229607 | 0.036 | 0.000429 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper length M1-M2 | 178.191993 | 178.2099079 | 0.0179 | 0.000101 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.0104167 | 0.0103 | 6.15e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.42449979 | 0.0245 | 0.000413 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.0 |
| E2E paper length M1-M2 | 356.7598668 | 356.7527834 | 0.00708 | 1.99e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979167 | 0.000689 | 5.8e-06 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.3920383 | 0.00776 | 2.31e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper length M1-M2 | 411.9635344 | 411.9976139 | 0.0341 | 8.27e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3992509 | 0.000887 | 2.64e-06 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.8604167 | 0.0603 | 0.000254 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.0 |
| E2E paper length M1-M2 | 102.8803473 | 102.8874449 | 0.0071 | 6.9e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 84.00004069 | 84.00520833 | 0.00517 | 6.15e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40497702 | 0.00499 | 8.39e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.0 |
| E2E paper length M1-M2 | 102.8791398 | 102.8869107 | 0.00777 | 7.55e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.40405176 | 0.00372 | 6.25e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 83.99831814 | 84.00520833 | 0.00689 | 8.2e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper length M1-M2 | 178.191993 | 178.2033972 | 0.0114 | 6.4e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.0104167 | 0.0103 | 6.15e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40497159 | 0.00498 | 8.38e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.0 |
| E2E paper length M1-M2 | 356.7598668 | 356.7543163 | 0.00555 | 1.56e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979166 | 0.000689 | 5.8e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.393664 | 0.00613 | 1.82e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper length M1-M2 | 411.9635344 | 411.9128651 | 0.0507 | 0.000123 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3464761 | 0.0537 | 0.00016 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.7882597 | 0.0119 | 4.99e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.0 |
| E2E paper length M1-M2 | 102.8803473 | 102.8847959 | 0.00445 | 4.32e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 84.00004069 | 84.00520833 | 0.00517 | 6.15e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.4003889 | 0.000397 | 6.68e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.0 |
| E2E paper length M1-M2 | 102.8791398 | 102.8847297 | 0.00559 | 5.43e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.40027417 | 6.22e-05 | 1.05e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 83.99831814 | 84.00520833 | 0.00689 | 8.2e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper length M1-M2 | 178.191993 | 178.1768918 | 0.0151 | 8.47e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 168.0000814 | 167.9839235 | 0.0162 | 9.62e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40038903 | 0.000397 | 6.69e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.0 |
| E2E paper length M1-M2 | 356.7598668 | 356.766253 | 0.00639 | 1.79e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979167 | 0.000689 | 5.8e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.4063232 | 0.00653 | 1.94e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper length M1-M2 | 411.9635344 | 411.949788 | 0.0137 | 3.34e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3846354 | 0.0155 | 4.61e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.0 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.798244 | 0.00188 | 7.92e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.0 |
| E2E derived N (113100 calibration) | 250 | 249.9935048 | 0.0065 | 2.6e-05 | 0.1033813815 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=0; zoom=200%; dpr=1.0 |
| E2E calibrated A1-A9 | 69600 | 69598.77443 | 1.23 | 1.76e-05 | 54.91724203 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.0 |
| E2E calibrated C3-C4 | 8700 | 8699.44298 | 0.557 | 6.4e-05 | 46.90910596 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.0 |
| E2E calibrated B5-I5 | 60900 | 60899.84459 | 0.155 | 2.55e-06 | 53.12034126 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.0 |
| E2E derived N (113100 calibration) | 300 | 299.9962643 | 0.00374 | 1.25e-05 | 0.1488732174 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=2; zoom=200%; dpr=1.0 |
| E2E calibrated A1-A9 | 69600 | 69589.19193 | 10.8 | 0.000155 | 65.8990899 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.0 |
| E2E calibrated C3-C4 | 8700 | 8691.45427 | 8.55 | 0.000982 | 56.2913848 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.0 |
| E2E calibrated B5-I5 | 60900 | 60903.99934 | 4 | 6.57e-05 | 63.74624942 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.0 |
| E2E reduced print derived N | 200 | 200.0926355 | 0.0926 | 0.000463 | 0.5739832025 | 1:N | 通过 | file=ref_reduced.pdf; page=2; zoom=300% |
| E2E site plan region 1:300, 5 bays | 43500 | 43497.5 | 2.5 | 5.75e-05 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=3; zoom=200% |

### `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| screen mark -> page x | 178.5830078 | 178.2 | 0.383 | 0.00214 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 504.6 | 0.534 | 0.00106 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 178.5830078 | 178.2 | 0.383 | 0.00214 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.2896484 | 0.156 | 0.000309 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 178.5839844 | 178.2 | 0.384 | 0.00215 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 505.1367188 | 505.2945312 | 0.158 | 0.000312 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 178.5839844 | 178.2734375 | 0.311 | 0.00174 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 505.1367188 | 504.6 | 0.537 | 0.00106 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 357.1650391 | 357 | 0.165 | 0.000462 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.2896484 | 0.156 | 0.000309 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.0223464 | 0.163 | 0.000228 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 1010.263672 | 1009.979297 | 0.284 | 0.000281 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.3355469 | 0.15 | 0.00021 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 1010.263672 | 1009.8 | 0.464 | 0.000459 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.022409 | 0.163 | 0.000228 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 2022.236328 | 2022.190625 | 0.0457 | 2.26e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 715.1806641 | 715.3365234 | 0.156 | 0.000218 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page y | 2022.236328 | 2022.6 | 0.364 | 0.00018 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=1.25 |
| screen mark -> page x | 178.5830078 | 178.65 | 0.067 | 0.000375 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.05 | 0.0838 | 0.000166 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 178.5830078 | 178.65 | 0.067 | 0.000375 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 178.5839844 | 178.65 | 0.066 | 0.00037 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 505.1367188 | 505.1445312 | 0.00781 | 1.55e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 178.5839844 | 178.5953937 | 0.0114 | 6.39e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 505.1367188 | 505.05 | 0.0867 | 0.000172 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 357.1650391 | 357.15 | 0.015 | 4.21e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.1780463 | 0.0075 | 1.05e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 1010.263672 | 1010.279297 | 0.0156 | 1.55e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.1855469 | 1.14e-13 | 1.59e-16 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 1010.263672 | 1010.25 | 0.0137 | 1.35e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.1780438 | 0.0075 | 1.05e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 2022.236328 | 2022.340625 | 0.104 | 5.16e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 715.1806641 | 715.1865234 | 0.00586 | 8.19e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page y | 2022.236328 | 2022.15 | 0.0863 | 4.27e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=1.25 |
| screen mark -> page x | 178.5830078 | 178.5785084 | 0.0045 | 2.52e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.1307966 | 0.00299 | 5.92e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 178.5830078 | 178.5790097 | 0.004 | 2.24e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.1361399 | 0.00235 | 4.65e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 178.5839844 | 178.5807966 | 0.00319 | 1.79e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 505.1367188 | 505.1410228 | 0.0043 | 8.52e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 178.5839844 | 178.5813458 | 0.00264 | 1.48e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 505.1367188 | 505.1319059 | 0.00481 | 9.53e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 357.1650391 | 357.157907 | 0.00713 | 2e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 505.1337891 | 505.13614 | 0.00235 | 4.65e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.1899047 | 0.00436 | 6.09e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 1010.263672 | 1010.270498 | 0.00683 | 6.76e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.1875166 | 0.00197 | 2.75e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 1010.263672 | 1010.256905 | 0.00677 | 6.7e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 715.1855469 | 715.1899047 | 0.00436 | 6.09e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 2022.236328 | 2022.250767 | 0.0144 | 7.14e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=1.25 |
| screen mark -> page x | 715.1806641 | 715.1845537 | 0.00389 | 5.44e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=1.25 |
| screen mark -> page y | 2022.236328 | 2022.231905 | 0.00442 | 2.19e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=1.25 |

### `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| E2E paper length M1-M2 | 102.8803473 | 102.8292701 | 0.0511 | 0.000496 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 84.00004069 | 84.03166667 | 0.0316 | 0.000376 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.26666667 | 0.133 | 0.00224 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.25 |
| E2E paper length M1-M2 | 102.8791398 | 102.8292701 | 0.0499 | 0.000485 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.26666667 | 0.134 | 0.00225 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 83.99831814 | 84.03166667 | 0.0333 | 0.000397 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper length M1-M2 | 178.191993 | 178.082654 | 0.109 | 0.000614 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 168.0000814 | 167.9312177 | 0.0689 | 0.00041 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.26666667 | 0.133 | 0.00224 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.25 |
| E2E paper length M1-M2 | 356.7598668 | 356.8841234 | 0.124 | 0.000348 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.745 | 0.0522 | 0.00044 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.55 | 0.15 | 0.000447 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper length M1-M2 | 411.9635344 | 412.0862983 | 0.123 | 0.000298 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.470449 | 0.0703 | 0.000209 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.9133333 | 0.113 | 0.000476 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.25 |
| E2E paper length M1-M2 | 102.8803473 | 102.8415337 | 0.0388 | 0.000377 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 84.00004069 | 83.97194347 | 0.0281 | 0.000334 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.3725 | 0.0275 | 0.000463 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.25 |
| E2E paper length M1-M2 | 102.8791398 | 102.8407668 | 0.0384 | 0.000373 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.3725 | 0.0278 | 0.000469 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 83.99831814 | 83.97100432 | 0.0273 | 0.000325 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper length M1-M2 | 178.191993 | 178.1861576 | 0.00584 | 3.27e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.0036101 | 0.00353 | 2.1e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.3725 | 0.0275 | 0.000463 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.25 |
| E2E paper length M1-M2 | 356.7598668 | 356.7664399 | 0.00657 | 1.84e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979167 | 0.000689 | 5.8e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.4065214 | 0.00673 | 2e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper length M1-M2 | 411.9635344 | 411.9714691 | 0.00793 | 1.93e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.4046437 | 0.00451 | 1.34e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.8075 | 0.00737 | 3.1e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.25 |
| E2E paper length M1-M2 | 102.8803473 | 102.8826686 | 0.00232 | 2.26e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 84.00004069 | 84.00361446 | 0.00357 | 4.25e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.39895833 | 0.00103 | 1.74e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.25 |
| E2E paper length M1-M2 | 102.8791398 | 102.882476 | 0.00334 | 3.24e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.39895833 | 0.00138 | 2.32e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 83.99831814 | 84.00337861 | 0.00506 | 6.02e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper length M1-M2 | 178.191993 | 178.1975353 | 0.00554 | 3.11e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.0063253 | 0.00624 | 3.72e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.39895833 | 0.00103 | 1.74e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.25 |
| E2E paper length M1-M2 | 356.7598668 | 356.7550052 | 0.00486 | 1.36e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979166 | 0.000689 | 5.8e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.3943947 | 0.0054 | 1.6e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper length M1-M2 | 411.9635344 | 411.951856 | 0.0117 | 2.83e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3947105 | 0.00543 | 1.61e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.25 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.7875742 | 0.0126 | 5.28e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.25 |
| E2E derived N (113100 calibration) | 250 | 250.0035563 | 0.00356 | 1.42e-05 | 0.1033896949 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=0; zoom=200%; dpr=1.25 |
| E2E calibrated A1-A9 | 69600 | 69601.88124 | 1.88 | 2.7e-05 | 54.92012346 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.25 |
| E2E calibrated C3-C4 | 8700 | 8695.07494 | 4.93 | 0.000566 | 46.91085353 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.25 |
| E2E calibrated B5-I5 | 60900 | 60907.94975 | 7.95 | 0.000131 | 53.12406629 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.25 |
| E2E derived N (113100 calibration) | 300 | 300.007262 | 0.00726 | 2.42e-05 | 0.1488841328 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=2; zoom=200%; dpr=1.25 |
| E2E calibrated A1-A9 | 69600 | 69599.59935 | 0.401 | 5.76e-06 | 65.90421245 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.25 |
| E2E calibrated C3-C4 | 8700 | 8699.710585 | 0.289 | 3.33e-05 | 56.2937625 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.25 |
| E2E calibrated B5-I5 | 60900 | 60897.97409 | 2.03 | 3.33e-05 | 63.74716866 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.25 |

### `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| screen mark -> page x | 178.5830078 | 178.5 | 0.083 | 0.000465 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.5 | 0.366 | 0.000725 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 178.5830078 | 178.5 | 0.083 | 0.000465 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.3896484 | 0.256 | 0.000507 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 178.5839844 | 178.5 | 0.084 | 0.00047 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 505.1367188 | 505.3945312 | 0.258 | 0.00051 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 178.5839844 | 178.7734375 | 0.189 | 0.00106 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 505.1367188 | 505.5 | 0.363 | 0.000719 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 357.1650391 | 357.5 | 0.335 | 0.000938 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.3896484 | 0.256 | 0.000507 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.5 | 0.314 | 0.00044 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 1010.263672 | 1010.279297 | 0.0156 | 1.55e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.4355469 | 0.25 | 0.00035 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 1010.263672 | 1010.5 | 0.236 | 0.000234 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.5 | 0.314 | 0.00044 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 2022.236328 | 2021.890625 | 0.346 | 0.000171 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 715.1806641 | 715.4365234 | 0.256 | 0.000358 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page y | 2022.236328 | 2022.5 | 0.264 | 0.00013 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=1.5 |
| screen mark -> page x | 178.5830078 | 178.625 | 0.042 | 0.000235 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.125 | 0.00879 | 1.74e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 178.5830078 | 178.625 | 0.042 | 0.000235 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 178.5839844 | 178.625 | 0.041 | 0.00023 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 505.1367188 | 505.1445312 | 0.00781 | 1.55e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 178.5839844 | 178.6484375 | 0.0645 | 0.000361 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 505.1367188 | 505.125 | 0.0117 | 2.32e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 357.1650391 | 357.125 | 0.04 | 0.000112 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.125 | 0.0605 | 8.47e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 1010.263672 | 1010.272763 | 0.00909 | 9e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.1928498 | 0.0073 | 1.02e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 1010.263672 | 1010.256534 | 0.00714 | 7.07e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.125 | 0.0605 | 8.47e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 2022.236328 | 2022.265625 | 0.0293 | 1.45e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 715.1806641 | 715.193826 | 0.0132 | 1.84e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page y | 2022.236328 | 2022.229899 | 0.00643 | 3.18e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=1.5 |
| screen mark -> page x | 178.5830078 | 178.5840267 | 0.00102 | 5.71e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.125 | 0.00879 | 1.74e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 178.5830078 | 178.5810022 | 0.00201 | 1.12e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 178.5839844 | 178.5845748 | 0.00059 | 3.31e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 505.1367188 | 505.1445312 | 0.00781 | 1.55e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 178.5839844 | 178.5859375 | 0.00195 | 1.09e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 505.1367188 | 505.125 | 0.0117 | 2.32e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 357.1650391 | 357.1617551 | 0.00328 | 9.19e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.1875 | 0.00195 | 2.73e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 1010.263672 | 1010.279297 | 0.0156 | 1.55e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.1855469 | 1.14e-13 | 1.59e-16 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 1010.263672 | 1010.25 | 0.0137 | 1.35e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 715.1855469 | 715.1875 | 0.00195 | 2.73e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 2022.236328 | 2022.237616 | 0.00129 | 6.37e-07 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=1.5 |
| screen mark -> page x | 715.1806641 | 715.1865234 | 0.00586 | 8.19e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=1.5 |
| screen mark -> page y | 2022.236328 | 2022.231617 | 0.00471 | 2.33e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=1.5 |

### `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| E2E paper length M1-M2 | 102.8803473 | 102.8734418 | 0.00691 | 6.71e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 84.00004069 | 83.96111111 | 0.0389 | 0.000463 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.44305556 | 0.0431 | 0.000725 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=1.5 |
| E2E paper length M1-M2 | 102.8791398 | 102.8734418 | 0.0057 | 5.54e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.44305556 | 0.0427 | 0.000719 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 83.99831814 | 83.96111111 | 0.0372 | 0.000443 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper length M1-M2 | 178.191993 | 178.1329548 | 0.059 | 0.000331 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 168.0000814 | 167.9222222 | 0.0779 | 0.000463 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.44305556 | 0.0431 | 0.000725 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=1.5 |
| E2E paper length M1-M2 | 356.7598668 | 356.7354079 | 0.0245 | 6.86e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979167 | 0.000689 | 5.8e-06 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.3736111 | 0.0262 | 7.78e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper length M1-M2 | 411.9635344 | 411.9257651 | 0.0378 | 9.17e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3736111 | 0.0265 | 7.89e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.7722222 | 0.0279 | 0.000117 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=1.5 |
| E2E paper length M1-M2 | 102.8803473 | 102.8494555 | 0.0309 | 0.0003 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 84.00004069 | 83.96111111 | 0.0389 | 0.000463 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40153455 | 0.00154 | 2.6e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=1.5 |
| E2E paper length M1-M2 | 102.8791398 | 102.8479676 | 0.0312 | 0.000303 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.39895833 | 0.00138 | 2.32e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 83.99831814 | 83.96111111 | 0.0372 | 0.000443 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper length M1-M2 | 178.191993 | 178.2022514 | 0.0103 | 5.76e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.0104167 | 0.0103 | 6.15e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.4015346 | 0.00154 | 2.6e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=1.5 |
| E2E paper length M1-M2 | 356.7598668 | 356.7745592 | 0.0147 | 4.12e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979168 | 0.000689 | 5.8e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.415132 | 0.0153 | 4.56e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper length M1-M2 | 411.9635344 | 411.9826656 | 0.0191 | 4.64e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.4177083 | 0.0176 | 5.22e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.8084151 | 0.00829 | 3.49e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=1.5 |
| E2E paper length M1-M2 | 102.8803473 | 102.8692669 | 0.0111 | 0.000108 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 84.00004069 | 83.98720035 | 0.0128 | 0.000153 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.39895833 | 0.00103 | 1.74e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=1.5 |
| E2E paper length M1-M2 | 102.8791398 | 102.8668693 | 0.0123 | 0.000119 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.39895833 | 0.00138 | 2.32e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 83.99831814 | 83.98426364 | 0.0141 | 0.000167 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper length M1-M2 | 178.191993 | 178.1994301 | 0.00744 | 4.17e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.008335 | 0.00825 | 4.91e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.39895833 | 0.00103 | 1.74e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=1.5 |
| E2E paper length M1-M2 | 356.7598668 | 356.7598543 | 1.26e-05 | 3.52e-08 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979167 | 0.000689 | 5.8e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.3995372 | 0.000257 | 7.63e-07 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper length M1-M2 | 411.9635344 | 411.9716448 | 0.00811 | 1.97e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3991289 | 0.00101 | 3e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.5 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.8156055 | 0.0155 | 6.51e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=1.5 |
| E2E derived N (113100 calibration) | 250 | 250.0205634 | 0.0206 | 8.23e-05 | 0.1034037621 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=0; zoom=200%; dpr=1.5 |
| E2E calibrated A1-A9 | 69600 | 69594.9134 | 5.09 | 7.31e-05 | 54.92234925 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.5 |
| E2E calibrated C3-C4 | 8700 | 8691.640397 | 8.36 | 0.000961 | 46.9139359 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.5 |
| E2E calibrated B5-I5 | 60900 | 60904.17772 | 4.18 | 6.86e-05 | 53.12694052 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=1.5 |
| E2E derived N (113100 calibration) | 300 | 300.0328379 | 0.0328 | 0.000109 | 0.1489095189 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=2; zoom=200%; dpr=1.5 |
| E2E calibrated A1-A9 | 69600 | 69597.216 | 2.78 | 4e-05 | 65.90921091 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.5 |
| E2E calibrated C3-C4 | 8700 | 8704.306379 | 4.31 | 0.000495 | 56.29873657 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.5 |
| E2E calibrated B5-I5 | 60900 | 60912.01936 | 12 | 0.000197 | 63.75590824 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=1.5 |

### `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| screen mark -> page x | 178.5830078 | 178.875 | 0.292 | 0.00164 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.125 | 0.00879 | 1.74e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 178.5830078 | 178.616928 | 0.0339 | 0.00019 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1899478 | 0.0562 | 0.000111 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 178.5839844 | 178.616928 | 0.0329 | 0.000184 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 505.1367188 | 505.1948307 | 0.0581 | 0.000115 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 178.5839844 | 178.6484375 | 0.0645 | 0.000361 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 505.1367188 | 505.125 | 0.0117 | 2.32e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 357.1650391 | 357.375 | 0.21 | 0.000588 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1899177 | 0.0561 | 0.000111 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.125 | 0.0605 | 8.47e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 1010.263672 | 1010.279297 | 0.0156 | 1.55e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.2555836 | 0.07 | 9.79e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 1010.263672 | 1010.25 | 0.0137 | 1.35e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.125 | 0.0605 | 8.47e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 2022.236328 | 2022.265625 | 0.0293 | 1.45e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 715.1806641 | 715.2565602 | 0.0759 | 0.000106 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page y | 2022.236328 | 2022.375 | 0.139 | 6.86e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=2.0 |
| screen mark -> page x | 178.5830078 | 178.59375 | 0.0107 | 6.02e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1290553 | 0.00473 | 9.37e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 178.5830078 | 178.59375 | 0.0107 | 6.02e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 178.5839844 | 178.59375 | 0.00977 | 5.47e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 505.1367188 | 505.1445312 | 0.00781 | 1.55e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 178.5839844 | 178.5546875 | 0.0293 | 0.000164 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 505.1367188 | 505.12873 | 0.00799 | 1.58e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 357.1650391 | 357.1672229 | 0.00218 | 6.11e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.21875 | 0.0332 | 4.64e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 1010.263672 | 1010.272122 | 0.00845 | 8.36e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.1896023 | 0.00406 | 5.67e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 1010.263672 | 1010.257175 | 0.0065 | 6.43e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.21875 | 0.0332 | 4.64e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 2022.236328 | 2022.251276 | 0.0149 | 7.39e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 715.1806641 | 715.1865234 | 0.00586 | 8.19e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page y | 2022.236328 | 2022.216031 | 0.0203 | 1e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=2.0 |
| screen mark -> page x | 178.5830078 | 178.5890504 | 0.00604 | 3.38e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1275826 | 0.00621 | 1.23e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 178.5830078 | 178.5883838 | 0.00538 | 3.01e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1385669 | 0.00478 | 9.46e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 178.5839844 | 178.5897916 | 0.00581 | 3.25e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 505.1367188 | 505.1422678 | 0.00555 | 1.1e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 178.5839844 | 178.5947555 | 0.0108 | 6.03e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 505.1367188 | 505.1284693 | 0.00825 | 1.63e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 357.1650391 | 357.1640625 | 0.000977 | 2.73e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 505.1337891 | 505.1385669 | 0.00478 | 9.46e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.1772412 | 0.00831 | 1.16e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 1010.263672 | 1010.273341 | 0.00967 | 9.57e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.1855469 | 1.14e-13 | 1.59e-16 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 1010.263672 | 1010.2547 | 0.00897 | 8.88e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 715.1855469 | 715.1772412 | 0.00831 | 1.16e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 2022.236328 | 2022.225987 | 0.0103 | 5.11e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=2.0 |
| screen mark -> page x | 715.1806641 | 715.185285 | 0.00462 | 6.46e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=2.0 |
| screen mark -> page y | 2022.236328 | 2022.234375 | 0.00195 | 9.66e-07 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=2.0 |

### `[QT_SCALE_FACTOR=2] tests/gui/test_app.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| E2E paper length M1-M2 | 102.8803473 | 102.8874006 | 0.00705 | 6.86e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 84.00004069 | 84.00520833 | 0.00517 | 6.15e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40490035 | 0.00491 | 8.26e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=100%; dpr=2.0 |
| E2E paper length M1-M2 | 102.8791398 | 102.8868715 | 0.00773 | 7.52e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.40398391 | 0.00365 | 6.14e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 83.99831814 | 84.00520833 | 0.00689 | 8.2e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper length M1-M2 | 178.191993 | 178.2033716 | 0.0114 | 6.39e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.0104167 | 0.0103 | 6.15e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40489502 | 0.0049 | 8.25e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=100%; dpr=2.0 |
| E2E paper length M1-M2 | 356.7598668 | 356.7545835 | 0.00528 | 1.48e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979167 | 0.000689 | 5.8e-06 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.3939474 | 0.00585 | 1.74e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper length M1-M2 | 411.9635344 | 411.9491876 | 0.0143 | 3.48e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3909044 | 0.00923 | 2.74e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.7883357 | 0.0118 | 4.96e-05 | 0.3741773384 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=100%; dpr=2.0 |
| E2E paper length M1-M2 | 102.8803473 | 102.8847959 | 0.00445 | 4.32e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 84.00004069 | 84.00520833 | 0.00517 | 6.15e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40038894 | 0.000397 | 6.68e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=200%; dpr=2.0 |
| E2E paper length M1-M2 | 102.8791398 | 102.8847297 | 0.00559 | 5.43e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.4002742 | 6.22e-05 | 1.05e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 83.99831814 | 84.00520833 | 0.00689 | 8.2e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper length M1-M2 | 178.191993 | 178.1768919 | 0.0151 | 8.47e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 168.0000814 | 167.9839234 | 0.0162 | 9.62e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.40038972 | 0.000398 | 6.7e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=200%; dpr=2.0 |
| E2E paper length M1-M2 | 356.7598668 | 356.7662525 | 0.00639 | 1.79e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.7979167 | 0.000689 | 5.8e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.4063226 | 0.00653 | 1.94e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper length M1-M2 | 411.9635344 | 411.9497883 | 0.0137 | 3.34e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.3846354 | 0.0155 | 4.61e-05 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.7982446 | 0.00188 | 7.92e-06 | 0.1870886692 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=200%; dpr=2.0 |
| E2E paper length M1-M2 | 102.8803473 | 102.8826407 | 0.00229 | 2.23e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 84.00004069 | 84.00287237 | 0.00283 | 3.37e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.3999595 | 3.24e-05 | 5.45e-07 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; crop=False; zoom=400%; dpr=2.0 |
| E2E paper length M1-M2 | 102.8791398 | 102.8818564 | 0.00272 | 2.64e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 59.40033637 | 59.3989583 | 0.00138 | 2.32e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 83.99831814 | 84.00261984 | 0.0043 | 5.12e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper length M1-M2 | 178.191993 | 178.19854 | 0.00655 | 3.67e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 168.0000814 | 168.007037 | 0.00696 | 4.14e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 59.39999186 | 59.3999595 | 3.24e-05 | 5.45e-07 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=24; rotation=180; uu=1.0; crop=False; zoom=400%; dpr=2.0 |
| E2E paper length M1-M2 | 356.7598668 | 356.7514904 | 0.00838 | 2.35e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 118.7972276 | 118.797917 | 0.000689 | 5.8e-06 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 336.3997938 | 336.390667 | 0.00913 | 2.71e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper length M1-M2 | 411.9635344 | 411.9703578 | 0.00682 | 1.66e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper ΔX M1-M2 | 336.4001383 | 336.4109997 | 0.0109 | 3.23e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=2.0 |
| E2E paper ΔY M1-M2 | 237.8001275 | 237.7965833 | 0.00354 | 1.49e-05 | 0.09354433459 | mm | 通过 | file=ref_geometry.pdf; page=49; rotation=0; uu=1.0; crop=True; zoom=400%; dpr=2.0 |
| E2E derived N (113100 calibration) | 250 | 250.0067197 | 0.00672 | 2.69e-05 | 0.1033923114 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=0; zoom=200%; dpr=2.0 |
| E2E calibrated A1-A9 | 69600 | 69598.60177 | 1.4 | 2.01e-05 | 54.92010759 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=2.0 |
| E2E calibrated C3-C4 | 8700 | 8699.823378 | 0.177 | 2.03e-05 | 46.91159769 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=2.0 |
| E2E calibrated B5-I5 | 60900 | 60899.66002 | 0.34 | 5.58e-06 | 53.12311306 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200%; dpr=2.0 |
| E2E derived N (113100 calibration) | 300 | 299.9949581 | 0.00504 | 1.68e-05 | 0.148871921 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=2; zoom=200%; dpr=2.0 |
| E2E calibrated A1-A9 | 69600 | 69601.74858 | 1.75 | 2.51e-05 | 65.90206859 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=2.0 |
| E2E calibrated C3-C4 | 8700 | 8700.372934 | 0.373 | 4.29e-05 | 56.291479 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=2.0 |
| E2E calibrated B5-I5 | 60900 | 60898.97849 | 1.02 | 1.68e-05 | 63.74479058 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200%; dpr=2.0 |

### `tests/gui/test_viewer.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| screen mark -> page x | 178.5830078 | 178.7170543 | 0.134 | 0.000751 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 504.75 | 0.384 | 0.00076 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 178.5830078 | 178.7158703 | 0.133 | 0.000744 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 178.5839844 | 178.7158703 | 0.132 | 0.000739 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 505.1367188 | 505.1445312 | 0.00781 | 1.55e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 178.5839844 | 179.0234375 | 0.439 | 0.00246 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 505.1367188 | 504.75 | 0.387 | 0.000766 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 357.1650391 | 357.75 | 0.585 | 0.00164 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.1396484 | 0.00586 | 1.16e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 714.75 | 0.436 | 0.000609 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 1010.263672 | 1010.496351 | 0.233 | 0.00023 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 715.1855469 | 1.14e-13 | 1.59e-16 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 1010.263672 | 1010.25 | 0.0137 | 1.35e-05 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 714.75 | 0.436 | 0.000609 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 2022.236328 | 2022.640625 | 0.404 | 0.0002 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 715.1806641 | 715.1865234 | 0.00586 | 8.19e-06 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page y | 2022.236328 | 2022.75 | 0.514 | 0.000254 | 0.75 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=50%; dpr=1.0 |
| screen mark -> page x | 178.5830078 | 178.6875 | 0.104 | 0.000585 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.125 | 0.00879 | 1.74e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 178.5830078 | 178.6875 | 0.104 | 0.000585 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.1540865 | 0.0203 | 4.02e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 178.5839844 | 178.6875 | 0.104 | 0.00058 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 505.1367188 | 505.1589693 | 0.0223 | 4.4e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 178.5839844 | 178.4609375 | 0.123 | 0.000689 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 505.1367188 | 505.125 | 0.0117 | 2.32e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 357.1650391 | 357.1875 | 0.0225 | 6.29e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.1540715 | 0.0203 | 4.02e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 715.3125 | 0.127 | 0.000178 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 1010.263672 | 1010.264876 | 0.0012 | 1.19e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 715.2025862 | 0.017 | 2.38e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 1010.263672 | 1010.264418 | 0.000746 | 7.39e-07 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 715.3125 | 0.127 | 0.000178 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 2022.236328 | 2022.251204 | 0.0149 | 7.36e-06 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 715.1806641 | 715.2035689 | 0.0229 | 3.2e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page y | 2022.236328 | 2022.1875 | 0.0488 | 2.41e-05 | 0.1875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=200%; dpr=1.0 |
| screen mark -> page x | 178.5830078 | 178.5592158 | 0.0238 | 0.000133 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.1576166 | 0.0238 | 4.72e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=0; rotation=0; uu=1.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 178.5830078 | 178.5584371 | 0.0246 | 0.000138 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.1100416 | 0.0237 | 4.7e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=5; rotation=90; uu=1.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 178.5839844 | 178.5584369 | 0.0255 | 0.000143 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 505.1367188 | 505.1124047 | 0.0243 | 4.81e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=7; rotation=90; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 178.5839844 | 178.5973381 | 0.0134 | 7.48e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 505.1367188 | 505.1571263 | 0.0204 | 4.04e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=14; rotation=270; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 357.1650391 | 357.147179 | 0.0179 | 5e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 505.1337891 | 505.1100414 | 0.0237 | 4.7e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=21; rotation=90; uu=1.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 715.1760994 | 0.00945 | 1.32e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 1010.263672 | 1010.244763 | 0.0189 | 1.87e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=38; rotation=90; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 715.2153255 | 0.0298 | 4.16e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 1010.263672 | 1010.284534 | 0.0209 | 2.07e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=47; rotation=270; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 715.1855469 | 715.1760992 | 0.00945 | 1.32e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 2022.236328 | 2022.224469 | 0.0119 | 5.86e-06 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=55; rotation=90; uu=10.0; zoom=800%; dpr=1.0 |
| screen mark -> page x | 715.1806641 | 715.1567466 | 0.0239 | 3.34e-05 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=1.0 |
| screen mark -> page y | 2022.236328 | 2022.234375 | 0.00195 | 9.66e-07 | 0.046875 | pt | 通过 | file=ref_geometry.pdf; page=61; rotation=270; uu=1.0; zoom=800%; dpr=1.0 |

### `tests/pdf/test_backend.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| render offset @ 0.5 px/pt | 0 | 0.845703125 | 0.846 | — | 1 | pt | 通过 | file=ref_geometry.pdf |
| render offset @ 1 px/pt | 0 | 0.3662109375 | 0.366 | — | 0.5 | pt | 通过 | file=ref_geometry.pdf |
| render offset @ 4 px/pt | 0 | 0.068359375 | 0.0684 | — | 0.125 | pt | 通过 | file=ref_geometry.pdf |
| render offset @ 10 px/pt | 0 | 0.02493668561 | 0.0249 | — | 0.05 | pt | 通过 | file=ref_geometry.pdf |

### `tests/pdf/test_mupdf_pitfalls.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| UU10 get_drawings A.x | 1437.734375 | 1437.734375 | 低于分辨率 | 低于分辨率 | 0.001 | pt | 通过 | file=ref_geometry.pdf; page=34; cond=A1 rot0 UU10 cropN; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| UU10 get_drawings B.y | 1215.693359 | 1215.693359 | 低于分辨率 | 低于分辨率 | 0.001 | pt | 通过 | page=34; cond=A1 rot0 UU10 cropN |
| float64 roundtrip @6400% | 1234.5678 | 1234.5678 | 2.27e-13 | 1.84e-16 | 1e-09 | pt | 通过 | lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=0; cropbox_offset=False; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=0; cropbox_offset=True; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=90; cropbox_offset=False; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=90; cropbox_offset=True; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=180; cropbox_offset=False; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=180; cropbox_offset=True; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=270; cropbox_offset=False; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max |get_drawings - truth| over 272 coords | 0 | 0 | 低于分辨率 | — | 0.001 | pt | 通过 | file=ref_geometry.pdf; rotation=270; cropbox_offset=True; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| max render offset over 128 marks (64 pages) | 0 | 0.03706676221 | 0.0371 | — | 0.0625 | pt | 通过 | file=ref_geometry.pdf; render_scale=8.0; lib=PyMuPDF 2.2 / MuPDF 1.28.6 |
| same, in render pixels | 0 | 0.2965340977 | 0.297 | — | 0.5 | px | 通过 | file=ref_geometry.pdf; render_scale=8.0 |

### `tests/pdf/test_render.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| tile mark x | 336.7578125 | 336.8333333 | 0.0755 | 0.000224 | 0.1666666667 | pt | 通过 | page=A4 rot90 UU10 cropY; render_scale=3.0 |
| tile mark y | 178.5839844 | 178.5 | 0.084 | 0.00047 | 0.1666666667 | pt | 通过 | page=A4 rot90 UU10 cropY; render_scale=3.0 |

### `tests/test_acceptance.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| acceptance tool: render vs vector, p95 | 0 | 0.2796073375 | 0.28 | — | 0.5 | render px | 通过 | file=ref_acmv_grid.pdf; page=0; samples=23 |
| acceptance tool: render vs vector, p95 | 0 | 0.3210250933 | 0.321 | — | 0.5 | render px | 通过 | file=ref_acmv_grid.pdf; page=1; samples=23 |
| acceptance tool: render vs vector, p95 | 0 | 0.3196694121 | 0.32 | — | 0.5 | render px | 通过 | file=ref_acmv_grid.pdf; page=2; samples=23 |
| acceptance tool: render vs vector, p95 | 0 | 0.3433788925 | 0.343 | — | 0.5 | render px | 通过 | file=ref_acmv_grid.pdf; page=3; samples=16 |

### `tests/test_session.py`

| 用例 | 参考值 | 软件值 | 绝对误差 | 相对误差 | 容差 | 单位 | 结果 | 测试条件 |
|---|---|---|---|---|---|---|---|---|
| paper length A1-A14 (unset scale) | 452.4 | 452.3999485 | 5.15e-05 | 1.14e-07 | 0.1870886692 | mm | 通过 | file=ref_acmv_grid.pdf; page=0 |
| nominal 1:250 A1-A14 | 113100 | 113099.9871 | 0.0129 | 1.14e-07 | 46.7721673 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200% |
| nominal 1:250 A1-A9 | 69600 | 69600.05832 | 0.0583 | 8.38e-07 | 46.7721673 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200% |
| nominal 1:250 A1-A2 | 8700 | 8699.985758 | 0.0142 | 1.64e-06 | 46.7721673 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0; zoom=200% |
| nominal 1:300 A1-A14 | 113100 | 113100.0732 | 0.0732 | 6.48e-07 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=1; rotation=0; zoom=200% |
| nominal 1:300 A1-A9 | 69600 | 69599.98942 | 0.0106 | 1.52e-07 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=1; rotation=0; zoom=200% |
| nominal 1:300 A1-A2 | 8700 | 8700.037435 | 0.0374 | 4.3e-06 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=1; rotation=0; zoom=200% |
| nominal 1:300 A1-A14 | 113100 | 113100.0732 | 0.0732 | 6.48e-07 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200% |
| nominal 1:300 A1-A9 | 69600 | 69599.98942 | 0.0106 | 1.52e-07 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200% |
| nominal 1:300 A1-A2 | 8700 | 8700.037435 | 0.0374 | 4.3e-06 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90; zoom=200% |
| derived N after 113100 calibration | 250 | 250.0000285 | 2.85e-05 | 1.14e-07 | 0.1033867771 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=0 |
| calibrated A1-A9 | 69600 | 69600.06625 | 0.0663 | 9.52e-07 | 54.9189551 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0 |
| calibrated C3-C4 | 8700 | 8699.98675 | 0.0133 | 1.52e-06 | 46.91034731 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0 |
| calibrated A5-I5 | 69600 | 69600.06625 | 0.0663 | 9.52e-07 | 54.9189551 | mm | 通过 | file=ref_acmv_grid.pdf; page=0; rotation=0 |
| derived N after 113100 calibration | 300 | 299.9998057 | 0.000194 | 6.48e-07 | 0.1488767323 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=1 |
| calibrated A1-A9 | 69600 | 69599.94435 | 0.0557 | 8e-07 | 65.90266423 | mm | 通过 | file=ref_acmv_grid.pdf; page=1; rotation=0 |
| calibrated C3-C4 | 8700 | 8699.928448 | 0.0716 | 8.22e-06 | 56.29237169 | mm | 通过 | file=ref_acmv_grid.pdf; page=1; rotation=0 |
| calibrated A5-I5 | 69600 | 69600.0477 | 0.0477 | 6.85e-07 | 65.90269111 | mm | 通过 | file=ref_acmv_grid.pdf; page=1; rotation=0 |
| derived N after 113100 calibration | 300 | 299.9998057 | 0.000194 | 6.48e-07 | 0.1488767323 | 1:N | 通过 | file=ref_acmv_grid.pdf; page=2 |
| calibrated A1-A9 | 69600 | 69599.94435 | 0.0557 | 8e-07 | 65.90266423 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90 |
| calibrated C3-C4 | 8700 | 8699.928448 | 0.0716 | 8.22e-06 | 56.29237169 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90 |
| calibrated A5-I5 | 69600 | 69600.0477 | 0.0477 | 6.85e-07 | 65.90269111 | mm | 通过 | file=ref_acmv_grid.pdf; page=2; rotation=90 |
| reduced 50% derived N | 200 | 200.0007234 | 0.000723 | 3.62e-06 | 0.8601809006 | 1:N | 通过 | file=ref_reduced.pdf; page=2 |
| reduced 50% deviation | 1 | 1.000007234 | 7.23e-06 | 7.23e-06 | 0.008601809006 | ratio | 通过 | file=ref_reduced.pdf; page=2 |
| reduced 50% 5 bays after calibration | 43500 | 43500.1378 | 0.138 | 3.17e-06 | 190.7950263 | mm | 通过 | file=ref_reduced.pdf; page=2 |
| site plan 1:300 region, 5 bays | 43500 | 43499.98047 | 0.0195 | 4.49e-07 | 56.12660076 | mm | 通过 | file=ref_acmv_grid.pdf; page=3 |

## 全部测试用例

| 测试 | 结果 |
|---|---|
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[2]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[1.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[1.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[1.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[1.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[1.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[2.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[2.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[2.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[2.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[2.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[4.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[4.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[4.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[4.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_e2e_measure_marks[4.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_shift_locks_on_screen_axis[0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_app.py::test_shift_locks_on_screen_axis[5]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-14]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-21]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-38]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-55]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-5]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-61]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-14]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-21]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-38]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-55]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-5]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-61]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-14]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-21]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-38]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-55]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-5]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-61]` | 通过 |
| `[QT_SCALE_FACTOR=1.25] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[2]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[1.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[1.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[1.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[1.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[1.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[2.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[2.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[2.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[2.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[2.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[4.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[4.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[4.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[4.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_e2e_measure_marks[4.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_shift_locks_on_screen_axis[0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_app.py::test_shift_locks_on_screen_axis[5]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-14]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-21]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-38]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-55]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-5]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-61]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-14]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-21]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-38]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-55]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-5]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-61]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-14]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-21]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-38]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-55]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-5]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-61]` | 通过 |
| `[QT_SCALE_FACTOR=1.5] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[2]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[1.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[1.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[1.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[1.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[1.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[2.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[2.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[2.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[2.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[2.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[4.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[4.0-24]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[4.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[4.0-49]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_e2e_measure_marks[4.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_shift_locks_on_screen_axis[0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_app.py::test_shift_locks_on_screen_axis[5]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-14]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-21]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-38]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-47]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-55]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-5]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-61]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-7]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-14]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-21]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-38]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-55]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-5]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-61]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-7]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-0]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-14]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-21]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-38]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-47]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-55]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-5]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-61]` | 通过 |
| `[QT_SCALE_FACTOR=2] tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-7]` | 通过 |
| `tests/core/test_affine.py::test_apply_inverse_roundtrip` | 通过 |
| `tests/core/test_affine.py::test_apply_many_matches_apply` | 通过 |
| `tests/core/test_affine.py::test_bad_rotation` | 通过 |
| `tests/core/test_affine.py::test_identity` | 通过 |
| `tests/core/test_affine.py::test_inverse_closed_form_vs_numpy` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_corners[0-corner0-expected0]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_corners[180-corner3-expected3]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_corners[270-corner4-expected4]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_corners[270-corner5-expected5]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_corners[90-corner1-expected1]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_corners[90-corner2-expected2]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_maps_page_onto_rotated_rect[0]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_maps_page_onto_rotated_rect[180]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_maps_page_onto_rotated_rect[270]` | 通过 |
| `tests/core/test_affine.py::test_page_rotation_maps_page_onto_rotated_rect[90]` | 通过 |
| `tests/core/test_affine.py::test_rejects_non_finite` | 通过 |
| `tests/core/test_affine.py::test_singular_raises` | 通过 |
| `tests/core/test_affine.py::test_then_matches_matrix_product` | 通过 |
| `tests/core/test_affine.py::test_then_order_is_first_self_then_other` | 通过 |
| `tests/core/test_calibration.py::test_70_7_percent_print` | 通过 |
| `tests/core/test_calibration.py::test_87mm_paper_at_1_to_100_is_8700mm` | 通过 |
| `tests/core/test_calibration.py::test_calibration_dict_roundtrip_is_exact` | 通过 |
| `tests/core/test_calibration.py::test_k_for_1_to_100_hand_value` | 通过 |
| `tests/core/test_calibration.py::test_known_distance_recovers_scale` | 通过 |
| `tests/core/test_calibration.py::test_method_enum_values_stable` | 通过 |
| `tests/core/test_calibration.py::test_nominal_k_rejects_bad[-100]` | 通过 |
| `tests/core/test_calibration.py::test_nominal_k_rejects_bad[0]` | 通过 |
| `tests/core/test_calibration.py::test_nominal_k_rejects_bad[inf]` | 通过 |
| `tests/core/test_calibration.py::test_nominal_k_rejects_bad[nan]` | 通过 |
| `tests/core/test_calibration.py::test_reduced_print_detected_spec_test_6` | 通过 |
| `tests/core/test_calibration.py::test_reference_line_validation` | 通过 |
| `tests/core/test_calibration.py::test_region_boundary_is_inclusive` | 通过 |
| `tests/core/test_calibration.py::test_resolve_zone_rules` | 通过 |
| `tests/core/test_calibration.py::test_status_per_method` | 通过 |
| `tests/core/test_calibration.py::test_u_k_formula_hand_value` | 通过 |
| `tests/core/test_calibration.py::test_verify_nominal_fail_stays_nominal` | 通过 |
| `tests/core/test_calibration.py::test_verify_nominal_pass_keeps_k_and_sets_u_k` | 通过 |
| `tests/core/test_calibration.py::test_verify_only_nominal` | 通过 |
| `tests/core/test_calibration.py::test_zone_innermost_wins` | 通过 |
| `tests/core/test_calibration.py::test_zone_tie_breaks_on_latest` | 通过 |
| `tests/core/test_measure.py::test_compute_is_deterministic` | 通过 |
| `tests/core/test_measure.py::test_nominal_shown_but_unverified` | 通过 |
| `tests/core/test_measure.py::test_real_length_blocked[scale0-\u672a\u8bbe\u5b9a]` | 通过 |
| `tests/core/test_measure.py::test_real_length_blocked[scale1-\u4e0d\u6309\u6bd4\u4f8b]` | 通过 |
| `tests/core/test_measure.py::test_real_length_blocked[scale2-\u5931\u6548]` | 通过 |
| `tests/core/test_measure.py::test_real_length_blocked[scale3-\u540c\u4e00\u6bd4\u4f8b\u533a\u57df]` | 通过 |
| `tests/core/test_measure.py::test_rotation_90_swaps_components` | 通过 |
| `tests/core/test_measure.py::test_spec_example_87mm_8700mm` | 通过 |
| `tests/core/test_measure.py::test_tolerance_03mm_fails_at_100_and_passes_at_200` | 通过 |
| `tests/core/test_measure.py::test_tolerance_includes_scale_uncertainty` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[181.0-0]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[181.0-180]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[181.0-270]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[181.0-90]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[268.0-0]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[268.0-180]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[268.0-270]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[268.0-90]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[3.0-0]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[3.0-180]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[3.0-270]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[3.0-90]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[359.0-0]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[359.0-180]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[359.0-270]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[359.0-90]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[40.0-0]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[40.0-180]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[40.0-270]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[40.0-90]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[50.0-0]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[50.0-180]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[50.0-270]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[50.0-90]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[95.0-0]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[95.0-180]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[95.0-270]` | 通过 |
| `tests/core/test_present.py::test_axis_lock_is_exact_on_screen[95.0-90]` | 通过 |
| `tests/core/test_present.py::test_derived_scale_message_for_check` | 通过 |
| `tests/core/test_present.py::test_derived_scale_message_for_reduced_print` | 通过 |
| `tests/core/test_present.py::test_paper_size_text_names_iso_size` | 通过 |
| `tests/core/test_present.py::test_quantity_text_exact_and_missing` | 通过 |
| `tests/core/test_present.py::test_quantity_text_user_limit_only_reduces_decimals` | 通过 |
| `tests/core/test_present.py::test_quantity_text_uses_uncertainty_for_decimals` | 通过 |
| `tests/core/test_present.py::test_scale_and_percent_text` | 通过 |
| `tests/core/test_present.py::test_tolerance_text` | 通过 |
| `tests/core/test_properties.py::test_compute_independent_of_view_state` | 通过 |
| `tests/core/test_properties.py::test_displayed_decimals_never_exceed_uncertainty` | 通过 |
| `tests/core/test_properties.py::test_page_device_page_roundtrip` | 通过 |
| `tests/core/test_properties.py::test_page_view_page_roundtrip` | 通过 |
| `tests/core/test_properties.py::test_picking_same_page_points_under_two_views_gives_same_length` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[0.0001-5]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[0.187-2]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[0.25-2]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[0.29-2]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[0.3-1]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[0.37-1]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[0.99-1]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[1.0-1]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[13.0-0]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[130.0--1]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[2e-07-8]` | 通过 |
| `tests/core/test_units.py::test_decimals_for_uncertainty[9.9-0]` | 通过 |
| `tests/core/test_units.py::test_decimals_rejects_bad[-1.0]` | 通过 |
| `tests/core/test_units.py::test_decimals_rejects_bad[0.0]` | 通过 |
| `tests/core/test_units.py::test_decimals_rejects_bad[inf]` | 通过 |
| `tests/core/test_units.py::test_decimals_rejects_bad[nan]` | 通过 |
| `tests/core/test_units.py::test_format_number[-0.004-2-0.00]` | 通过 |
| `tests/core/test_units.py::test_format_number[113100.0-0-113\u202f100]` | 通过 |
| `tests/core/test_units.py::test_format_number[12345.6--1-12\u202f350]` | 通过 |
| `tests/core/test_units.py::test_format_number[2.675-2-2.68]` | 通过 |
| `tests/core/test_units.py::test_format_number[87.0-1-87.0]` | 通过 |
| `tests/core/test_units.py::test_format_number[87.0-2-87.00]` | 通过 |
| `tests/core/test_units.py::test_format_number[8700.0-0-8\u202f700]` | 通过 |
| `tests/core/test_units.py::test_format_with_uncertainty_example_from_spec` | 通过 |
| `tests/core/test_units.py::test_length_units` | 通过 |
| `tests/core/test_units.py::test_nearest_iso[1189.0-841.0-A0]` | 通过 |
| `tests/core/test_units.py::test_nearest_iso[210.0-297.0-A4]` | 通过 |
| `tests/core/test_units.py::test_nearest_iso[420.0-297.0-A3]` | 通过 |
| `tests/core/test_units.py::test_nearest_iso[594.0-841.0-A1]` | 通过 |
| `tests/core/test_units.py::test_nearest_iso[841.0-594.0-A1]` | 通过 |
| `tests/core/test_units.py::test_nearest_iso_none_for_odd_sizes` | 通过 |
| `tests/core/test_units.py::test_pt_to_mm_constant` | 通过 |
| `tests/core/test_units.py::test_px_per_pt_at_100_percent` | 通过 |
| `tests/core/test_units.py::test_round_up_never_understates[0.1-1-0.1]` | 通过 |
| `tests/core/test_units.py::test_round_up_never_understates[0.187-2-0.19]` | 通过 |
| `tests/core/test_units.py::test_round_up_never_understates[0.3-1-0.3]` | 通过 |
| `tests/core/test_units.py::test_round_up_never_understates[12.01-0-13.0]` | 通过 |
| `tests/core/test_units.py::test_round_up_never_understates[130.0--1-130.0]` | 通过 |
| `tests/core/test_units.py::test_round_up_never_understates[131.0--1-140.0]` | 通过 |
| `tests/core/test_units.py::test_user_setting_can_only_reduce_decimals` | 通过 |
| `tests/core/test_view.py::test_clamped_keeps_page_visible` | 通过 |
| `tests/core/test_view.py::test_device_scale` | 通过 |
| `tests/core/test_view.py::test_fit_centres_page` | 通过 |
| `tests/core/test_view.py::test_page_to_view_at_100_percent` | 通过 |
| `tests/core/test_view.py::test_pick_sigma` | 通过 |
| `tests/core/test_view.py::test_rotation_in_chain` | 通过 |
| `tests/core/test_view.py::test_zoom_about_keeps_point_under_cursor` | 通过 |
| `tests/core/test_view.py::test_zoom_clamped` | 通过 |
| `tests/gui/test_app.py::test_click_click_and_esc_cancel` | 通过 |
| `tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[0]` | 通过 |
| `tests/gui/test_app.py::test_e2e_calibrate_113100_measure_69600_8700[2]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[1.0-0]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[1.0-24]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[1.0-47]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[1.0-49]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[1.0-7]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[2.0-0]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[2.0-24]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[2.0-47]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[2.0-49]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[2.0-7]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[4.0-0]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[4.0-24]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[4.0-47]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[4.0-49]` | 通过 |
| `tests/gui/test_app.py::test_e2e_measure_marks[4.0-7]` | 通过 |
| `tests/gui/test_app.py::test_e2e_reduced_print_detected` | 通过 |
| `tests/gui/test_app.py::test_e2e_regions_on_mixed_page` | 通过 |
| `tests/gui/test_app.py::test_history_delete_and_export` | 通过 |
| `tests/gui/test_app.py::test_nts_page_blocks_real_length` | 通过 |
| `tests/gui/test_app.py::test_pick_refused_while_rendering` | 通过 |
| `tests/gui/test_app.py::test_shift_locks_on_screen_axis[0]` | 通过 |
| `tests/gui/test_app.py::test_shift_locks_on_screen_axis[5]` | 通过 |
| `tests/gui/test_app.py::test_status_bar_paper_tolerance` | 通过 |
| `tests/gui/test_app.py::test_values_invariant_under_view_changes` | 通过 |
| `tests/gui/test_dpr.py::test_other_screen_scales[1.25]` | 通过 |
| `tests/gui/test_dpr.py::test_other_screen_scales[1.5]` | 通过 |
| `tests/gui/test_dpr.py::test_other_screen_scales[2]` | 通过 |
| `tests/gui/test_viewer.py::test_fit_and_zoom_limits` | 通过 |
| `tests/gui/test_viewer.py::test_page_switch_uses_each_pages_geometry` | 通过 |
| `tests/gui/test_viewer.py::test_pan_is_snapped_to_device_pixels` | 通过 |
| `tests/gui/test_viewer.py::test_pick_refused_while_rendering` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-0]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-14]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-21]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-38]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-47]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-55]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-5]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-61]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[0.5-7]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-0]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-14]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-21]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-38]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-47]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-55]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-5]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-61]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[2.0-7]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-0]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-14]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-21]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-38]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-47]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-55]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-5]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-61]` | 通过 |
| `tests/gui/test_viewer.py::test_screen_alignment_and_pick[8.0-7]` | 通过 |
| `tests/pdf/test_backend.py::test_backend_render_alignment[0.5]` | 通过 |
| `tests/pdf/test_backend.py::test_backend_render_alignment[1.0]` | 通过 |
| `tests/pdf/test_backend.py::test_backend_render_alignment[10.0]` | 通过 |
| `tests/pdf/test_backend.py::test_backend_render_alignment[4.0]` | 通过 |
| `tests/pdf/test_backend.py::test_geometry_signature_differs_between_pages` | 通过 |
| `tests/pdf/test_backend.py::test_line_segments_match_truth` | 通过 |
| `tests/pdf/test_backend.py::test_page_info_size_rotation_userunit` | 通过 |
| `tests/pdf/test_backend.py::test_sha256` | 通过 |
| `tests/pdf/test_backend.py::test_text_lines_in_page_coordinates[0]` | 通过 |
| `tests/pdf/test_backend.py::test_text_lines_in_page_coordinates[11]` | 通过 |
| `tests/pdf/test_backend.py::test_text_lines_in_page_coordinates[15]` | 通过 |
| `tests/pdf/test_backend.py::test_text_lines_in_page_coordinates[47]` | 通过 |
| `tests/pdf/test_backend.py::test_text_lines_in_page_coordinates[5]` | 通过 |
| `tests/pdf/test_backend.py::test_text_lines_in_page_coordinates[7]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_displaylist_render_equals_page_render` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_installed_versions_are_the_pinned_ones` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit1_userunit_in_rect_and_drawings_not_in_mediabox` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit2_matrix_inverse_is_float32_ours_is_float64` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit2_page_box_is_float32` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[0-False]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[0-True]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[180-False]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[180-True]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[270-False]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[270-True]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[90-False]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit3_pit4_drawings_unrotated_and_relative_to_cropbox[90-True]` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_pit5_rotation_matrix_ignores_userunit` | 通过 |
| `tests/pdf/test_mupdf_pitfalls.py::test_render_alignment_uses_our_rotation` | 通过 |
| `tests/pdf/test_render.py::test_renderer_newer_request_replaces_pending` | 通过 |
| `tests/pdf/test_render.py::test_renderer_renders_and_places_tiles` | 通过 |
| `tests/pdf/test_render.py::test_tile_clip` | 通过 |
| `tests/pdf/test_render.py::test_tiles_for_view_covers_visible_area` | 通过 |
| `tests/test_acceptance.py::test_alignment_detects_shifted_display` | 通过 |
| `tests/test_acceptance.py::test_alignment_detects_wrong_rotation` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_on_reference[0]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_on_reference[1]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_on_reference[2]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_on_reference[3]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_rotation_userunit_crop[0]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_rotation_userunit_crop[11]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_rotation_userunit_crop[15]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_rotation_userunit_crop[47]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_rotation_userunit_crop[49]` | 通过 |
| `tests/test_acceptance.py::test_alignment_passes_rotation_userunit_crop[7]` | 通过 |
| `tests/test_acceptance.py::test_evaluate_csv` | 通过 |
| `tests/test_acceptance.py::test_evaluate_csv_catches_wrong_value` | 通过 |
| `tests/test_acceptance.py::test_main_writes_report` | 通过 |
| `tests/test_acceptance.py::test_page_summary_finds_scale_texts` | 通过 |
| `tests/test_acceptance.py::test_paper_error_rule` | 通过 |
| `tests/test_acceptance.py::test_parse_pages` | 通过 |
| `tests/test_architecture.py::test_core_imports_no_qt_or_pdf_library` | 通过 |
| `tests/test_architecture.py::test_no_measurement_from_screen_pixels` | 通过 |
| `tests/test_architecture.py::test_only_mupdf_backend_imports_pymupdf` | 通过 |
| `tests/test_architecture.py::test_session_and_store_have_no_gui` | 通过 |
| `tests/test_session.py::test_calibrate_113100_then_measure[0]` | 通过 |
| `tests/test_session.py::test_calibrate_113100_then_measure[1]` | 通过 |
| `tests/test_session.py::test_calibrate_113100_then_measure[2]` | 通过 |
| `tests/test_session.py::test_calibration_across_regions_refused` | 通过 |
| `tests/test_session.py::test_calibration_history_kept` | 通过 |
| `tests/test_session.py::test_changed_file_invalidates_scale` | 通过 |
| `tests/test_session.py::test_changed_geometry_invalidates_scale` | 通过 |
| `tests/test_session.py::test_csv_export` | 通过 |
| `tests/test_session.py::test_history_persists_bit_exact` | 通过 |
| `tests/test_session.py::test_innermost_region_wins` | 通过 |
| `tests/test_session.py::test_nominal_scale_grid[0]` | 通过 |
| `tests/test_session.py::test_nominal_scale_grid[1]` | 通过 |
| `tests/test_session.py::test_nominal_scale_grid[2]` | 通过 |
| `tests/test_session.py::test_old_measurements_never_drift` | 通过 |
| `tests/test_session.py::test_reduced_print_detected` | 通过 |
| `tests/test_session.py::test_region_does_not_inherit_page_scale` | 通过 |
| `tests/test_session.py::test_regions_mixed_page` | 通过 |
| `tests/test_session.py::test_unset_page_shows_paper_length_only` | 通过 |
| `tests/test_session.py::test_verify_nominal_scale` | 通过 |
| `tests/test_session.py::test_verify_requires_nominal` | 通过 |
