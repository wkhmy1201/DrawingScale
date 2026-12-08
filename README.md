# DrawingScale

在 PDF 工程图纸上量 A→B 的距离：同时给出**图纸长度**（按 100% 原尺寸打印）和按比例换算的**真实长度**，并给出误差 ±U。

- 只用页面坐标计算，从不用屏幕像素算长度；缩放、平移、改窗口大小都不会改变结果。
- 每页（或页内每个区域）单独设比例：标准比例、不按比例（NTS）、已知距离校准、用已知距离核对图签比例。
- 比例没设、不按比例、文件已改变、A/B 跨区域时，**不给真实长度**，并说明原因；图纸长度照常显示。
- 精度要求：图纸上误差 ≤ 0.3 mm。状态栏实时显示当前放大倍数下的点选误差（✔/✘）。

## 安装（需要 Python 3.12）

macOS：

```bash
python3.12 -m venv .venv
```

```bash
.venv/bin/python -m pip install --no-deps -r requirements.txt
```

Windows（PowerShell 或 cmd）：

```bash
py -3.12 -m venv .venv
```

```bash
.venv\Scripts\python -m pip install --no-deps -r requirements.txt
```

`--no-deps` 是故意的：所有依赖已在 `requirements.txt` 里锁定版本。

## 运行

```bash
.venv/bin/python -m drawingscale 图纸.pdf --page 10
```

（Windows 把 `.venv/bin/python` 换成 `.venv\Scripts\python`。）

操作：

| 操作 | 方法 |
|---|---|
| 缩放 | 滚轮 / 触控板捏合 / 工具栏缩放框 / `+` `-` / `Ctrl+0` 适合页面 |
| 平移 | “浏览”工具拖动；任何工具下按住空格拖动或中键拖动；触控板双指滑动 |
| 测量（M） | 点 A 再点 B，或按住拖动；中间可以缩放、平移；`Shift` 锁定水平/垂直；`Esc` 取消 |
| 校准（C） | 点已知距离两端，输入真实距离（如轴线 1→14 = 113100 mm） |
| 核对（V） | 先选图签比例，再点已知距离两端，检查比例对不对 |
| 区域（R） | 框出用另一比例的图（如 NTS 位置图、1:300 总图），再给它设比例 |
| 翻页 | `PageUp` / `PageDown` / 工具栏 |

测量记录在下方表格，可删除、写备注、导出 CSV（Excel 可直接打开）。

## 测试

```bash
.venv/bin/python -m pytest -q --write-report
```

生成 [docs/TEST_REPORT.md](docs/TEST_REPORT.md)：每一项数值比对的参考值、软件值、误差、容差和测试条件。GUI 测试默认不弹窗口（offscreen）；设 `DS_GUI_NATIVE=1` 可在真实窗口里跑。

## 文档

- [docs/MATH.md](docs/MATH.md)：坐标、公式、不确定度、比例状态、PDF 组件实测行为、保存与失效规则
- [docs/TEST_REPORT.md](docs/TEST_REPORT.md)：自动生成的测试报告
- [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md)：在有正式图纸的电脑上做验收的步骤

## 许可说明

PDF 显示与解析用 PyMuPDF（AGPL-3.0），全部封装在 `drawingscale/pdf/mupdf_backend.py`，可替换为其他实现（接口见 `drawingscale/pdf/backend.py`）。
