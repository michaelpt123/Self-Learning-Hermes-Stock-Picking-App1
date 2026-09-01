# Phase 3B Sealed-Storage Synthetic Implementation Outcome

**Date:** September 1, 2026

**Authorization:** `phase3b_sealed_storage_synthetic_implementation_authorization.md`

**Authorization commit:** `2c33a8c`

**Disposition:** `FAIL_CLOSED / MODE_RUN_BLOCKED_BEFORE_MUTATION`

**Checkpoint status:** Checkpoint 3B remains rejected and unaccepted

## Outcome

The bounded synthetic-only ADR 0010 implementation gate is complete within its
authorized scope. Production-shaped Python contracts, activation, recovery,
resolver, cleanup, and Windows host-harness code were implemented with focused
synthetic tests. The host gate then produced a blocking Windows namespace result:
the authorized existing-token model cannot prove that an elevated pathname
consumer remains inside the exact project-local disposable subtree.

The `-Mode Run` entry point was exercised by a regression and terminated at the
controller authority preflight. The elevating and mutating Run body was not
reached. The harness reports:

- `modeRunEligible = false`;
- `hostContainment = NOT_PROVEN`;
- `recoveryProof = NOT_PROVEN`; and
- `reason = READER_CONTROLS_PREEXISTING_PATHNAME_ANCESTORS`.

This is a fail-closed outcome, not a successful host proof. It does not close the
hard-link P1, create a replacement Checkpoint 3B candidate, authorize historical
activation, or accept Checkpoint 3B.

## Implemented synthetic-only surface

The exact implementation surface is:

- `src/mrie/sealed_evidence/__init__.py`;
- `src/mrie/sealed_evidence/contracts.py`;
- `src/mrie/sealed_evidence/activation.py`;
- `src/mrie/sealed_evidence/recovery.py`;
- `src/mrie/sealed_evidence/resolver.py`;
- `src/mrie/sealed_evidence/cleanup.py`;
- `scripts/prototypes/phase3b_vhdx_host_recovery_prototype.ps1`; and
- the six matching `tests/test_sealed_evidence_*.py` modules.

The final host-harness SHA-256 is
`D091EA71AA42F5EA9F704FD354A3E2EE3E1ACA10AC0B48A591545E475D91964F`.
Its `Validate` and `SelfTest` modes are non-mutating. Both the controller and the
elevated-worker entry paths enforce the blocked authority preflight before any
run-ID generation, elevation, synthetic namespace creation, VHDX operation,
mount, or ACL mutation.

The implementation models create-once activation, monotonic activation-chain
validation, orthogonal lifecycle/crash/residue/retention/eligibility state,
idempotent recovery classification, retained identity observations, and
identity-bound cleanup journals. These are implemented contracts and synthetic
behaviors; they are not claims that host containment or production recovery has
been proved.

## Blocking adversarial evidence

The earlier directory-share assumption was disproved on the Windows host:

1. A retained directory handle did not exclude a same-account mutation handle.
2. While that retained handle remained open, `MoveFileExW` successfully renamed
   the directory and successfully renamed it back.
3. Native handle-relative protected child creation can protect the child ACL,
   but it cannot revoke rename or delete-child authority held through an
   already Reader-controlled parent.
4. DiskPart and the VHD/mount stack consume pathnames and re-resolve them outside
   retained object handles. A parent-level rename and substitute operation can
   therefore redirect privileged I/O before a post-operation identity check can
   detect the change.

The Windows rename behavior is preserved as executable regression
`test_directory_share_guard_does_not_overclaim_namespace_rename_exclusion`.
`test_v2_run_mode_fails_before_creating_any_synthetic_namespace` proves that the
blocked `Run` entry point exits nonzero without creating either authorized base
root.

The retained handles remain useful for identity observation. Their emitted
labels deliberately make no write-, rename-, delete-, or namespace-stability
claim. Dormant cleanup evidence likewise separates retained-object identity
from requested-path observation and labels both pathname binding and artifact
preservation `NOT_PROVEN`.

## Verification

The final focused boundary-safe gate passed:

- host `Validate`: `PASS`, with Mode Run authority `BLOCKED`;
- host `SelfTest`: `PASS`, with Mode Run authority `BLOCKED`;
- focused pytest: `150 passed`;
- Ruff lint: passed;
- Ruff format check: 12 files already formatted; and
- strict mypy: passed for all six sealed-evidence source files.

The gate exercised the `-Mode Run` entry point only through its immediate
fail-closed preflight. It did not request elevation, reach the mutating Run body,
create or attach a VHDX, format a volume, create a mount point, change a project
ACL, or create either authorized synthetic base root. No reboot occurred.

## Preserved boundaries

The work did not enumerate, read, hash, copy, or mutate historical
`data/raw/yahoo` evidence or its consumed-attempt marker. It did not use Yahoo,
yfinance, another network source, or any network transport. It did not acquire
data, activate or replicate historical evidence, migrate data, add an account,
group, service, scheduled task, driver, Windows feature, dependency, or
machine-wide configuration, or begin Checkpoint 3C or 3D.

No review bundle, replacement candidate, or acceptance claim was created.

## Required future authority and proof

A future host run is not eligible merely by removing the preflight. It requires
a separately governed design and authorization that supplies all of the
following before Reader access:

1. a protected Custodian-owned namespace root;
2. control of every relevant ancestor ACL and proof that no Reader mutation,
   rename, delete-child, security-control, or surviving pre-opened handle can
   redirect the namespace;
3. distinct authenticated roles where the ADR requires them; and
4. proof that every privileged pathname consumer remains beneath the protected
   namespace throughout each operation.

Only after those prerequisites exist may a newly authorized synthetic run,
complete host/recovery evidence, and fresh independent review determine whether
the ADR 0010 model can close the hard-link P1. Historical or real evidence work
would remain a later, separately authorized decision.
