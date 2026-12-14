"""Check the bridge against local evidence and read the files it actually wrote."""

import ast
import csv
from decimal import Decimal
import importlib
import json
from pathlib import Path
import re
import sys
from tempfile import gettempdir
from uuid import uuid4

import numpy as np
import pytest

import curved_rod_voxel_compat as compat
from curved_rod_voxel_compat.__main__ import main
from curvistrut.geometry import CurvedXSpec
from curvistrut.geometry.centerline import read_centerline
from curvistrut.metrics.vibration import FREQUENCIES_HZ
from curvistrut.voxel import voxelize
from curvistrut.voxel.export_stl import audit_stl

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "Sample_files"
SUMMARY = SAMPLES / "summary_metrics.csv"
DRIVE = re.compile(r"(?<!\w)[a-zA-Z]:[\\/]")


@pytest.fixture
def scratch():
    # Inherit the Windows temp directory ACL, including the restricted runner.
    parent = Path(gettempdir()).resolve()
    folder = parent / f"voxel-phase2d-test-{uuid4().hex}"
    folder.mkdir()
    try:
        yield folder
    finally:
        assert folder.resolve() == folder and folder.parent == parent
        for file in folder.iterdir():
            assert file.is_file() and not file.is_symlink()
            file.unlink()
        folder.rmdir()


def _rows():
    with SUMMARY.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def test_public_api_and_migration(capsys):
    assert main(["check-migration"]) == 0
    check = json.loads(capsys.readouterr().out)
    assert check["runtime"]["fixtures"]["legacy_curved_x"] > 0
    scripts = {f.name for name in ("2x2x2", "4x4x4") for f in (ROOT / name).iterdir()
               if f.suffix in (".m", ".py")}
    assert check["migration"].keys() == scripts
    for target in check["migration"].values():
        module, _, name = target.rpartition(".")
        assert module.startswith("curvistrut.") and callable(getattr(importlib.import_module(module), name))
    assert not {"OCP", "torch"} & sys.modules.keys()


def test_dependency_boundary_and_portable_sources():
    package = Path(compat.__file__).parent
    allowed = sys.stdlib_module_names | {"curvistrut"}
    for source in package.rglob("*.py"):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert all(alias.name.split(".")[0] in allowed for alias in node.names)
            if isinstance(node, ast.ImportFrom) and not node.level:
                assert node.module.split(".")[0] in allowed
    for path in [*package.rglob("*.py"), Path(__file__), ROOT / "README.md", ROOT / "pyproject.toml"]:
        assert not DRIVE.search(path.read_text(encoding="utf-8")), path.name
    assert not (ROOT / "File.gitignore").exists()
    rules = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert {"__pycache__/", "*.py[cod]", ".pytest_cache/", "compat-output/"} <= set(rules)


def test_legacy16_exact_local_counts_and_continuous_routes(scratch):
    result = compat.legacy16(SAMPLES, out=scratch)
    assert result["count"] == result["matched"] == 16
    assert (result["fold_risk"], result["sweep"]) == (9, 7)
    observed = {case["case_name"]: case for case in result["samples"]}
    assert len(observed) == 16
    for index, row in enumerate(_rows(), 1):
        case = observed[row["case_name"]]
        assert case["voxels"] == Decimal(row["relative_density"]) * 80**3
        folded = index in {1, 2, 6, 9, 10, 11, 13, 14, 16}
        assert (case["kappa_max_r"] >= 1) == folded
        assert case["route"] == ("voxel" if folded else "sweep")
    assert json.loads((scratch / "summary.json").read_text(encoding="utf-8")) == result


def test_legacy16_rejects_local_density_drift(scratch):
    text = SUMMARY.read_text(encoding="utf-8-sig")
    (scratch / SUMMARY.name).write_text(text.replace("0.0314375", "0.03143750001"), encoding="utf-8")
    with pytest.raises(ValueError, match="voxel count mismatch"):
        compat.legacy16(scratch)


def test_cli_missing_input_reports_filename_only(scratch, capsys):
    with pytest.raises(SystemExit) as error:
        main(["legacy16", "--samples", str(scratch)])
    message = capsys.readouterr().err
    assert error.value.code == 1 and "summary_metrics.csv" in message
    assert str(scratch) not in message and not DRIVE.search(message)


def test_incomplete_metric_schema_cannot_pass(scratch):
    text = SUMMARY.read_text(encoding="utf-8-sig").replace("initial_modulus_MPa", "secant_MPa")
    (scratch / SUMMARY.name).write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="summary columns"):
        compat.postprocess(scratch / "rejected", samples=scratch)


