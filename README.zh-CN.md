<div align="center">

<a href="#-可视化实景展示">
  <img src="docs/assets/hero-banner.svg" alt="Curved_Rod_Voxel_Model — 双尺度曲杆体素归档与 Python v2.0 兼容桥" width="100%" />
</a>

<br />

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/English-Switch-1e293b?style=for-the-badge" alt="Switch to English" /></a>
  &nbsp;
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-%E5%BD%93%E5%89%8D%E8%AF%AD%E8%A8%80-10b981?style=for-the-badge" alt="简体中文（当前语言）" /></a>
</p>

[![Bridge](https://img.shields.io/badge/python%20bridge-v2.0.0-10b981?style=for-the-badge&logo=python&logoColor=white)](https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/releases/tag/v2.0.0)
[![Upstream](https://img.shields.io/badge/powered%20by-CurviStrut--Lattice%20v2.0-0ea5e9?style=for-the-badge&logo=github&logoColor=white)](https://github.com/boynextdoor778/CurviStrut-Lattice/blob/main/README.zh-CN.md)
[![Archive](https://img.shields.io/badge/MATLAB%20archive-v2.0--matlab--baseline-f59e0b?style=for-the-badge)](https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/releases/tag/v2.0-matlab-baseline)
[![Tests](https://img.shields.io/badge/compat%20tests-14%20%2F%2014%20passing-22c55e?style=for-the-badge&logo=pytest&logoColor=white)](tests/test_compat_bridge.py)
[![License](https://img.shields.io/badge/license-MIT-8b5cf6?style=for-the-badge)](LICENSE)

<br />

**双尺度 Curved-X 曲杆体素历史归档与零复制 Python 兼容桥**
<br />
*完整保留全部 96 个历史 MATLAB/Abaqus 文件 —— 同时配备仅 227 行的纯 Python 兼容命令行，将全部几何构建、体素化、INP/STL 导出、压缩吸能复算与线弹性求解单向委托至 [**CurviStrut-Lattice v2.0**](https://github.com/boynextdoor778/CurviStrut-Lattice/blob/main/README.zh-CN.md)。*

<p>
  <a href="#-可视化实景展示">🎨 实景展示</a> •
  <a href="#%EF%B8%8F-零复制单向桥接架构">🏗️ 桥接架构</a> •
  <a href="#-60-秒快速上手">⚡ 快速上手</a> •
  <a href="#-matlab--python-一对一迁移表">🔄 迁移对照</a> •
  <a href="#%EF%B8%8F-历史-matlab-与-abaqus-双尺度工作流">🏛️ 原版工作流</a> •
  <a href="#-star-增长曲线与支持">⭐ Star 进度条</a>
</p>

</div>

---

> [!IMPORTANT]
> **仓库定位与版本说明（拓扑 A 架构）**
> - **纯 Python 统一主引擎**：[**`CurviStrut-Lattice v2.0`**](https://github.com/boynextdoor778/CurviStrut-Lattice/blob/main/README.zh-CN.md) 承载全部双几何族、向量化体素化、CPU/CUDA 线弹性求解、无头 OCCT CAD 与 Abaqus `B31`/`C3D6` 核心代码。
> - **本仓库（`Curved_Rod_Voxel_Model`）**：完整保留原双尺度 MATLAB/Abaqus 工作流（冻结在 Git Tag [`v2.0-matlab-baseline`](https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/releases/tag/v2.0-matlab-baseline) / `eaf6726`，与更早的单尺度 `v1.0` 分支 `de8300e` 明确区分），并新增极简纯 Python 兼容入口 `curved-rod-voxel`，**零重复求解器与几何实现**。

---

## 🎨 可视化实景展示

<div align="center">
  <img src="docs/assets/legacy16_showcase.png" alt="Curved-X 03 2x2x2 体素网格实景与 16 件历史构型 SEA 及压缩响应" width="100%" />
  <p><sub><b>图 1.</b> (A) 通过 <code>curved-rod-voxel generate</code> 实时生成的 <code>03</code> 号构型 <code>2×2×2</code> 体素预览（生产级 <code>80³</code> 4×4×4 阵列含 <code>738,304</code> 个 C3D8 单元与 <code>1,716,224</code> 个水密 STL 三角面）；(B) 直接由 <code>curved-rod-voxel postprocess</code> 从 <code>Sample_files/</code> 复现的 16 件历史构型比吸能（SEA）分布及 0–20% 压缩应力–应变曲线。</sub></p>
</div>

---

## 🏗️ 零复制单向桥接架构

```mermaid
flowchart LR
    subgraph OLD["完整保留的历史资产 (96 个文件)"]
        M1["2x2x2/ & 4x4x4/<br/>MATLAB .m + Abaqus .py"]
        M2["Sample_files/<br/>16 件公开 Curved-X 压缩曲线"]
    end

    subgraph BRIDGE["curved-rod-voxel 兼容桥 (227 行)"]
        C1["check-migration"]
        C2["legacy16"]
        C3["generate (1x1x1 · 2x2x2 · 4x4x4)"]
        C4["postprocess"]
        C5["solve-linear"]
    end

    subgraph UPSTREAM["CurviStrut-Lattice v2.0 (上游主引擎)"]
        U1["curvistrut.geometry<br/>CurvedXSpec · rκ 门禁"]
        U2["curvistrut.voxel<br/>C3D8 INP · 水密 STL"]
        U3["curvistrut.metrics & fem<br/>压缩 SEA · PCG/VLD 求解"]
    end

    M2 --> C2
    M2 --> C4
    C1 --> U1
    C2 --> U1
    C3 --> U2
    C4 --> U3
    C5 --> U3
    M1 -.->|"历史口径复现"| C3

    classDef legacy fill:#1f2937,stroke:#f59e0b,stroke-width:1.4px,color:#fef3c7
    classDef bridge fill:#052e16,stroke:#34d399,stroke-width:1.6px,color:#ecfdf5
    classDef upstream fill:#0f172a,stroke:#38bdf8,stroke-width:1.6px,color:#f1f5f9
    class M1,M2 legacy
    class C1,C2,C3,C4,C5 bridge
    class U1,U2,U3 upstream
```

---

## ⚡ 60 秒快速上手

将本仓库与 [`CurviStrut-Lattice`](https://github.com/boynextdoor778/CurviStrut-Lattice) 并列放置（或直接 `pip install -e .` 关联 `curvistrut-lattice>=2.0.0`）：

```powershell
$env:PYTHONPATH = 'src;..\CurviStrut-Lattice\src'

python -B -m curved_rod_voxel_compat check-migration
python -B -m curved_rod_voxel_compat legacy16
python -B -m curved_rod_voxel_compat generate --radius 0.03200102937 --bend-amp 0.06510265268 --repeat 2 --n-voxel 80 --out compat-output/cell222
python -B -m curved_rod_voxel_compat postprocess --samples Sample_files --out compat-output/compression
python -B -m curved_rod_voxel_compat solve-linear --out compat-output/linear
python -B -m pytest -p no:cacheprovider -v tests/test_compat_bridge.py
```

### 极简 Python API

```python
from curved_rod_voxel_compat import check_migration, legacy16, generate, postprocess, solve_linear

cell = generate(
    "compat-output/cell111",
    radius=0.03200102937,
    bend_amp=0.06510265268,
    repeat=1,
    n_voxel=80,
)
print("体素数:", cell["voxels"], "水密 STL 三角面数:", cell["surface"]["triangles"])
```

### 兼容桥 CLI 速查（入口命令：`curved-rod-voxel`）

| 子命令 | 核心功能与核验行为 |
| --- | --- |
| **`check-migration`** | 调用上游核心 `self-check`，打印运行时状态与全部 MATLAB→Python 脚本映射。 |
| **`legacy16`** | 对照 [`Sample_files/summary_metrics.csv`](Sample_files/summary_metrics.csv) 精确验证 **16/16** 单胞体素数（0 误差），分流 9 件折叠风险（`rκ ≥ 1`）与 7 件可扫掠构型。 |
| **`generate`** | 导出 `centerline.json`、旧集合名紧凑 `mesh_only` C3D8 `voxel.inp`（`N_BOTTOM_FIX`、`N_TOP_FIX`、`EALL`）、水密审计后的二进制 `voxel.stl` 与 `summary.json`。如实拦截非流形网格（如 `10` 号样本在 `80³` 下存在 32 条非流形边）。 |
| **`postprocess`** | 从 `Sample_files/*_all_response.csv` 精准复现全部 16 件历史压缩指标表（10 位有效数字、`80 mm` 高度、`6,400 mm²` 名义面积、`1 g/cm³` SEA 参考密度、2% 初始模量拟合）。 |
| **`solve-linear`** | 在连通 `6³` 曲杆单胞上执行零 Abaqus 纯 CPU 线弹性 PCG 静刚度、重力沉降、12 阶模态与 7–200 Hz VLD 冒烟筛查（`--load-g 500`，η ∈ {0, 0.02}）。 |

> [!NOTE]
> 所有子命令输出结构化 JSON 并默认写入 `compat-output/<command>/`（传入新 `--out` 目录可保留历史结果）。完整核验记录见 [run_meta_phase2d.json](run_meta_phase2d.json)（`14/14` 测试通过，`0` 复制代码）。

---

## 🔄 MATLAB → Python 一对一迁移表

Python 兼容命令直接通过内存中的 `VoxelGrid` 传递数据，省去海量 `.mat` 中间文件，同时完整保留原 MATLAB/Abaqus 脚本供大变形非线性压缩与 ODB 后处理使用。

| 原 MATLAB / Python 脚本 | 兼容桥命令（`curved-rod-voxel`） | 上游 `CurviStrut-Lattice v2.0` 核心接口 |
| --- | --- | --- |
| `batch_generate_curved_x.m` | `generate --radius … --bend-amp …` | 定义单组 `geometry.CurvedXSpec` |
| `write_curved_x_topology.m` | `generate` | `geometry.centerline.write_centerline`（每胞 8 根曲杆） |
| `GenerateVoxel.m` | `generate --n-voxel 80` | `voxel.voxelize(..., legacy_grid=True)` |
| `save_sample_mat.m` | `generate --repeat 1` | 内存中持有 `1×1×1` `voxel.VoxelGrid` |
| `save_repeat222_mat.m` | `generate --repeat 2` | `voxel.voxelize` 生成 `2×2×2` 阵列 |
| `save_repeat444_mat.m` | `generate --repeat 4` | `voxel.voxelize` 生成 `4×4×4` 阵列 |
| `batch_repeat222_and_export_inp.m` | `generate --repeat 2` | `voxel.export_inp.write_inp`（`2×2×2`） |
| `batch_repeat444_and_export_inp.m` | `generate --repeat 4` | `voxel.export_inp.write_inp`（`4×4×4`） |
| `export_mat_voxel_to_abaqus_inp.m` | `generate` | `write_inp`（旧集名 `N_BOTTOM_FIX` / `N_TOP_FIX` / `EALL`） |
| `batch_export_mat_voxel_to_stl_222.m` | `generate --repeat 2` | `voxel.export_stl.write_stl`（`2×2×2`） |
| `batch_export_mat_voxel_to_stl_444.m` | `generate --repeat 4` | `voxel.export_stl.write_stl`（`4×4×4`） |
| `export_one_mat_to_stl.m` | `generate` | 直接从内存网格写入 `write_stl` |
| `export_voxel_to_stl_binary.m` | `generate` | `write_stl` + `audit_stl` 水密审计 |
| `postprocess_summary_and_plots.py` | `postprocess` | `metrics.compression.from_response_csv` |
| `abaqus_batch_run_all.py` | `solve-linear` | `metrics.vibration.solve_grid`（线弹性筛查；20% 大变形压缩与 ODB 提取仍保留原脚本） |

---

## 🏛️ 历史 MATLAB 与 Abaqus 双尺度工作流

原 `2x2x2/`、`4x4x4/`、`Sample_files/` 及 [`3D_print_note.txt`](3D_print_note.txt) 全部原封保留，点击下方即可展开原双尺度 MATLAB/Abaqus 操作步骤。

<details>
<summary><b>📂 点击展开原版 MATLAB + Abaqus 双尺度工作流指南（<code>v2.0-matlab-baseline</code>）</b></summary>
<br />

### 1. MATLAB 体素与 STL/INP 生成

```matlab
% 2x2x2 双尺度打印/快速验证分支
cd('2x2x2')
batch_generate_curved_x
batch_repeat222_and_export_inp
batch_export_mat_voxel_to_stl_222

% 4x4x4 批量仿真分支
cd('4x4x4')
batch_generate_curved_x
batch_repeat444_and_export_inp
batch_export_mat_voxel_to_stl_444
```

### 2. Abaqus 压缩仿真与后处理

```powershell
# 2x2x2 (H0 = 40 mm, 压缩位移 -8 mm) 或 4x4x4 (H0 = 80 mm, 压缩位移 -16 mm)
Set-Location "2x2x2"
abaqus cae noGUI=abaqus_batch_run_all.py
python postprocess_summary_and_plots.py
```

### 3. 3D 打印与关键参数提示

- 默认体素步长：`voxelSize = [0.25 0.25 0.25]`（每 20 mm 单胞 `80³`）。
- TPU 实打推荐杆径：`radiusMin = 0.075`（~3.0 mm 直径）至 `radiusMax = 0.100`（~4.0 mm 直径）；原薄杆仿真范围为 `0.032–0.041`。
- Bambu Studio 切片与 TPU + PVA 支撑建议详见 [`3D_print_note.txt`](3D_print_note.txt)。

### 版本沿革

- **`v1.0` 分支（`de8300e`）**：初版单尺度（`4x4x4`）MATLAB–Abaqus 曲杆体素仿真工作流。
- **`v2.0-matlab-baseline` Tag（`eaf6726`）**：双尺度 `2x2x2` / `4x4x4` 仿真与 3D 打印工作流。
- **`v2.0.0`（`main`）**：新增零复制 Python 兼容桥（`curved-rod-voxel`），单向委托至 [`CurviStrut-Lattice v2.0`](https://github.com/boynextdoor778/CurviStrut-Lattice/blob/main/README.zh-CN.md)。

</details>

---

## 📄 开源协议

本项目基于 **[MIT License](LICENSE)** 发布。

---

## ⭐ Star 增长曲线与支持

<div align="center">

<p>
  <a href="https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/stargazers">
    <img src="https://img.shields.io/github/stars/boynextdoor778/Curved_Rod_Voxel_Model?style=for-the-badge&logo=github&label=Voxel%20Model%20STARS&color=10b981&labelColor=0f172a" alt="Curved_Rod_Voxel_Model Stars" />
  </a>
  &nbsp;
  <a href="https://github.com/boynextdoor778/CurviStrut-Lattice/stargazers">
    <img src="https://img.shields.io/github/stars/boynextdoor778/CurviStrut-Lattice?style=for-the-badge&logo=github&label=CurviStrut-Lattice%20STARS&color=f59e0b&labelColor=0f172a" alt="CurviStrut-Lattice Stars" />
  </a>
  &nbsp;
  <a href="https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/network/members">
    <img src="https://img.shields.io/github/forks/boynextdoor778/Curved_Rod_Voxel_Model?style=for-the-badge&logo=github&label=FORKS&color=38bdf8&labelColor=0f172a" alt="Forks" />
  </a>
</p>

<p><sub>如果这份双尺度体素工作流或纯 Python 兼容桥对你的曲杆点阵建模与 3D 打印有帮助，欢迎点亮右上角 <b>⭐ Star</b> 支持！</sub></p>

| 🚀 启航 (`1 ⭐`) | 🌱 早期用户 (`10 ⭐`) | 🔥 社区共建 (`50 ⭐`) | 🏆 开源基准库 (`100 ⭐`) |
| :---: | :---: | :---: | :---: |
| 双尺度归档 + v2 兼容桥 | 社区反馈与用例交流 | 丰富预设与打印指南 | 完整曲杆超结构开源生态 |

<br />

<a href="https://www.star-history.com/#boynextdoor778/Curved_Rod_Voxel_Model&boynextdoor778/CurviStrut-Lattice&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=boynextdoor778/Curved_Rod_Voxel_Model,boynextdoor778/CurviStrut-Lattice&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=boynextdoor778/Curved_Rod_Voxel_Model,boynextdoor778/CurviStrut-Lattice&type=Date" />
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=boynextdoor778/Curved_Rod_Voxel_Model,boynextdoor778/CurviStrut-Lattice&type=Date" width="85%" />
  </picture>
</a>

</div>
