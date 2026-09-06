# Archived Phase 3B storage tooling

**Status:** `PARKED BY ADR 0011 (September 6, 2026)` — preserved, not maintained, not executable from here

This directory holds the one-shot host tooling, prototypes, tests, and fixtures of the Phase 3B storage/relocation track exactly as they stood at commit `ef48039` (the ADR 0011 governance commit). They were moved here with `git mv` under ADR 0011 Decision 8 so that the maintained tree, the `scripts/check.ps1` gate, and the `scripts/security_check.ps1` tracked-file scanner cover only live code. Nothing here is imported by `src/mrie`, collected by pytest (`testpaths = ["tests"]`), checked by mypy (`src tests`), or linted by Ruff (`extend-exclude = ["archive"]`).

## Why this tooling cannot simply be run again

- Every controller, launcher, and audit script binds absolute paths under `C:\Projects\Market Rotation Intelligence Engine\scripts\…` and exact SHA-256 identities of its siblings; those attestations fail from this location by design.
- Each script implemented a one-shot, authority-consuming attempt whose authorization is closed (`docs/manifests/phase3b_*_outcome.md`). Under `docs/OPERATING_MODEL.md` any future host, `M:`, ACL, elevation, or disk action is Tier 1 and needs its own authorization record, fixture rehearsal, independent review, and outcome record — none of which exists for anything here.
- The residue-remediation launcher's failure (`CONTROLLER_RESULT_ABSENT / MRIE_CONTROLLER_START_NOT_ATTESTED`) was never root-caused; the child's diagnostic output was hashed and discarded. Do not treat the code here as known-good.

## Inventory

| Location | Contents |
| --- | --- |
| `scripts/` | `invoke_phase3b_same_disk_elevated_readonly_preflight.ps1`, `phase3b_same_disk_elevated_readonly_payload.ps1`, `phase3b_new_internal_ssd_identity_binding.ps1`, `phase3b_new_internal_ssd_provision_and_secure.ps1`, `phase3b_new_internal_ssd_candidate_root_finish.ps1`, `phase3b_r4_storage_observation.ps1`, `phase3b_r4_post_remediation_readiness_audit.ps1` / `.cs`, `phase3b_r4_root_residue_remediation.ps1` / `.native.cs` / `.bootstrap_native.cs`, `phase3b_r4_root_residue_remediation_launcher.ps1`, `_outer_stage2.ps1`, `_outer_invocation.json`, and the three compiled DLLs below |
| `prototypes/` | `phase3b_protected_namespace_readiness_audit.py`, `phase3b_vhdx_host_prototype.ps1`, `phase3b_vhdx_host_recovery_prototype.ps1` |
| `sealed_evidence/` | the former `src/mrie/sealed_evidence` package (`__init__`, `activation`, `cleanup`, `contracts`, `recovery`, `resolver`) |
| `tests/` | the eight `test_phase3b_*.py` static/AST test modules, the five `test_sealed_evidence_*.py` package tests, and `test_sealed_evidence_host_harness.py` (a standalone harness for the prototypes) |
| `fixtures/` | `phase3b_r4_native_probe.ps1` and `phase3b_r4_directory_enumerator/` |

`sealed_evidence/` holds the former `src/mrie/sealed_evidence` package (ADR 0010 contracts, activation, recovery, resolver, cleanup — 5,336 lines) and `tests/` holds its five package tests (`test_sealed_evidence_{activation,cleanup,contracts,recovery,resolver}.py`). They were moved here together on September 6, 2026, after the first full gate run measured the package at 76–91% per module and the combined total at 89.39% (below the 90% gate); the package was imported by nothing in `src/mrie`. Package and tests are never split. The archived tests import `mrie.sealed_evidence`, which no longer exists in the maintained package, so they are not runnable from here without restoring both halves.

## Compiled helpers (untracked from Git, kept on disk)

The three DLLs are not valid UTF-8 and structurally failed the tracked-file scanner in `scripts/security_check.ps1`, so they are untracked (`archive/**/*.dll` is ignored) and retained on disk beside their C# sources. Their identities, re-hashed on September 6, 2026, match the values frozen in `docs/manifests/phase3b_r4_root_residue_remediation_and_reaudit_execution_freeze.md`:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `phase3b_r4_post_remediation_readiness_audit.native.dll` | 43,520 | `5B6058BA903BE220445C68B39C4063D30D982AE66A836A4162D34201A211AEFE` |
| `phase3b_r4_root_residue_remediation.bootstrap_native.dll` | 17,408 | `81AE717C7A95D0ABACDB925CA0604211F3559FA44C036BBA5160F3037D0C7520` |
| `phase3b_r4_root_residue_remediation.native.dll` | 51,200 | `50F9F812431AA3397339C4F0043C14A7102FEF9FED8FA48AD9439E796666A862` |

No reproducible build recipe (compiler, framework version, flags) was ever recorded for them; the `.cs` sources plus these identities are the only reproducibility record. Assembly names and MVIDs are in the execution-freeze manifest.

## Governance pointers

- Decision and re-entry condition: `docs/adr/0011-content-hash-evidence-invariant-and-tiered-authority.md` (Decisions 4 and 8).
- Historical authorizations, freezes, and outcomes: `docs/manifests/phase3b_*.md`.
- Narrative: `docs/timeline/PROJECT_TIMELINE.md`, `docs/history/`.