def test_all_16_compression_curves_rebuild_original_table(scratch, monkeypatch):
    from curvistrut.metrics import compression

    original = compression.from_response_csv
    inputs = []

    def track(path, **options):
        inputs.append(path)
        return original(path, **options)

    monkeypatch.setattr(compression, "from_response_csv", track)
    result = compat.postprocess(scratch, samples=SAMPLES)
    assert len(inputs) == result["matched"] == 16
    assert set(inputs) == set(SAMPLES.glob("*_all_response.csv"))
    assert (scratch / result["file"]).read_bytes() == SUMMARY.read_bytes()


def test_changed_response_cannot_pass_by_copying_the_reference(scratch):
    (scratch / SUMMARY.name).write_bytes(SUMMARY.read_bytes())
    first = SAMPLES / (_rows()[0]["case_name"] + "_all_response.csv")
    lines = first.read_text(encoding="utf-8-sig").splitlines()
    lines[-1] = lines[-1].rsplit(",", 1)[0] + ",0.25"
    (scratch / first.name).write_text("\n".join(lines), encoding="utf-8")
    with pytest.raises(ValueError, match="max_stress_MPa"):
        compat.postprocess(scratch / "rejected", samples=scratch)


def _check_deck(path, mesh, grid):
    """Read compact labels, end sets and every Cartesian element from the ASCII deck."""
    with path.open(encoding="ascii") as stream:
        header = []
        for line in stream:
            if line.strip() == "*Node":
                break
            header.append(line.strip())
        else:
            pytest.fail("Missing *Node card")
        assert "*Part, name=LATTICE" in header
        nodes = np.loadtxt(stream, delimiter=",", max_rows=mesh["nodes"])
        assert next(stream).strip() == "*Element, type=C3D8"
        cells = np.loadtxt(stream, delimiter=",", dtype=int, max_rows=mesh["voxels"])
        cards = stream.read().splitlines()
    assert "*Instance, name=LATTICE-1, part=LATTICE" in cards
    assert not any(line.startswith(("*Step", "*Material", "*Solid Section")) for line in header + cards)
    assert nodes.shape == (mesh["nodes"], 4) and cells.shape == (mesh["voxels"], 9)
    np.testing.assert_array_equal(nodes[:, 0], np.arange(1, len(nodes) + 1))
    np.testing.assert_array_equal(np.unique(cells[:, 1:]), nodes[:, 0])
    np.testing.assert_array_equal(cells[:, 0], np.arange(1, len(cells) + 1))

    def labels(keyword):
        start, stop, step = map(int, cards[cards.index(keyword) + 1].split(","))
        return np.arange(start, stop + 1, step)

    for level, name in [(nodes[:, 3].min(), "N_BOTTOM_FIX"), (nodes[:, 3].max(), "N_TOP_FIX")]:
        ids = labels(f"*Nset, nset={name}, generate")
        np.testing.assert_array_equal(ids, nodes[nodes[:, 3] == level, 0])
    np.testing.assert_array_equal(labels("*Elset, elset=EALL, generate"), cells[:, 0])

    # A Cartesian C3D8 has an affine map. Check all corners before using its constant Jacobian.
    xyz = nodes[cells[:, 1:] - 1, 1:]
    occupied = np.zeros_like(grid.solid)
    origins = (xyz[:, 0] - grid.origin_mm) / grid.h_mm
    np.testing.assert_allclose(origins, np.rint(origins), atol=1e-10, rtol=0)
    assert np.all((origins >= -1e-10) & (origins < np.array(grid.solid.shape) - 0.5))
    occupied[tuple(np.rint(origins).astype(int).T)] = True
    np.testing.assert_array_equal(occupied, grid.solid)
    offsets = xyz - xyz[:, :1]
    reference = np.array([[int(bit) for bit in code] for code in
                          ("000", "100", "110", "010", "001", "101", "111", "011")])
    assert np.allclose(offsets, reference * mesh["h_mm"], rtol=0, atol=1e-11)
    det = np.linalg.det(offsets[:, [1, 3, 4]] / 2)
    assert det.min() > 0
    np.testing.assert_allclose(det, (mesh["h_mm"] / 2)**3, rtol=1e-10, atol=0)
    return float(det.min())


