# NumPy Data Viewer (.npy / .npz)

一个针对 NumPy 的数据文件 `.npy` 和 `.npz` 的现代桌面 GUI 可视化工具。界面基于 PySide6 (Qt for Python) 构建，配以精美现代的暗黑主题（Dark Mode），集成了 Matplotlib 提供交互式热力图和折线图绘制，并能流畅处理超大型矩阵。

---

## 🌟 核心特性

1. **图形化界面 (GUI)**：基于 PySide6 打造的现代暗色系界面，配以优雅的卡片布局和微交互，提升数据查看体验。
2. **Windows 默认软件支持**：提供一键注册脚本，双击 `.npy` 或 `.npz` 文件即可直接在工具中打开。
3. **表格视图 (Table View)**：使用自定义虚拟数据模型（Virtual Table Model），按需渲染单元格，即使是数万行的大型矩阵，也能顺畅滚动、不卡顿。
4. **可视化图像视图 (Visual View)**：
   * **1D 数组**：自动绘制交互式折线图，支持网格线开关。
   * **2D 数组**：自动渲染为热力图/灰度图，支持十余种色彩映射表（Colormap）如 `viridis`、`plasma`、`gray` 的实时切换，以及 Aspect 比率调节和颜色条（Colorbar）显示。
   * **交互工具栏**：支持缩放（Zoom）、平移（Pan）以及将可视化图像直接保存为 PNG/PDF 格式。
5. **多维数据切片 (N-D Slicing)**：对于 3D 及以上的数组，左侧控制面板会自动生成对应的维度滑块，拖动即可切换当前渲染的 2D 切片。
6. **NPZ 归档支持**：左侧自动加载 `.npz` 归档内的所有数组键值，支持点击列表快速切换当前查看的数组。
7. **全窗拖拽加载 (Drag & Drop)**：支持将文件直接从资源管理器拖入窗口内直接读取。
8. **数据属性与统计**：自动提取数组 Shape、Dtype、占用大小以及当前切片的 Min、Max、Mean、Std 和非零项数量。

---

## 📂 项目结构

```text
d:\numpy-viewer\
├── src/
│   ├── __init__.py          # 模块包标记
│   ├── main.py              # 主程序入口 (GUI 构建与逻辑调度)
│   ├── data_loader.py       # 数据加载引擎 (支持 N-D 数组切片及 npz 解析)
│   ├── table_model.py       # 高效虚拟表格视图模型
│   ├── plot_widget.py       # Matplotlib 数据绘图画布组件
│   └── styles.py            # 精美的 QSS 样式表 (暗黑卡片风格)
├── test_data/               # 生成的测试数据文件夹 (执行测试脚本后生成)
├── generate_test_data.py    # 测试数据生成器 (包含 1D, 2D, 3D, 超大矩阵和 NPZ)
├── verify_data_engine.py    # 数据引擎单元测试脚本
├── register_association.py  # Windows 注册表文件关联脚本 (免管理员权限)
├── build_exe.py             # PyInstaller 一键编译 EXE 脚本
├── requirements.txt         # 依赖项清单
└── README.md                # 本说明文档
```

---

## 🚀 快速上手指南

### 1. 安装依赖

进入项目根目录并激活您的虚拟环境，运行以下命令安装所需依赖（包含 PySide6 和 PyInstaller）：

```bash
pip install -r requirements.txt
```

### 2. 生成测试数据

工具内附带测试数据生成脚本。您可以运行以下命令生成用于测试的各种维度的 `.npy` 和 `.npz` 文件：

```bash
python generate_test_data.py
```
这将在 `test_data/` 目录下生成以下测试文件：
* `test_1d.npy`：1D 浮点数正弦波数据。
* `test_2d_int.npy`：2D 乘法九九乘法表矩阵。
* `test_3d.npy`：3D 连续的环状切片图像数据（Shape: (5, 256, 256)）。
* `test_large.npy`：超大 2D 浮点矩阵（Shape: (5000, 5000)），用于测试虚拟表格滚动性能。
* `test_archive.npz`：包含不同数据类型的压缩包。

### 3. 运行源码测试

在开发状态下，您可以通过 Python 直接启动主界面：

```bash
python src/main.py
```

您也可以在命令行中直接追加文件路径来直接加载文件：

```bash
python src/main.py test_data/test_3d.npy
```

### 4. 运行数据引擎测试

运行单元测试确保切片与数值解析正常：

```bash
python verify_data_engine.py
```

---

## 📦 编译与 Windows 文件关联配置

要想将本软件设置为双击打开 `.npy` 和 `.npz` 文件的默认软件，必须将其打包为 `.exe` 文件并注册关联。

### 第一步：一键打包为 EXE

在终端中运行打包脚本：

```bash
python build_exe.py
```
* 打包完成后，将在 `dist/` 目录下生成一个独立的单文件可执行程序 **`numpy_viewer.exe`**。
* 此 EXE 已经配置为运行时不显示黑色的命令行控制台窗口（No-Console）。

### 第二步：注册 Windows 文件关联

运行注册脚本：

```bash
python register_association.py
```
* **工作机制**：该脚本会自动检测 `dist/` 目录下打包好的 `numpy_viewer.exe`，并在 Windows 注册表的 `HKEY_CURRENT_USER\Software\Classes` 中写入 `.npy` 和 `.npz` 的打开命令（HKCU 写入**无需管理员权限**）。
* **应用效果**：运行后脚本会自动刷新 Windows 资源管理器外壳。现在，您可以直接在 Windows 文件夹中双击任何 `.npy` 或 `.npz` 文件，系统都会默认调起该程序并直接加载对应的数据内容。

---

## 🎨 界面交互提示

* **图像缩放与平移**：使用绘图区域下方的 Matplotlib 工具栏，点击“放大镜”拉框放大，或点击“十字箭头”拖拽平移。点击“小房子”可恢复初始视图。
* **保存图像**：点击工具栏最右侧的“软盘”按钮，可直接将绘制的热力图或折线图导出为 PNG、PDF 等格式。
* **数据表格拷贝**：在表格视图（Table View）中，您可以直接双击数值查看完整浮点精度，或直接用鼠标拉选需要的数据范围。
