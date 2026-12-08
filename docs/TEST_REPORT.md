# DrawingScale 测试报告

> 本文件由 `pytest --write-report` 自动生成，请勿手工修改。

## 运行环境

| 项目 | 值 |
|---|---|
| 日期 | 2026-12-08 21:35 |
| 平台 | Darwin 25.5.0 (arm64) |
| Python | 3.12.16 |
| DrawingScale | 0.1.0 |
| PyMuPDF | 2.2 (MuPDF 1.28.6) |
| NumPy | 2.5.5 |
| PySide6 / Qt | 6.12.1 / 6.12.1 |

## 汇总

- 测试用例：通过 **27**，失败 **0**，跳过 0
- 数值比对：通过 **55**，失败 **0**（共 55 项）
- 误差恰好为 0 的项写作「低于分辨率」：表示在 float64 精度下无法区分，不代表测量没有误差。

## 数值比对明细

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

## 全部测试用例

| 测试 | 结果 |
|---|---|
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
