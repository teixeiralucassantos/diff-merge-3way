"""Three-way text merge (base/ours/theirs) with conflict detection."""

from .merge import MergeResult, merge

__version__ = "0.1.0"

__all__ = ["MergeResult", "merge"]
