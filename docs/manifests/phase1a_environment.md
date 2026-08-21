# MRIE Phase 1A Environment Manifest

**Date:** August 21, 2026  
**Authorized root:** `C:\Projects\Market Rotation Intelligence Engine`  
**Checkpoint:** Phase 1 — Checkpoint 1A  
**Lockfile SHA-256:** `3667DF4E10C3FB62EEF89AEBF0D9293C6F2AB601B8879EAE00F424D92D0DA5F6`

This manifest contains no secrets.

## Environment

- Python: CPython 3.12.10, 64-bit
- Platform: Windows-11-10.0.26200-SP0
- Environment: `C:\Projects\Market Rotation Intelligence Engine\.venv`
- pip: 26.2.1
- setuptools: 84.0.0
- wheel: 0.48.0
- pip-tools: 7.6.1
- Packaging backend: `setuptools.build_meta`
- Lock mechanism: pip-tools `pip-compile` with exact versions and cryptographic hashes
- Package source used for Checkpoint 1A: `https://pypi.org/simple` and PyPI's package-file host

## Direct runtime dependencies

| Requirement | Locked version |
| --- | --- |
| `duckdb>=1.4,<2` | 1.5.5 |
| `numpy>=2.2,<3` | 2.5.2 |
| `pandas>=2.2,<3` | 2.3.3 |
| `pyarrow>=18,<23` | 22.0.0 |
| `pydantic>=2.10,<3` | 2.13.4 |
| `pydantic-settings>=2.7,<3` | 2.15.0 |
| `PyYAML>=6.0.2,<7` | 6.0.3 |
| `rich>=13.9,<15` | 14.3.4 |
| `typer>=0.15,<1` | 0.27.1 |

## Direct development dependencies

| Requirement | Locked version |
| --- | --- |
| `hypothesis>=6.120,<7` | 6.165.10 |
| `mypy>=1.14,<2` | 1.20.2 |
| `pip-tools>=7.4,<8` | 7.6.1 |
| `pytest>=8.3,<10` | 9.1.1 |
| `pytest-cov>=6,<8` | 7.1.0 |
| `ruff>=0.9,<1` | 0.16.4 |

No typing stub package was added; the implemented package and tests pass strict mypy without one.

## Verification outcomes

| Command or check | Outcome |
| --- | --- |
| `.venv\Scripts\python.exe -m pip install --require-hashes --only-binary=:all: -r requirements.lock` | Passed; locked dependencies installed with hash verification |
| `.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation --editable .` | Passed; local MRIE package installed without dependency re-resolution |
| `.venv\Scripts\python.exe -m pip check` | Passed; no broken requirements |
| `.venv\Scripts\python.exe -m pytest --cov=mrie --cov-report=term-missing --cov-fail-under=90` | Passed; 15 tests, 100% statement and branch coverage |
| `.venv\Scripts\ruff.exe check .` | Passed |
| `.venv\Scripts\ruff.exe format --check .` | Passed; all discovered format targets were already formatted |
| `.venv\Scripts\python.exe -m mypy src tests` | Passed; no issues in 6 source files |
| `.venv\Scripts\python.exe -m mrie --help` | Passed |
| `.venv\Scripts\python.exe -m mrie version` | Passed; `0.1.0a0` |
| `.venv\Scripts\mrie.exe --help` | Passed |
| `.venv\Scripts\mrie.exe version` | Passed; `0.1.0a0` |
| Git root, `main` branch, remote, worktree, and gitlink checks | Passed; exact root, no remote, one local worktree, no submodule entry |
| Ignore rules for `.venv`, `.env`, DuckDB, WAL, Parquet, and Arrow | Passed |
| Installed distribution versus lock comparison | Passed; 44 locked distributions plus the editable local MRIE package |
| DuckDB, Parquet, Arrow, and Feather artifact scan outside `.venv` | Passed; none found |
| MRIE scheduled-task query | Passed; none found |
| Runtime configuration external-path scan | Passed; only the authorized MRIE root appears |

## Regeneration command

Run inside the dedicated Python 3.12 environment with the approved package index:

```powershell
.\.venv\Scripts\python.exe -m piptools compile --extra=dev --generate-hashes --allow-unsafe --strip-extras --resolver=backtracking --output-file=requirements.lock pyproject.toml
```
