# Phase 3B Sealed-Storage Synthetic Implementation Authorization

**Status:** `CLOSED_FAIL_CLOSED`

**Authorization date:** September 1, 2026

**Implementation checkpoint:** None

**Checkpoint 3B disposition:** `REJECTED_AND_UNACCEPTED`

**Replacement candidate:** No

**Mode Run:** `ENTRYPOINT_EXERCISED / BLOCKED_BEFORE_ELEVATION_OR_MUTATION`

**Outcome record:**
[`phase3b_sealed_storage_synthetic_implementation_outcome.md`](phase3b_sealed_storage_synthetic_implementation_outcome.md)

## User decision

After completion of the bounded offline reliability/governance pass, the user
explicitly authorized the next recommended gate: a bounded, synthetic-only
implementation of ADR 0010 and its non-reboot host/recovery tests.

## Authorized implementation scope (historical)

The following list records what the gate permitted while active. It is not
continuing authority for another synthetic run. While active, the gate could:

- add project-local production-shaped sealed-generation contracts and source
  code under `src/mrie`;
- add deterministic synthetic tests and tracked non-sensitive evidence;
- implement the independent ADR 0010 lifecycle, crash, runtime-residue,
  artifact-retention, and eligibility axes;
- implement exact generation, inner-inventory, outer-image, storage/volume,
  code/configuration, and activation-attestation identities;
- implement a protected create-once synthetic activation event `L`, append-only
  generation lineage, startup classification, idempotent recovery, quarantine,
  and identity-bound cleanup planning;
- add or evolve a standalone project-local Windows harness using only built-in
  Windows and existing project-local facilities;
- create, initialize, format, attach, mount, verify, detach, quarantine, and
  remove disposable deterministic synthetic fixed VHDX/NTFS artifacts;
- apply and test ACL/owner rules only within exact disposable synthetic
  subtrees and only with existing identities and tokens;
- use bounded child processes and deterministic crash injection without a
  reboot; and
- run the synthetic harness as needed for implementation verification, with a
  unique run ID, exact target validation, cleanup accounting, and fail-closed
  preservation of ambiguous artifacts on every run.

Generated host artifacts must remain beneath:

- `data/quarantine/sealed-storage-synthetic/<run-id>/`; or
- `reports/prototypes/phase3b-sealed-storage/<run-id>/`.

Synthetic activation is test evidence only. It is not authority for the
historical Checkpoint 3B evidence graph or any production market dataset.

## Required proof behavior

- The implementation must never treat a writable generation as authoritative.
- Authoritative inner regular files must validate with exactly one link.
- Verification must bind the complete image and inner evidence graph before
  `L`.
- An absent, conflicting, ambiguous, writable, identity-drifted, or partially
  published object must fail closed to quarantine, revalidation, or
  `DATA_INSUFFICIENT`.
- Startup must be non-mutating and must not auto-mount, auto-detach,
  auto-delete, auto-repair, auto-promote, or fall back to historical raw paths.
- Recovery of the same exact identities must be idempotent; conflicting
  identities must produce operator-visible `RECOVERY_CONFLICT`.
- Runtime residue and passive retained artifacts must remain separate.
- Cleanup may remove only exact verified synthetic targets. Ambiguous targets
  must be preserved or quarantined, never recursively guessed.
- Role separation or direct-device denial that cannot be proved with existing
  identities must be reported `NOT_PROVEN`, not simulated as a production fact.

## Explicit exclusions

This gate does not authorize:

- reading, enumerating, hashing, copying, relinking, or changing metadata on
  `data/raw/yahoo`, any historical raw evidence, or the consumed marker;
- Yahoo/yfinance or other network access, another acquisition, an incremental
  retrieval, or a source rerun;
- a historical `SEALED_REPLICA`, historical migration, raw rewrite, or
  retroactive custody claim;
- a new Windows account, credential, group, service, scheduled task, driver,
  Windows feature, package, dependency, or machine-wide configuration;
- a reboot or reboot-recovery test;
- activation of historical or real market evidence;
- Checkpoint 3C, Checkpoint 3D, or any later phase;
- a replacement Checkpoint 3B candidate, review bundle, acceptance claim, or
  closure of the hard-link P1 before complete proof and fresh independent
  review; or
- brokerage connectivity, order generation, or trade execution.

## Completion boundary

Completion of this gate may establish only a production-shaped synthetic
implementation and bounded non-reboot host evidence. Any unexecuted role,
raw-device, crash, cleanup, or reboot requirement remains blocking. A separate
explicit authorization is required before historical replication, a replacement
candidate, or Checkpoint 3B acceptance work.

This authorization is now closed. The implementation and focused non-mutating
verification completed, but Windows namespace evidence made Mode Run ineligible
under the authorized existing-token boundary. Both host entry paths block it
before elevation or mutation. Any future synthetic host run requires a new
explicit authorization after the protected-ancestor, parent-authority,
distinct-role, and pathname-containment prerequisites in the outcome record
have been satisfied.
