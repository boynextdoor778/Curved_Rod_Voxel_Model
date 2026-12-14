"""Command line for the Curved-X compatibility bridge."""

import argparse
import json
from pathlib import Path

from . import check_migration, generate, legacy16, postprocess, solve_linear


def main(argv=None):
    parser = argparse.ArgumentParser(prog="curved-rod-voxel")
    commands = parser.add_subparsers(required=True)
    for action in (check_migration, legacy16, generate, postprocess, solve_linear):
        name = action.__name__.replace("_", "-")
        sub = commands.add_parser(name, help=action.__doc__, description=action.__doc__,
                                  argument_default=argparse.SUPPRESS)
        sub.set_defaults(action=action)
        sub.add_argument("--out", "--output", type=Path, help="new or empty output directory")
        if action in (legacy16, postprocess):
            sub.add_argument("--samples", type=Path, help="legacy sample directory (default Sample_files)")
        if action in (generate, solve_linear):
            sub.add_argument("--radius", type=float, help="rod radius divided by cell length")
            sub.add_argument("--bend-amp", type=float, help="normalized bend amplitude")
            sub.add_argument("--n-voxel", type=int, help="voxels per cell edge (80 for export, 6 for CPU smoke)")
        if action is generate:
            sub.add_argument("--repeat", type=int, choices=(1, 2, 4), help="cells along each axis")
        if action is solve_linear:
            sub.add_argument("--load-g", type=float, help="added mass in grams (default 500)")
            sub.set_defaults(out=Path("compat-output/solve-linear"))

    options = vars(parser.parse_args(argv))
    action = options.pop("action")
    try:
        result = action(**options)
        if action is solve_linear:
            result["mode_count"] = len(result.pop("modes"))
            result.pop("eigenvalues_s2")
            result["VLD"] = {
                eta: {"points": len(curve["frequency_Hz"]), "mean_7_200_dB": curve["mean_7_200_dB"]}
                for eta, curve in result["VLD"].items()
            }
        print(json.dumps(result, allow_nan=False))
    except OSError as exc:
        message = f"{Path(exc.filename).name}: {exc.strerror}" if exc.filename else str(exc)
        parser.exit(1, f"{parser.prog}: {message}\n")
    except (ImportError, ValueError, ArithmeticError, RuntimeError, KeyError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
