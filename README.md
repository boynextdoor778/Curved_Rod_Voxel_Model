# Curved Rod Voxel Model

## Python compatibility bridge for CurviStrut-Lattice v2.0

Use this repository to check the 16 published Curved-X designs, regenerate a voxel mesh or recover the compression table from the original curves. The Python bridge calls `curvistrut-lattice>=2.0.0.dev1` for geometry, export, mechanics and metrics. MATLAB and Abaqus are only needed for the [historical workflow](#historical-matlab-and-abaqus-workflow).

**Version names.** Git tag `v2.0-matlab-baseline` in this repository points to `eaf6726`, the frozen MATLAB/Abaqus snapshot called **“V2.0 Dual-scale simulation and 3D-printing workflow”** in the original README (kept distinct from the earlier `v1.0` branch at `de8300e`). **CurviStrut-Lattice v2.0** names the separate Python project used by this bridge.

### Run from two source checkouts

Start in this repository's root with `CurviStrut-Lattice` (`v2-dev`) alongside it. The examples use PowerShell, Python 3.13.2 and the core NumPy/SciPy environment. No package installation is needed.

```powershell
$env:PYTHONPATH = 'src;..\CurviStrut-Lattice\src'
python -B -m curved_rod_voxel_compat check-migration
python -B -m curved_rod_voxel_compat legacy16
python -B -m curved_rod_voxel_compat generate --radius 0.03200102937 --bend-amp 0.06510265268 --repeat 2 --n-voxel 80 --out compat-output/cell222
python -B -m curved_rod_voxel_compat postprocess --samples Sample_files --out compat-output/compression
python -B -m curved_rod_voxel_compat solve-linear --out compat-output/linear
python -B -m pytest -p no:cacheprovider -v tests/test_compat_bridge.py
```

The console entry point is `curved-rod-voxel`. Each command prints JSON. Use a new or empty directory for `--out`. The first two commands only read data unless given `--out`. The others default to `compat-output/<command>/`. For another working directory, pass the location of this checkout's `Sample_files` with `--samples` to `legacy16` and `postprocess`.

- **`check-migration`** runs the core self-check and reports the runtime and script mappings.
- **`legacy16`** compares each unit cell with `relative_density × 80³` from [the original table](Sample_files/summary_metrics.csv). The continuous maximum of `rκ` routes 9 designs with `rκ ≥ 1` to voxels. The remaining 7 are sweep candidates. This check does not attempt a CAD sweep.
- **`generate`** uses radius and bend amplitude normalized by the 20 mm cell length. `--repeat 1|2|4` applies along all three axes. `--n-voxel` counts voxels per cell edge (80 gives 0.25 mm). The example uses design 03. Outputs are `centerline.json`, compact `mesh_only` C3D8 `voxel.inp`, binary `voxel.stl` and `summary.json`. Add `translation_to_grid_mm` to the centerline points to use the mesh frame. The historical voxelizer rounds normalized GRID coordinates to six decimals. The INP uses the part `LATTICE` and instance `LATTICE-1` expected by both legacy Abaqus scripts. The STL must pass the core's watertightness audit. For example, design 10 has 32 nonmanifold edges at 80³ and fails export without changing its geometry.
- **`postprocess`** reads all 16 `*_all_response.csv` files. The historical specimen is 80 mm high with a nominal area of 6,400 mm² and a solid density of 1 g/cm³ for SEA. The output `summary_metrics.csv` uses the original 10 significant digits. `initial_modulus_MPa` is the early 2% fit. Every reconstructed row is compared with the source table before publication.
- **`solve-linear`** runs a CPU smoke test on one connected 6³ cell (`--radius 0.16 --bend-amp 0.04`), using the core TPU material, a free rigid L20 top plate and `--load-g 500` added mass. `summary.json` includes PCG stiffness, gravity sag, 12 modes, residuals and both VLD curves at 79 frequencies from 7 to 200 Hz (loss factors 0 and 0.02). These small-strain results describe the coarse test geometry. The historical 20% compression curves come from the Abaqus workflow below.

The Python functions take the same design inputs. For example, the following generates a single cell and reads its audited triangle count.

```python
from curved_rod_voxel_compat import check_migration, legacy16, generate, postprocess, solve_linear

cell = generate("compat-output/cell111", radius=0.03200102937, bend_amp=0.06510265268,
                repeat=1, n_voxel=80)
print(cell["voxels"], cell["surface"]["triangles"])
```

### Migration by script

The Python commands take explicit design parameters. They pass a `VoxelGrid` in memory, so intermediate MATLAB `.mat` files, random batch selection and preview plots remain part of the historical workflow.

| Legacy script | Bridge command | CurviStrut-Lattice v2.0 operation |
|---|---|---|
| `batch_generate_curved_x.m` | `generate --radius … --bend-amp …` | Define one `geometry.CurvedXSpec` per call |
| `write_curved_x_topology.m` | `generate` | `geometry.centerline.write_centerline` writes eight arms per cell |
| `GenerateVoxel.m` | `generate --n-voxel 80` | `voxel.voxelize` with `legacy_grid=True` |
| `save_sample_mat.m` | `generate --repeat 1` | Keep one `voxel.VoxelGrid` in memory |
| `save_repeat222_mat.m` | `generate --repeat 2` | `voxel.voxelize` on a 2×2×2 array |
| `save_repeat444_mat.m` | `generate --repeat 4` | `voxel.voxelize` on a 4×4×4 array |
| `batch_repeat222_and_export_inp.m` | `generate --repeat 2` | `voxel.export_inp.write_inp` for 2×2×2 |
| `batch_repeat444_and_export_inp.m` | `generate --repeat 4` | `voxel.export_inp.write_inp` for 4×4×4 |
| `export_mat_voxel_to_abaqus_inp.m` | `generate` | `write_inp` with `N_BOTTOM_FIX`, `N_TOP_FIX` and `EALL` |
| `batch_export_mat_voxel_to_stl_222.m` | `generate --repeat 2` | `voxel.export_stl.write_stl` for 2×2×2 |
| `batch_export_mat_voxel_to_stl_444.m` | `generate --repeat 4` | `voxel.export_stl.write_stl` for 4×4×4 |
| `export_one_mat_to_stl.m` | `generate` | `write_stl` reads the in-memory grid |
| `export_voxel_to_stl_binary.m` | `generate` | `write_stl` followed by `audit_stl` |
| `postprocess_summary_and_plots.py` | `postprocess` | `metrics.compression.from_response_csv` for the metrics table |
| `abaqus_batch_run_all.py` | `solve-linear` | `metrics.vibration.solve_grid` for linear screening only. Keep the old script for nonlinear compression and ODB extraction. |

---

## Historical MATLAB and Abaqus workflow

Run each historical quick-start block from the repository root. The original instructions follow with local drive paths replaced by relative examples.

![MATLAB](https://img.shields.io/badge/MATLAB-voxel%20generation-orange)
![Abaqus](https://img.shields.io/badge/Abaqus-compression%20FEM-blue)
![Python](https://img.shields.io/badge/Python-postprocessing-green)
![STL](https://img.shields.io/badge/STL-3D%20printing-lightgrey)
![status](https://img.shields.io/badge/status-V2.0%20dual--scale-brightgreen)

A MATLAB–Abaqus workflow for **curved-rod voxel lattice generation**, dual-scale `2x2x2` / `4x4x4` compression simulation, automatic force–displacement and stress–strain extraction, and STL preparation for 3D printing.

This repository is the original **voxel-based curved-rod lattice workflow**. It is kept as a complete reference pipeline for voxel lattice generation, compact Abaqus `.inp` export, automated compression simulation, and printing-oriented STL export.

---

## Version

**Current version:** `V2.0 Dual-scale simulation and 3D-printing workflow`

Main updates:

- Separated `2x2x2` and `4x4x4` workflows
- Added STL export for Bambu Studio / 3D printing
- Added compact Abaqus `.inp` exporter
- Added separated `Output`, `STL`, `Abaqus_Work`, and `Results` folders
- Added practical 3D printing notes

---

## Main Workflow

```text
curved-X topology
→ voxel lattice generation
→ 2x2x2 / 4x4x4 voxel repetition
→ compact Abaqus INP export
→ Abaqus compression simulation
→ force-displacement and stress-strain curves
→ STL export for 3D printing
```

---

## Repository Structure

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
│  ├─ postprocess_summary_and_plots.py
│  ├─ batch_curved_x/
│  ├─ Output/
│  ├─ STL/
│  ├─ Abaqus_Work/
│  └─ Results/
│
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
│  ├─ postprocess_summary_and_plots.py
│  ├─ batch_curved_x/
│  ├─ Output/
│  ├─ STL/
│  ├─ Abaqus_Work/
│  └─ Results/
│
├─ README.md
└─ 3D_print_note.txt
```

---

## Quick Start

### 1. Generate voxel models in MATLAB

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

---

### 2. Run Abaqus compression simulation

For `2x2x2`:

```powershell
Set-Location "2x2x2"
abaqus cae noGUI=abaqus_batch_run_all.py
```

For `4x4x4`:

```powershell
Set-Location "4x4x4"
abaqus cae noGUI=abaqus_batch_run_all.py
```

---

### 3. Run Python postprocessing

For `2x2x2`:

```powershell
Set-Location "2x2x2"
python postprocess_summary_and_plots.py
```

For `4x4x4`:

```powershell
Set-Location "4x4x4"
python postprocess_summary_and_plots.py
```

---

## Output Files

| Folder | Description |
|---|---|
| `batch_curved_x/mat/` | Base single-cell voxel `.mat` samples |
| `batch_curved_x/topology/` | Curved-X topology text files |
| `batch_curved_x/preview/` | Preview images for selected samples |
| `batch_curved_x/2x2x2_mat/` | Repeated `2x2x2` voxel `.mat` files |
| `batch_curved_x/4x4x4_mat/` | Repeated `4x4x4` voxel `.mat` files |
| `Output/` | Abaqus `.inp` files |
| `STL/` | STL files for 3D printing |
| `Abaqus_Work/` | Abaqus job folders and ODB files |
| `Results/` | Curve CSV files, summary metrics, and figures |

---

## Main Scripts

| Script | Function |
|---|---|
| `batch_generate_curved_x.m` | Generates random curved-X voxel samples |
| `GenerateVoxel.m` | Converts topology definitions into voxel grids |
| `write_curved_x_topology.m` | Writes curved-X topology files |
| `save_sample_mat.m` | Saves accepted base samples |
| `batch_repeat222_and_export_inp.m` | Builds `2x2x2` repeated specimens and exports Abaqus `.inp` files |
| `batch_repeat444_and_export_inp.m` | Builds `4x4x4` repeated specimens and exports Abaqus `.inp` files |
| `export_mat_voxel_to_abaqus_inp.m` | Converts repeated voxel `.mat` files into compact Abaqus mesh-only `.inp` files |
| `batch_export_mat_voxel_to_stl_222.m` | Exports `2x2x2` STL files |
| `batch_export_mat_voxel_to_stl_444.m` | Exports `4x4x4` STL files |
| `abaqus_batch_run_all.py` | Runs Abaqus compression jobs and extracts curve CSV files |
| `postprocess_summary_and_plots.py` | Generates summary metrics and plots |

---

## Key Parameters

### MATLAB generation

Modify these parameters in `batch_generate_curved_x.m` if needed:

```matlab
targetN
nVoxel
radiusMin / radiusMax
bendMin / bendMax
densityMin / densityMax
desiredWorkers
```

For practical 3D printing, a thicker rod range is recommended:

```matlab
radiusMin = 0.075;   % approximately 3.0 mm rod diameter
radiusMax = 0.100;   % approximately 4.0 mm rod diameter
```

Original smaller simulation setting:

```matlab
radiusMin = 0.032;
radiusMax = 0.041;
```

---

### Repetition scale

```matlab
% 2x2x2 branch
repeatN = [2 2 2];

% 4x4x4 branch
repeatN = [4 4 4];
```

Default voxel size:

```matlab
voxelSize = [0.25 0.25 0.25];
```

---

### Abaqus compression settings

Default compression setup:

```text
2x2x2: H0 = 40 mm, compression displacement = -8 mm
4x4x4: H0 = 80 mm, compression displacement = -16 mm
```

Recommended Abaqus testing setting:

```python
MAX_CASES = 1
```

Run all cases after validation:

```python
MAX_CASES = None
```

---

## Postprocessing Outputs

`postprocess_summary_and_plots.py` reads curve CSV files in `Results/` and generates:

```text
summary_metrics.csv
correlation_matrix.csv
top10_by_energy_absorption.csv
top10_by_SEA.csv
figures/
```

Typical curve outputs include:

```text
*_force_displacement.csv
*_stress_strain.csv
*_all_response.csv
```

---

## 3D Printing Notes

For STL slicing and Bambu Studio settings, see:

```text
3D_print_note.txt
```

Recommended initial workflow:

```text
1) Generate STL files from MATLAB
2) Import one STL file into Bambu Studio
3) Use TPU as the main material
4) Use PVA support if needed
5) Start with 2x2x2 specimens for faster printing tests
```

For practical TPU printing, the original `1.3–1.6 mm` rod diameter may be too thin. A thicker `3–4 mm` rod diameter range is recommended for initial fabrication tests.

---

## Notes

- `2x2x2` is recommended for fast simulation and printing validation.
- `4x4x4` is used for larger-scale mechanical simulation and dataset generation.
- Keep Abaqus work and scratch folders on a large disk rather than the system drive.
- This voxel branch is useful as a complete reference workflow for voxel-based curved-rod lattice generation.
- For faster solid-strut stress contour generation, use the newer `CurviStrut-Lattice` tube-solid workflow.

---

## Version History

### V1.0

Initial MATLAB–Abaqus workflow for curved-rod voxel lattice generation, `4x4x4` specimen export, Abaqus compression simulation, and automatic curve extraction.

### V2.0

Dual-scale simulation and 3D-printing workflow.

Main updates:

- Added separated `2x2x2` and `4x4x4` workflows
- Added STL export for 3D printing
- Added compact Abaqus `.inp` export
- Added separated `Output`, `STL`, `Abaqus_Work`, and `Results` folders
- Added practical 3D printing note

---

## License

This project is released under the MIT License.
