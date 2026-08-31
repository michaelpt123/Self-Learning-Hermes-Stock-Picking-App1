# Checkpoint 3B dependency-lock record

**Status:** Supporting dependency evidence for the unaccepted Checkpoint 3B completion candidate; not acceptance evidence

**Recorded on:** 2026-08-30

**Lockfile:** `requirements.lock`

**Prior accepted Checkpoint 3A digest:** `3D62D5DFCF19BED0220C5EB9D37A06624674DF4D5F74D7F422ACCF6929E031F2`

**Lockfile SHA-256:** `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`

**Current exact-pinned distribution count:** 65

## Decision and rationale

Checkpoint 3B adds the exact direct dependency `exchange-calendars==4.13.2` so the initial backfill can be evaluated against a versioned XNYS schedule, including exchange holidays, official UTC open/close instants, and early closes. The runtime calendar identity is `mrie.calendar.xnys.exchange_calendars.4.13.2.v1`.

| Distribution | Exact version | Relationship |
| --- | --- | --- |
| `exchange-calendars` | `4.13.2` | New direct MRIE runtime dependency |
| `korean-lunar-calendar` | `0.4.0` | Resolver-required transitive of `exchange-calendars` |
| `pyluach` | `2.3.0` | Resolver-required transitive of `exchange-calendars` |
| `toolz` | `1.1.0` | Resolver-required transitive of `exchange-calendars` |

The lock grows from 61 to 65 exact-pinned distributions. All previously accepted versions, including `yfinance==1.7.0`, remain unchanged. No SciPy, scikit-learn, model, database, scheduler, dashboard, or brokerage dependency is introduced.

## Reproduction and installation contract

The generated lock header records the equivalent compile invocation:

```powershell
.\.venv\Scripts\python.exe -m piptools compile --allow-unsafe --extra=dev --generate-hashes --output-file=requirements.lock --strip-extras pyproject.toml
```

Installation remains limited to MRIE's dedicated project-local `.venv` through [`scripts/bootstrap.ps1`](../../scripts/bootstrap.ps1). That procedure uses isolated pip, the explicit official PyPI index, no shared cache, `--require-hashes`, binary wheels only, then installs MRIE editable with `--no-deps --no-build-isolation` and runs `pip check`.

The lock hash and 65-pin count above were recalculated from the exact implementation bytes. Installed-version, import-origin, `pip check`, doctor, security, secret, and complete-project verification all passed at clean implementation commit `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`; the exact Checkpoint 3B results are recorded in [`phase3b_completion.md`](phase3b_completion.md) and are not inherited from Checkpoint 3A.

## Security and scope review

- The new direct dependency supplies an offline exchange-calendar implementation. It does not authorize or require a market-data request.
- Runtime use is restricted to exact installed version `4.13.2`, calendar name `XNYS`, and the versioned MRIE wrapper. Unexpected package identity, calendar identity, schedule type, order, duplicates, or timezone semantics fail closed.
- The dependency does not change MRIE's accepted warehouse Migration 1 or create a shared cache, database, source dataset, canonical Parquet layer, feature, model, report, or scheduled task.
- `yfinance` remains the only direct provider client. ADR 0008, [`CURRENT_PHASE.md`](../CURRENT_PHASE.md), and [`YFINANCE_SOURCE_MAPPING_V1.md`](../sources/YFINANCE_SOURCE_MAPPING_V1.md) govern its unresolved rights, live boundary, and evidence labels.
- This record does not itself authorize Yahoo access. The separate Checkpoint 3B one-shot authorization was used successfully after the clean committed gate and is now consumed. No rerun, incremental retrieval, or additional Yahoo access is authorized.
