"""Exact project-relative namespaces permitted to revision analysis."""

from pathlib import Path
from typing import Final

REVISION_RAW_EVIDENCE_ROOT: Final[Path] = Path("data/raw/yahoo")
REVISION_SILVER_EVIDENCE_ROOT: Final[Path] = Path("data/silver")
REVISION_VALUE_BUNDLE_ROOT: Final[Path] = Path("data/gold/revision-evidence/revision-values")
