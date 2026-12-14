"""Adapt legacy parameters and tables. All numerical work belongs to curvistrut."""

import csv
from dataclasses import asdict
from decimal import Decimal
import json
import math
from pathlib import Path


def _directory(out):
    if out is None:
        return None
    directory = Path(out)
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        raise FileExistsError("Choose a new or empty output directory")
    return directory


def _save(directory, result):
    if directory is not None:
        with (directory / "summary.json").open("x", encoding="utf-8") as stream:
            json.dump(result, stream, allow_nan=False, indent=2)
            stream.write("\n")
    return result


def check_migration(out=None):
    """Exercise the core runtime and resolve the legacy scripts to live public APIs."""
    from curvistrut.cli import self_check
    from curvistrut.geometry import CurvedXSpec
    from curvistrut.geometry.centerline import write_centerline
    from curvistrut.metrics.compression import from_response_csv
    from curvistrut.metrics.vibration import solve_grid
    from curvistrut.voxel import VoxelGrid, voxelize
    from curvistrut.voxel.export_inp import write_inp
    from curvistrut.voxel.export_stl import write_stl

    targets = {
        "batch_generate_curved_x.m": CurvedXSpec,
        "write_curved_x_topology.m": write_centerline,
        "GenerateVoxel.m": voxelize,
        "save_sample_mat.m": VoxelGrid,
        "export_mat_voxel_to_abaqus_inp.m": write_inp,
        "export_one_mat_to_stl.m": write_stl,
        "export_voxel_to_stl_binary.m": write_stl,
        "postprocess_summary_and_plots.py": from_response_csv,
        "abaqus_batch_run_all.py": solve_grid,  # Linear screening only.
    }
    for suffix in ("222", "444"):
        targets[f"save_repeat{suffix}_mat.m"] = voxelize
        targets[f"batch_repeat{suffix}_and_export_inp.m"] = write_inp
        targets[f"batch_export_mat_voxel_to_stl_{suffix}.m"] = write_stl
    migration = {script: f"{fn.__module__}.{fn.__name__}" for script, fn in targets.items()}
    result = {"runtime": self_check(), "migration": migration, "analysis": "linear_only"}
    return _save(_directory(out), result)


def _samples(samples):
    """Pair the local table with the published design keys before using any paths."""
    from curvistrut.datasets.benchmarks import LEGACY, legacy_specs, read_rows

    rows = read_rows(Path(samples) / "summary_metrics.csv")
    fields = read_rows(LEGACY / "summary_metrics.csv")[0].keys()
    if any(row.keys() != fields or None in row.values() for row in rows):
        raise ValueError("Incomplete or unexpected legacy summary columns")
    specs = {p["case_name"]: spec for p, spec in legacy_specs()}
    if len(rows) != 16 or {row["case_name"] for row in rows} != specs.keys():
        raise ValueError("Expected the 16 distinct legacy Curved-X cases")
    for row in rows:
        spec = specs[row["case_name"]]
        if (float(row["radius"]), float(row["bendAmp"])) != (spec.radius_norm, spec.bend_amp):
            raise ValueError(f"Design mismatch for {row['case_name']}")
    return rows


def legacy16(samples="Sample_files", *, out=None):
    """Check recomputed unit-cell counts against the local, decimal density column."""
    from curvistrut.datasets import benchmarks

    rows = _samples(samples)
    result = benchmarks.legacy16()
    densities = {row["case_name"]: Decimal(row["relative_density"]) for row in rows}
    for case in result["samples"]:
        name = case["case_name"]
        if densities[name] != Decimal(case["voxels"]) / 80**3:
            raise ValueError(f"Historical voxel count mismatch for {name}")
    result.update(matched=len(rows), n_voxel=80)
    return _save(_directory(out), result)


