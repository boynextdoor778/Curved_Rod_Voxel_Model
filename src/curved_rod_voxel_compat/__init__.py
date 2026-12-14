"""Legacy Curved-X entry points backed by CurviStrut-Lattice."""

from .bridge import check_migration, generate, legacy16, postprocess, solve_linear

__all__ = ["check_migration", "generate", "legacy16", "postprocess", "solve_linear"]
