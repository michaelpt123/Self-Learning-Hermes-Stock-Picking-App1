# Phase 3B Offline Reliability and Governance Pass

**Status:** `COMPLETE_WITHIN_AUTHORIZED_OFFLINE_SCOPE`

**Checkpoint disposition:** `REJECTED_AND_UNACCEPTED`

**Replacement candidate:** No

**Completion date:** September 1, 2026

## Authorization and identities

The user authorized one bounded offline pass after the external-review
reconciliation. The pass could correct the confirmed retry/failure-evidence
defect, close named future-live boundaries, strengthen governed reads and Git
preflight, define operator-visible recovery state, and select the production
filesystem-enforced evidence architecture. It could not access historical raw
evidence or the consumed marker, use the network, acquire data, implement or
activate sealed storage, replicate history, migrate data, create a replacement
candidate, or accept Checkpoint 3B.

The exact tracked commit chain is:

| Purpose | Commit |
| --- | --- |
| Authorization and external-review reconciliation | `26d11b1bf1eecf3f21da1d5451a9f144c793dc2c` |
| Stable retry and terminal-failure evidence | `c02c886ea14f83ca597efd3401edd28999671815` |
| Future-live, governed-read, and Git-preflight closure | `76ba83e9c8fe9ea5cfbf5dc60dec93d12e5a9f49` |
| ADR 0010 architecture and recovery-state selection | `25186bbe734b0c255cab5b83d18208e7ef677e81` |
| Additional no-network branch regressions and final tested identity | `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990` |

`b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990` is the final clean implementation
and test identity for this pass. It is not a Checkpoint 3B replacement
candidate and is not the historical acquisition identity.

## Corrected reliability boundaries

1. Every received retry response now has a frozen future manifest timestamp.
   INVALID evidence publication is idempotent by attempt number, rejects
   duplicate or inconsistent identities, and cannot regenerate different bytes
   for a previously published attempt.
2. Terminal source-evidence publication and terminal `FAILED` run publication
   are independent. A secondary evidence-write failure is retained as a note
   and cannot suppress the `FAILED` run attempt. The original source failure
   remains the causal exception.
3. `GovernedYahooSession.ws_connect()` unconditionally fails closed before the
   inherited curl WebSocket transport can run.
4. Every non-`None` crumb is rejected before transport. An allowed
   `crumb=None` placeholder is removed rather than forwarded.
5. On Windows, `safe_read_bytes()` retains the parent-directory chain and a
   native write/delete-denying file guard for the complete governed read, then
   revalidates handle identity, path identity, size, and mutation state before
   release. Pre-opened writers and guard-close failures fail closed.
6. Runtime evidence collection retains the entire `.git` directory inventory,
   including regular files, through local configuration validation and every
   Git command. The final real clean preflight returned exact code identity
   `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`, lock SHA-256
   `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`,
   and warehouse schema version 1.

These corrections harden future governed execution. They do not prove that the
historical rejected snapshot was linearizable and do not close the same-volume
hard-link P1.

## Architecture and recovery state

ADR 0010 selects the generation-scoped fixed-VHDX/inner-NTFS model, protected
activation event `L`, separated Builder/Sealer/Custodian/Reader authority, and
independent lifecycle, crash, runtime-residue, artifact-retention, and
eligibility axes. Startup and ambiguous recovery are fail-closed and
non-mutating.

The selection is architecture only. The ADR 0009 prototype remains
`PARTIAL / HOST_PROOF_INCOMPLETE`; production code, images, identities, ACLs,
mounts, activation, historical replication, and migration remain unauthorized.

## Boundary-safe clean gate

The clean offline gate ran on committed `main` at
`b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990` with no Git remote:

- 726 tests collected;
- 717 selected after nine exact live-root tests were deliberately deselected;
- 710 passed and seven documented tests skipped;
- six skips were caused only by unavailable Windows symbolic-link privilege
  error 1314, and one negative calendar path was skipped because the exact
  calendar dependency is installed;
- statement coverage was 94.47%: 4,850 of 5,134 statements;
- branch coverage was 90.04%: 1,437 of 1,596 branches;
- combined coverage was 93.42%;
- four external `exchange_calendars`/pandas deprecation warnings were reported;
- locked Ruff lint passed and all 40 source/test Python files were formatted;
- strict mypy passed across 40 source files;
- `pip check` passed;
- module and console version commands returned `0.1.0a0`;
- module and console warehouse status reported checksum-valid Migration 1,
  current at version 1 of 1;
- the environment contained 66 distributions including the editable MRIE
  project, or 65 external distributions, with exact `yfinance==1.7.0` and
  project-local import origins;
- the committed source configuration remained network-disabled;
- `main`, zero remotes, one worktree, 146 tracked files, zero forbidden tracked
  artifacts, and a clean worktree were confirmed; and
- tracked-file and Git-history secret-signature scans and the runtime
  network/brokerage-import scan passed.

The nine deselections are exactly:

- six `tests/test_doctor.py` tests that call the live-root doctor or
  `scan_project_tree(ROOT)`;
- two `tests/test_cli.py` tests that invoke the live-root doctor; and
- one `tests/test_repository_contract.py` test that recursively scans the live
  project root.

The canonical `scripts/check.ps1`, live doctor commands, and complete
`scripts/security_check.ps1` were not run because they recursively enumerate
the live project tree, including the prohibited historical `data/raw` subtree.
Their safe components were run separately as listed above. Synthetic doctor,
filesystem, security, and raw-path tests remained selected and used only
temporary test roots.

## Scope attestation and disposition

This pass did not enumerate, read, hash, copy, mutate, relink, or change metadata
on the historical raw evidence or consumed marker. It made no Yahoo/yfinance or
other network request and performed no acquisition. It created no production
VHDX, mount, ACL, identity, service, task, dependency, sealed replica, migration,
or later-checkpoint artifact.

The confirmed reliability defect and named future-live boundaries are corrected
for future code. ADR 0010 and the recovery-state model are recorded. The
hard-link P1 and incomplete host proof remain open; Checkpoint 3B remains
rejected and unaccepted; no replacement candidate exists; and no implementation
checkpoint is active.