def generate(out="compat-output/generate", *, radius=0.035, bend_amp=0.08, repeat=1, n_voxel=80):
    """Export a legacy-grid Curved-X array, publishing the STL only after readback."""
    from curvistrut.geometry import CurvedXSpec, curvature_check
    from curvistrut.geometry.centerline import write_centerline
    from curvistrut.voxel import voxelize
    from curvistrut.voxel.export_inp import write_inp
    from curvistrut.voxel.export_stl import audit_stl, write_stl

    if repeat not in (1, 2, 4):
        raise ValueError("repeat must be 1, 2 or 4")
    spec = CurvedXSpec(radius_norm=radius, bend_amp=bend_amp, nx=repeat, ny=repeat, nz=repeat)
    directory = _directory(out)
    risk = curvature_check(spec)
    grid = voxelize(spec, n_per_cell=n_voxel, legacy_grid=True)
    pending = directory / "voxel.stl.partial"
    try:
        stl = write_stl(grid, pending)
        surface = audit_stl(pending, grid)
        if not surface["watertight"]:
            raise ValueError(f"STL is not watertight: {surface}")
        mesh = write_inp(grid, directory / "voxel.inp", mode="mesh_only",
                         set_names="legacy", part_name="LATTICE")
        write_centerline(directory / "centerline.json", spec, case_name=f"curved_x_rep{str(repeat) * 3}")
        pending.rename(directory / "voxel.stl")
    finally:
        pending.unlink(missing_ok=True)
    mesh["inp_path"] = "voxel.inp"
    stl["stl_path"] = "voxel.stl"
    return _save(directory, {
        "geometry": asdict(spec), "n_voxel": n_voxel, "h_mm": grid.h_mm,
        "shape": list(grid.solid.shape), "origin_mm": list(grid.origin_mm),
        "centerline_path": "centerline.json", "curvature": risk, "surface": surface,
        **mesh, **stl,
    })


def postprocess(out="compat-output/postprocess", *, samples="Sample_files"):
    """Rebuild the complete historical CSV using the original ten-digit formatting."""
    from curvistrut.metrics.compression import from_response_csv

    rows = _samples(samples)
    rebuilt = []
    for row in rows:
        name = row["case_name"]
        metrics = from_response_csv(Path(samples) / f"{name}_all_response.csv",
                                    relative_density=float(row["relative_density"]),
                                    height_mm=80, area_mm2=6400, solid_density_g_cm3=1)
        metrics["initial_modulus_MPa"] = metrics.pop("initial_modulus_2pct_MPa")
        actual = {key: row[key] for key in ("case_name", "radius", "bendAmp", "relative_density")}
        actual.update({key: format(value, ".10g") for key, value in metrics.items() if key in row})
        actual.update(status="OK", message="")
        if actual != row:
            mismatch = [key for key in row if actual.get(key) != row[key]]
            raise ValueError(f"Compression mismatch for {name}: {mismatch}")
        rebuilt.append(actual)
    directory = _directory(out)
    with (directory / "summary_metrics.csv").open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rebuilt)
    return _save(directory, {"matched": len(rebuilt), "file": "summary_metrics.csv"})


def solve_linear(out=None, *, radius=0.16, bend_amp=0.04, n_voxel=6, load_g=500):
    """Run the core CPU static, modal and VLD pipeline on one connected cell."""
    from curvistrut.fem import L20_PLATE, TPU
    from curvistrut.geometry import CurvedXSpec
    from curvistrut.metrics.vibration import solve_grid
    from curvistrut.voxel import voxelize

    if not math.isfinite(load_g) or load_g < 0:
        raise ValueError("Added mass must be finite and nonnegative")
    spec = CurvedXSpec(radius_norm=radius, bend_amp=bend_amp)
    directory = _directory(out)
    grid = voxelize(spec, n_per_cell=n_voxel, legacy_grid=True)
    result = solve_grid(grid, material=TPU, plate=L20_PLATE, load_g=load_g, device="cpu", rhs_batch=2)
    result.update(geometry=asdict(spec), n_voxel=n_voxel, material=asdict(TPU), plate=asdict(L20_PLATE))
    return _save(directory, result)
