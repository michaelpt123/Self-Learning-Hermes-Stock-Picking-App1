# Phase 3B New Internal SSD R1A Identity-Binding Offline Correction

**Correction date:** September 4, 2026

**Corrected implementation commit:** `89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c`

**Affected closed attempt:** `899834234d66425eaa7d56ee2c024e88`

**Status:** `CORRECTED_AND_REVIEWED_OFFLINE / REPLACEMENT_NOT_AUTHORIZED`

## Preserved authority boundary

This correction does not reopen or alter the closed attempt. It performs no SSD
query and grants no replacement execution. Attempt
`899834234d66425eaa7d56ee2c024e88` remains
`NOT_EXECUTED / TOKEN_GATE_IMPLEMENTATION_DEFECT / NO_STORAGE_QUERY /
AUTHORITY_CONSUMED`.

The current project root remains sole authority. R1 exact hardware identity is
still unbound, R2 remains blocked, and R3 initialization/security work remains
unauthorized.

## Root cause and correction

The token observation returned by `Get-EffectiveTokenObservation` is a Windows
PowerShell ordered dictionary. The pre-correction `Get-RequiredProperty`
accepted only adapted object properties, so it could not retrieve the dictionary
key `administrator_effective` even though the evidence value was present and
false.

The corrected validator:

1. detects `System.Collections.IDictionary` before adapted-property lookup;
2. requires the exact key through read-only `Contains`;
3. treats a null value as unavailable;
4. returns the exact indexed value, preserving Boolean false; and
5. leaves strict `[bool]` validation and fail-closed token rejection unchanged.

The static method surface adds only exact `$InputObject.Contains(...)`, bound by
both method-name and declaring-expression allowlists. It adds no command,
network, elevation, storage, raw-sector, content, or mutation surface.

## Corrected identities

- binder: `scripts/phase3b_new_internal_ssd_identity_binding.ps1`;
- binder bytes: `24,992`;
- binder SHA-256:
  `D0B1982692E0542984BEF1E7502C391694883DDD85FA0002CECDA60210EAC8D7`;
- focused tests: `tests/test_phase3b_new_internal_ssd_audit_scripts.py`;
- focused-test bytes: `13,581`;
- focused-test SHA-256:
  `A5D7B53BCB93BE50574A197B997C3D0BEF56E1ACA4FB3737455A2F40C5928788`.

## Verification and review

- focused pytest: `11 passed`;
- Ruff check: passed;
- Ruff format check: passed;
- Git diff check: passed;
- DefineOnly current-token validation: passed with effective Administrator false,
  SYSTEM false, high-integrity false, mandatory-integrity SID `S-1-16-8192`,
  and approved non-elevated integrity true;
- DefineOnly validation executed no storage-provider query; and
- two fresh independent correction reviews reported no P1, P2, or P3 findings.

The new regression passes an ordered dictionary with the exact four token-guard
fields through `Assert-NonElevatedToken`; it would fail on the closed
implementation and passes on the corrected implementation. Existing synthetic
tests continue to cover safe identity construction, null role evidence,
provider mismatch, missing serial, barrier drift, elevated-token rejection, and
zero/multiple provider cardinality.

## Required next decision

No corrected or replacement invocation may run from this record. A fresh exact
user authorization must name one new, non-elevated, identity-only R1A
replacement using corrected commit
`89ad1a618b57fdb0bb770a5ed364b98f3c0a5f9c` and preserve the same fail-closed
selector and exclusions. It must receive a new attempt ID, exact hash/interpreter
freeze, pre-consumed one-shot record, and fresh final review before execution.

If a replacement later succeeds, its exact provider-qualified hardware identity
must be frozen in `AGENTS.md` and `docs/CURRENT_PHASE.md` and independently
reviewed before the already-scoped R2 readiness audit can execute. No R1A or R2
result can authorize R3.
