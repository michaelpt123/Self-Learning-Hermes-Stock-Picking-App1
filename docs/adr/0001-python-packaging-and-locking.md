# ADR 0001: Python Packaging and Dependency Locking

**Status:** Accepted for Checkpoint 1A  
**Date:** August 21, 2026

## Context

MRIE requires an isolated, reproducible Python foundation that cannot fall back to another project or a global runtime during normal project operations.

## Decision

- Use Python 3.12.
- Use a `src`-layout import package named `mrie`.
- Use the setuptools build backend. No better project-local reason to select another backend was identified for Checkpoint 1A.
- Use `pyproject.toml` for project metadata and tool configuration.
- Use pip-tools as the Phase 1 dependency-locking mechanism.
- Use `requirements.lock` as the exact Windows/Python-3.12 lock artifact.
- Generate the lock with cryptographic package hashes.
- Install dependencies from the lock with hash verification.
- Install the local MRIE package editable with dependency resolution disabled after locked dependencies are installed.
- Use only `C:\Projects\Market Rotation Intelligence Engine\.venv\Scripts\python.exe` after the environment is created.
- Do not fall back to a global interpreter or another project's interpreter or environment.
- Do not permit unpinned normal operation.

## Alternatives considered and rejected for now

- **`pip freeze` alone:** captures an environment after installation but does not serve as the governed resolution workflow or source intent.
- **Poetry:** adds a second packaging workflow and tool-specific project semantics that are unnecessary for the minimal Phase 1 foundation.
- **Conda:** introduces a broader environment manager than the approved Python-only foundation requires.
- **Shared environments:** violate MRIE's hard isolation boundary.
- **Another project's `.venv`:** violates isolation, provenance, and reproducibility requirements.

## Consequences

Lock regeneration requires the dedicated MRIE environment, Python 3.12, pip-tools, the development dependency group in `pyproject.toml`, and the documented pip-compile command. Platform-specific resolution is intentional for the initial Windows/Python-3.12 artifact. A change in platform or Python minor series requires a newly governed lock artifact rather than silent reuse.
