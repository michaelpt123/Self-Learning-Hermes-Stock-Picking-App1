"""Package metadata tests for Checkpoint 1A."""

from importlib.metadata import version

import mrie


def test_package_import_and_version() -> None:
    assert mrie.__version__ == "0.1.0a0"


def test_installed_distribution_metadata() -> None:
    assert version("market-rotation-intelligence-engine") == "0.1.0a0"