@pytest.mark.parametrize("repeat,n_voxel", [(1, 80), (2, 80), (4, 6)])
def test_generate_and_read_back(repeat, n_voxel, scratch, record_property):
    row = _rows()[2]
    radius, bend = (float(row["radius"]), float(row["bendAmp"])) if n_voxel == 80 else (0.16, 0.04)
    result = compat.generate(scratch, radius=radius, bend_amp=bend, repeat=repeat, n_voxel=n_voxel)
    assert result["mode"] == "mesh_only"
    assert result["voxels"] == (11536 if n_voxel == 80 else 104) * repeat**3
    assert result["shape"] == [n_voxel * repeat] * 3
    assert not DRIVE.search(json.dumps(result))
    center = read_centerline(scratch / "centerline.json")
    assert center["repeatN"] == [repeat] * 3 and center["H0_mm"] == 20 * repeat
    assert len(center["struts"]) == 8 * repeat**3 and center["nPtsPerArm"] == 61
    assert (center["radius_norm"], center["bend_amp"]) == (radius, bend)
    grid = voxelize(CurvedXSpec(**center["geometry_parameters"]), n_per_cell=n_voxel)
    assert center["translation_to_grid_mm"] == list(grid.origin_mm)
    det = _check_deck(scratch / "voxel.inp", result, grid)
    record_property("min_detJ_mm3", det)
    stl = scratch / "voxel.stl"
    audit = audit_stl(stl, grid)
    assert audit == result["surface"] and audit["watertight"]
    assert audit["free_edges"] == audit["nonmanifold_edges"] == audit["outward_errors"] == 0
    assert stl.stat().st_size == 84 + 50 * audit["triangles"]
    assert audit["signed_volume_mm3"] == pytest.approx(result["voxels"] * grid.h_mm**3)


def test_nonmanifold_sample10_is_rejected_without_repair(scratch):
    row = _rows()[9]
    with pytest.raises(ValueError, match=r"not watertight.*nonmanifold_edges.*32"):
        compat.generate(scratch, radius=float(row["radius"]), bend_amp=float(row["bendAmp"]))
    assert not list(scratch.iterdir())


def test_cpu_pcg_modes_and_both_vld_curves(scratch, capsys):
    assert main(["solve-linear", "--out", str(scratch)]) == 0
    result = json.loads(capsys.readouterr().out)
    saved = json.loads((scratch / "summary.json").read_text(encoding="utf-8"))
    assert result["mode_count"] == len(saved["modes"])
    assert result["linear_k0_N_per_mm"] == saved["linear_k0_N_per_mm"]
    solver = saved["solver"]
    assert solver["device"] == "cpu" and solver["eigensolver"] == "lobpcg"
    assert solver["pcg_relative_residual"] <= solver["pcg_rtol"] == 1e-10
    assert solver["max_eigen_residual"] <= solver["eig_rtol"] == 1e-5
    assert saved["topology"]["components"] == 1 and saved["top_mode"] == "rigid_plate_free"
    assert saved["linear_k0_N_per_mm"] > 0 and saved["linear_sag_mm"] > 0
    assert saved["linear_E_app_MPa"] == pytest.approx(saved["linear_k0_N_per_mm"] / 20)
    assert len(saved["modes"]) == 12 and saved["f_z_lin"] > 0
    assert saved["coverage"]["Z_mass_at_least_95pct"] and saved["coverage"]["covers_200_Hz"]
    assert set(saved["VLD"]) == {"0.0", "0.02"}
    for eta, curve in saved["VLD"].items():
        assert curve["frequency_Hz"] == list(FREQUENCIES_HZ)
        assert len(curve["VLD_dB"]) == result["VLD"][eta]["points"] == 79
        assert np.isfinite(curve["VLD_dB"]).all()
        assert result["VLD"][eta]["mean_7_200_dB"] == curve["mean_7_200_dB"]


def test_invalid_input_and_existing_results_are_protected(scratch):
    with pytest.raises(ValueError, match="repeat"):
        compat.generate(scratch, repeat=3)
    with pytest.raises(ValueError, match="mass"):
        compat.solve_linear(scratch, load_g=-1)
    with pytest.raises(ValueError, match="Disconnected"):
        compat.solve_linear(scratch, radius=0.01)
    original = scratch / "summary.json"
    original.write_text("keep", encoding="utf-8")
    with pytest.raises(FileExistsError):
        compat.generate(scratch, radius=0.16, bend_amp=0.04, n_voxel=6)
    assert original.read_text(encoding="utf-8") == "keep"
