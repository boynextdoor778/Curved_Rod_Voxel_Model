<div align="center">

<a href="#-visual-showcase">
  <img src="docs/assets/hero-banner.svg" alt="Curved_Rod_Voxel_Model — Dual-Scale Curved-X Voxel Archive and Python v2.0 Bridge" width="100%" />
</a>

<br />

<p>
  <a href="README.md"><img src="https://img.shields.io/badge/English-Active-0ea5e9?style=for-the-badge" alt="English (Active)" /></a>
  &nbsp;
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-%E4%B8%80%E9%94%AE%E5%88%87%E6%8D%A2-1e293b?style=for-the-badge" alt="切换到简体中文" /></a>
</p>

[![Bridge](https://img.shields.io/badge/python%20bridge-v2.0.0-10b981?style=for-the-badge&logo=python&logoColor=white)](https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/releases/tag/v2.0.0)
[![Upstream](https://img.shields.io/badge/powered%20by-CurviStrut--Lattice%20v2.0-0ea5e9?style=for-the-badge&logo=github&logoColor=white)](https://github.com/boynextdoor778/CurviStrut-Lattice)
[![Archive](https://img.shields.io/badge/MATLAB%20archive-v2.0--matlab--baseline-f59e0b?style=for-the-badge)](https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/releases/tag/v2.0-matlab-baseline)
[![Tests](https://img.shields.io/badge/compat%20tests-14%20%2F%2014%20passing-22c55e?style=for-the-badge&logo=pytest&logoColor=white)](tests/test_compat_bridge.py)
[![License](https://img.shields.io/badge/license-MIT-8b5cf6?style=for-the-badge)](LICENSE)

<br />

**Dual-Scale Curved-X Voxel Archive & Zero-Duplication Python Compatibility Bridge**
<br />
*All 96 historical MATLAB/Abaqus files preserved intact — now paired with a 227-line pure-Python CLI delegating 100% of geometry, voxelization, INP/STL export, compression metrics, and linear mechanics to [**CurviStrut-Lattice v2.0**](https://github.com/boynextdoor778/CurviStrut-Lattice).*

<p>
  <a href="#-visual-showcase">🎨 Visual Showcase</a> •
  <a href="#%EF%B8%8F-zero-duplication-bridge-architecture">🏗️ Architecture</a> •
  <a href="#-60-second-quick-start">⚡ Quick Start</a> •
  <a href="#-matlab--python-migration-map">🔄 Migration Map</a> •
  <a href="#%EF%B8%8F-historical-matlab-and-abaqus-workflow">🏛️ Legacy MATLAB/Abaqus</a> •
  <a href="#-star-history--support">⭐ Star Progress</a>
</p>

</div>

---

> [!IMPORTANT]
> **Repository Role & Version Clarity (Topology A)**
> - **Main pure-Python engine**: [**`CurviStrut-Lattice v2.0`**](https://github.com/boynextdoor778/CurviStrut-Lattice) hosts all unified geometry, voxelization, linear FEM (`CPU`/`CUDA`), headless OCCT CAD, and Abaqus `B31`/`C3D6` implementations.
> - **This repository (`Curved_Rod_Voxel_Model`)**: preserves the original dual-scale MATLAB/Abaqus workflow (frozen at Git tag [`v2.0-matlab-baseline`](https://github.com/boynextdoor778/Curved_Rod_Voxel_Model/releases/tag/v2.0-matlab-baseline) on `eaf6726`, distinct from the earlier `v1.0` branch at `de8300e`) and adds a lightweight unidirectional Python bridge (`curved-rod-voxel`) with **zero duplicated solver or geometry code**.

---

## 🎨 Visual Showcase

<div align="center">
  <img src="docs/assets/legacy16_showcase.png" alt="Curved-X 03 2x2x2 Voxel Mesh and 16 Published Designs SEA & Compression Landscape" width="100%" />
  <p><sub><b>Figure 1.</b> (A) Live <code>curved-rod-voxel generate</code> 3D voxel mesh preview of design <code>03</code> (production <code>80³</code> 4×4×4 array contains <code>738,304</code> C3D8 elements and <code>1,716,224</code> watertight STL triangles); (B) Specific Energy Absorption (SEA) and 0–20% compression traces reproduced directly from <code>Sample_files/</code> via <code>curved-rod-voxel postprocess</code>.</sub></p>
</div>

---

## 🏗️ Zero-Duplication Bridge Architecture

```mermaid
flowchart LR
    subgraph OLD["Preserved MATLAB Archive (96 Files)"]
        M1["2x2x2/ & 4x4x4/<br/>MATLAB .m + Abaqus .py"]
        M2["Sample_files/<br/>16 Published Curved-X Curves"]
    end

    subgraph BRIDGE["curved-rod-voxel CLI (227 LOC)"]
        C1["check-migration"]
        C2["legacy16"]
        C3["generate (1x1x1 · 2x2x2 · 4x4x4)"]
        C4["postprocess"]
        C5["solve-linear"]
    end

    subgraph UPSTREAM["CurviStrut-Lattice v2.0 (Upstream Engine)"]
        U1["curvistrut.geometry<br/>CurvedXSpec · rκ Gate"]
        U2["curvistrut.voxel<br/>C3D8 INP · Watertight STL"]
        U3["curvistrut.metrics & fem<br/>Compression SEA · PCG/VLD"]
    end

    M2 --> C2
    M2 --> C4
    C1 --> U1
    C2 --> U1
    C3 --> U2
    C4 --> U3
    C5 --> U3
    M1 -.->|"reference parity"| C3

    classDef legacy fill:#1f2937,stroke:#f59e0b,stroke-width:1.4px,color:#fef3c7
    classDef bridge fill:#052e16,stroke:#34d399,stroke-width:1.6px,color:#ecfdf5
    classDef upstream fill:#0f172a,stroke:#38bdf8,stroke-width:1.6px,color:#f1f5f9
    class M1,M2 legacy
    class C1,C2,C3,C4,C5 bridge
    class U1,U2,U3 upstream
```

---

## ⚡ 60-Second Quick Start

Place this repository alongside a checkout of [`CurviStrut-Lattice`](https://github.com/boynextdoor778/CurviStrut-Lattice) (or install `pip install -e .` with `curvistrut-lattice>=2.0.0`):

```powershell
$env:PYTHONPATH = 'src;..\CurviStrut-Lattice\src'

python -B -m curved_rod_voxel_compat check-migration
python -B -m curved_rod_voxel_compat legacy16
python -B -m curved_rod_voxel_compat generate --radius 0.03200102937 --bend-amp 0.06510265268 --repeat 2 --n-voxel 80 --out compat-output/cell222
python -B -m curved_rod_voxel_compat postprocess --samples Sample_files --out compat-output/compression
python -B -m curved_rod_voxel_compat solve-linear --out compat-output/linear
python -B -m pytest -p no:cacheprovider -v tests/test_compat_bridge.py
```

### Minimal Python API

```python
from curved_rod_voxel_compat import check_migration, legacy16, generate, postprocess, solve_linear

cell = generate(
    "compat-output/cell111",
    radius=0.03200102937,
    bend_amp=0.06510265268,
    repeat=1,
    n_voxel=80,
)
print("Voxels:", cell["voxels"], "Watertight STL triangles:", cell["surface"]["triangles"])
```

### Bridge CLI Reference (Console Entry Point: `curved-rod-voxel`)

| Command | Purpose & Verified Behavior |
| --- | --- |
| **`check-migration`** | Runs upstream core `self-check` and prints runtime info and MATLAB→Python script mappings. |
| **`legacy16`** | Verifies all **16/16** unit-cell voxel counts against [`Sample_files/summary_metrics.csv`](Sample_files/summary_metrics.csv) (0 error) and routes 9 fold-risk (`rκ ≥ 1`) vs 7 sweep-safe candidates. |
| **`generate`** | Exports `centerline.json`, compact `mesh_only` C3D8 `voxel.inp` (`LATTICE` / `LATTICE-1`, sets `N_BOTTOM_FIX`, `N_TOP_FIX`, `EALL`), audited binary `voxel.stl`, and `summary.json`. Honestly flags nonmanifold geometries (e.g., design `10` has 32 nonmanifold edges at `80³`). |
| **`postprocess`** | Reconstructs `summary_metrics.csv` (10 significant digits) from all 16 `Sample_files/*_all_response.csv` traces (`80 mm` height, `6,400 mm²` nominal area, `1 g/cm³` SEA reference density, 2% initial modulus fit). |
| **`solve-linear`** | Runs zero-Abaqus CPU linear PCG stiffness, gravity sag, 12 modes, and 7–200 Hz VLD smoke screening (`--load-g 500`, η ∈ {0, 0.02}) on a connected `6³` Curved-X cell. |

> [!NOTE]
> Each CLI command emits structured JSON and writes outputs under `compat-output/<command>/` (pass a fresh `--out` directory to keep previous runs). Verified in [run_meta_phase2d.json](run_meta_phase2d.json) (`14/14` tests passing, `0` code duplication).

---

## 🔄 MATLAB → Python Migration Map

The Python commands take explicit design parameters and pass `VoxelGrid` objects in memory (eliminating intermediate `.mat` files while keeping MATLAB scripts available for random batch sampling and Abaqus nonlinear ODB jobs).

| Legacy MATLAB / Python Script | Bridge Command (`curved-rod-voxel`) | Upstream `CurviStrut-Lattice v2.0` Operation |
| --- | --- | --- |
| `batch_generate_curved_x.m` | `generate --radius … --bend-amp …` | Define one `geometry.CurvedXSpec` per call |
| `write_curved_x_topology.m` | `generate` | `geometry.centerline.write_centerline` (8 arms/cell) |
| `GenerateVoxel.m` | `generate --n-voxel 80` | `voxel.voxelize(..., legacy_grid=True)` |
| `save_sample_mat.m` | `generate --repeat 1` | Keep `1×1×1` `voxel.VoxelGrid` in memory |
| `save_repeat222_mat.m` | `generate --repeat 2` | `voxel.voxelize` on `2×2×2` array |
| `save_repeat444_mat.m` | `generate --repeat 4` | `voxel.voxelize` on `4×4×4` array |
| `batch_repeat222_and_export_inp.m` | `generate --repeat 2` | `voxel.export_inp.write_inp` (`2×2×2`) |
| `batch_repeat444_and_export_inp.m` | `generate --repeat 4` | `voxel.export_inp.write_inp` (`4×4×4`) |
| `export_mat_voxel_to_abaqus_inp.m` | `generate` | `write_inp` (`N_BOTTOM_FIX`, `N_TOP_FIX`, `EALL`) |
| `batch_export_mat_voxel_to_stl_222.m` | `generate --repeat 2` | `voxel.export_stl.write_stl` (`2×2×2`) |
| `batch_export_mat_voxel_to_stl_444.m` | `generate --repeat 4` | `voxel.export_stl.write_stl` (`4×4×4`) |
| `export_one_mat_to_stl.m` | `generate` | `write_stl` directly from in-memory grid |
| `export_voxel_to_stl_binary.m` | `generate` | `write_stl` + `audit_stl` watertightness gate |
| `postprocess_summary_and_plots.py` | `postprocess` | `metrics.compression.from_response_csv` |
| `abaqus_batch_run_all.py` | `solve-linear` | `metrics.vibration.solve_grid` (linear screening; retain legacy script for nonlinear 20% compression & ODB extraction) |

---

## 🏛️ Historical MATLAB and Abaqus Workflow

All original dual-scale `2x2x2/`, `4x4x4/`, `Sample_files/`, and [`3D_print_note.txt`](3D_print_note.txt) assets remain intact for exact historical reproduction. Expand below for the complete legacy guide.

<details>
<summary><b>📂 Click to expand full Historical MATLAB + Abaqus Dual-Scale Guide (<code>v2.0-matlab-baseline</code>)</b></summary>
<br />

![MATLAB](https://img.shields.io/badge/MATLAB-voxel%20generation-orange)
![Abaqus](https://img.shields.io/badge/Abaqus-compression%20FEM-blue)
![Python](https://img.shields.io/badge/Python-postprocessing-green)
![STL](https://img.shields.io/badge/STL-3D%20printing-lightgrey)
![status](https://img.shields.io/badge/archive-V2.0%20dual--scale-brightgreen)

A MATLAB–Abaqus workflow for **curved-rod voxel lattice generation**, dual-scale `2x2x2` / `4x4x4` compression simulation, automatic force–displacement and stress–strain extraction, and STL preparation for 3D printing.

### Main Workflow

```text
curved-X topology
→ voxel lattice generation
→ 2x2x2 / 4x4x4 voxel repetition
→ compact Abaqus INP export
→ Abaqus compression simulation
→ force-displacement and stress-strain curves
→ STL export for 3D printing
```

### Repository Structure

```text
Curved_Rod_Voxel_Model/
├─ 2x2x2/
│  ├─ batch_generate_curved_x.m
│  ├─ batch_repeat222_and_export_inp.m
│  ├─ batch_export_mat_voxel_to_stl_222.m
│  ├─ export_mat_voxel_to_abaqus_inp.m
│  ├─ export_one_mat_to_stl.m
│  ├─ export_voxel_to_stl_binary.m
│  ├─ GenerateVoxel.m
│  ├─ write_curved_x_topology.m
│  ├─ save_sample_mat.m
│  ├─ save_repeat222_mat.m
│  ├─ abaqus_batch_run_all.py
│  └─ postprocess_summary_and_plots.py
├─ 4x4x4/
│  ├─ batch_generate_curved_x.m
│  ├─ batch_repeat444_and_export_inp.m
│  ├─ batch_export_mat_voxel_to_stl_444.m
│  ├─ export_mat_voxel_to_abaqus_inp.m
│  ├─ export_one_mat_to_stl.m
│  ├─ export_voxel_to_stl_binary.m
│  ├─ GenerateVoxel.m
│  ├─ write_curved_x_topology.m
│  ├─ save_sample_mat.m
│  ├─ save_repeat444_mat.m
│  ├─ abaqus_batch_run_all.py
│  └─ postprocess_summary_and_plots.py
├─ Sample_files/
├─ src/curved_rod_voxel_compat/
├─ tests/test_compat_bridge.py
├─ 3D_print_note.txt
└─ README.md
```

### Quick Start (Legacy MATLAB + Abaqus)

#### 1. Generate voxel models in MATLAB

For `2x2x2`:
```matlab
cd('2x2x2')
batch_generate_curved_x
batch_repeat222_and_export_inp
batch_export_mat_voxel_to_stl_222
```

For `4x4x4`:
```matlab
cd('4x4x4')
batch_generate_curved_x
batch_repeat444_and_export_inp
batch_export_mat_voxel_to_stl_444
```

#### 2. Run Abaqus compression simulation

```powershell
# 2x2x2 (H0 = 40 mm, compression displacement = -8 mm)
Set-Location "2x2x2"
abaqus cae noGUI=abaqus_batch_run_all.py

# 4x4x4 (H0 = 80 mm, compression displacement = -16 mm)
Set-Location "4x4x4"
abaqus cae noGUI=abaqus_batch_run_all.py
```

#### 3. Run Python postprocessing

```powershell
python postprocess_summary_and_plots.py
```

### Output Folders & Key Parameters

| Folder | Description |
| --- | --- |
| `batch_curved_x/mat/` | Base single-cell voxel `.mat` samples |
| `batch_curved_x/topology/` | Curved-X topology text files |
| `batch_curved_x/preview/` | Preview images for selected samples |
| `batch_curved_x/2x2x2_mat/` & `4x4x4_mat/` | Repeated voxel `.mat` files |
| `Output/` / `STL/` / `Abaqus_Work/` / `Results/` | Abaqus `.inp`, 3D-printing STL, ODB jobs, and response CSVs/figures |

- Default voxel pitch: `voxelSize = [0.25 0.25 0.25]` (`80³` per 20 mm cell).
- Recommended TPU 3D-printing rod range: `radiusMin = 0.075` (~3.0 mm dia) to `radiusMax = 0.100` (~4.0 mm dia); original thin simulation range: `0.032–0.041`.
- See [`3D_print_note.txt`](3D_print_note.txt) for Bambu Studio TPU + PVA support workflow.

### Version History

- **`v1.0` branch (`de8300e`)**: Initial single-scale (`4x4x4`) MATLAB–Abaqus voxel workflow.
- **`v2.0-matlab-baseline` tag (`eaf6726`)**: Dual-scale `2x2x2` / `4x4x4` simulation and 3D-printing MATLAB–Abaqus workflow.
- **`v2.0.0` (`main`)**: Added zero-duplication Python compatibility bridge (`curved-rod-voxel`) powered by [`CurviStrut-Lattice v2.0`](https://github.com/boynextdoor778/CurviStrut-Lattice).

</details>

---

## 📄 License

This project is released under the **[MIT License](LICENSE)**.

---

## ⭐ Star History & Support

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

<p><sub>If this dual-scale voxel workflow or Python compatibility bridge helps your lattice modeling or 3D printing research, a <b>⭐ Star</b> is always appreciated!</sub></p>

| 🚀 Seed (`1 ⭐`) | 🌱 Early Adopters (`10 ⭐`) | 🔥 Community (`50 ⭐`) | 🏆 Benchmark Archive (`100 ⭐`) |
| :---: | :---: | :---: | :---: |
| Dual-Scale Archive + v2 Bridge | Open Issues & User Feedback | Community Lattice Presets | Full Open Metamaterial Hub |

<br />

<a href="https://www.star-history.com/#boynextdoor778/Curved_Rod_Voxel_Model&boynextdoor778/CurviStrut-Lattice&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=boynextdoor778/Curved_Rod_Voxel_Model,boynextdoor778/CurviStrut-Lattice&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=boynextdoor778/Curved_Rod_Voxel_Model,boynextdoor778/CurviStrut-Lattice&type=Date" />
    <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=boynextdoor778/Curved_Rod_Voxel_Model,boynextdoor778/CurviStrut-Lattice&type=Date" width="85%" />
  </picture>
</a>

</div>
