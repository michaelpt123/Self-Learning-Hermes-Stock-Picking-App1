# Phase 3B Protected-Namespace Readiness Audit — Stage A Authorization

**Status:** `AUTHORIZED / ONE STAGE-A HOST-METADATA ATTEMPT UNCONSUMED / STAGE B NOT AUTHORIZED`
**Authorization date:** `2026-09-02`
**Audit ID:** `namespace-readiness-20260902t162935z-beed6386`
**Implementation freeze commit:** `a08a9559fbde1c70fded9ad441b15a875fcade17`
**Audit source SHA-256:** `BEED6386F295F3D39B93425B37BFE9DDA2BCB455F6512C67EF8AF348990AD5C8`
**Focused test SHA-256:** `F5A3EECC3308D784FAA6184CFF15395298C80B6AA8212F26A5AD4863BFA6424A`
**Proposal SHA-256:** `3B5DD481AF9FF1BD99F011ABC1FEAD16C0C2EEA58ED026549BEAE41C93C637AA`

## Controlling user authorization

On September 2, 2026, the user stated:

> I authorize Stage A only as defined in `phase3b_protected_namespace_role_gate_proposal.md`: implement and run the non-mutating protected-namespace readiness audit, including security-metadata-only inspection of exactly `C:\`, `C:\Projects`, and the authorized MRIE root. No child enumeration, content access, ACL changes, account creation, elevation, VHDX operations, network access, or historical raw/marker access is authorized.

This record implements that authorization and does not broaden it. The governing proposal is
`docs/manifests/phase3b_protected_namespace_role_gate_proposal.md` at commit
`fbf9cd7dd3926e231bce92449679a8d9dcb3ce83`, 27,535 bytes, with the SHA-256 above.

## Exact Stage A scope

The one authorized host-metadata attempt may inspect only these three directory objects, in this order:

1. `C:\`
2. `C:\Projects`
3. `C:\Projects\Market Rotation Intelligence Engine`

The root is opened with desired access `0x00020080` (`READ_CONTROL | FILE_READ_ATTRIBUTES`), share access `0x00000007` (read, write, and delete sharing), disposition `OPEN_EXISTING`, and flags `FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT`. Each descendant is opened as exactly one component relative to its retained parent handle with the same desired and share access and with `FILE_DIRECTORY_FILE | FILE_OPEN_REPARSE_POINT`. No generic-read, list-directory, backup-intent, synchronize, write, delete, owner-change, DACL-change, or SACL-query right is requested.

For each exact object, the audit may query only canonical final-path evidence, 128-bit file identity, volume identity and serials, filesystem name and flags, fixed-drive classification, directory/reparse attributes and tag, owner SID, DACL/inheritance/protection state, minimal broad-principal ACE implications, and OWNER+DACL-only AccessCheck implications for the current non-elevated controller token. `GetDriveTypeW` may be called only with the exact authorized spelling `C:\`. The object primary-group SID and SACL/mandatory label are not queried. AccessCheck's structurally required primary-group field is supplied only in a transient in-memory descriptor by copying the already authorized owner SID; it is not host metadata and is not evidence about the object's true primary group.

The planned Reader screen covers only a future standard local interactive, console, or batch launch shape. It is a conservative broad-principal screen, not an exact future Reader or Custodian token proof. A DACL-only AccessCheck pass does not prove that a real create will succeed because the object's mandatory-label/SACL policy is not inspected. Exact role tokens, actual opens, child collision, protected creation, surviving-handle proof, and all Stage B host actions remain deferred and unauthorized.

## Frozen implementation and offline verification

- Source: `scripts/prototypes/phase3b_protected_namespace_readiness_audit.py`, 68,385 bytes.
- Focused tests: `tests/test_phase3b_protected_namespace_readiness_audit.py`, 36,693 bytes.
- The implementation freeze commit and SHA-256 values are recorded above.
- The focused synthetic gate passed with 50 tests; Ruff formatting, Ruff lint, implementation-only mypy, `validate`, and in-memory `self-test` passed.
- Two independent static reviews reported no remaining P1, P2, or P3 finding against the exact frozen source and test hashes.
- No reviewer invoked `run`, inspected a host path, or accessed historical raw evidence or the consumed marker.

## Execution and evidence terminality

Run mode is deliberately stdout-only. It performs no `mkdir`, file open for output, write, rename, delete, ACL change, or other filesystem output. This avoids a pathname-write race after retained audit handles are closed. Its canonical JSON envelope has schema `mrie.protected-namespace-readiness-result.v1`, contains a SHA-256 of its canonical body, and is the sole machine-readable Stage A result. After the command terminates, those exact stdout bytes may be preserved as the separately permitted project-local canonical result; that preservation is governance evidence, not another host audit.

Frozen evidence locations are:

- report directory: `reports/prototypes/phase3b-protected-namespace-readiness/namespace-readiness-20260902t162935z-beed6386/`;
- canonical result: `reports/prototypes/phase3b-protected-namespace-readiness/namespace-readiness-20260902t162935z-beed6386/result.json`;
- human outcome: `docs/manifests/phase3b_protected_namespace_readiness_audit_outcome.md`; and
- execution freeze: `docs/manifests/phase3b_protected_namespace_readiness_audit_execution_freeze.md`.

The exact literal command, authorization-record hash, authorization commit, and execution-freeze identity must be recorded in the execution-freeze record before native bindings are constructed. Source, test, proposal, authorization, and execution-freeze hashes must pass before the current-token or host-path queries begin.

An elevated or above-medium-integrity token is refused before any host path is opened and is not packaged as an authorized attempt. A host attempt becomes consumed immediately when the first authorized host path open is issued after all frozen and token preflights pass. Once consumed, there is no automatic rerun or remediation authority. Any post-preflight query, binding, AccessCheck, or cleanup failure must still produce a sanitized canonical `DATA_INSUFFICIENT` stdout result. The only permitted dispositions are `READY_FOR_ROLE_BOOTSTRAP`, `NOT_READY`, and `DATA_INSUFFICIENT`; none is Checkpoint 3B acceptance or Stage B authorization.

## Explicit exclusions

This authorization permits no child enumeration; file-content access; inspection of a sibling project or another path; historical raw or marker enumeration, read, hash, copy, or mutation; owner, DACL, SACL, attribute, reparse, pathname, or content change to an audited object; account, group, credential, logon, service, task, driver, feature, or dependency creation; UAC elevation; VHDX, disk, volume, format, attach, mount, activation, recovery, or cleanup operation; network or Yahoo/yfinance access; acquisition or rerun; historical replication; migration; later checkpoint; replacement candidate; or acceptance claim.

Stage A can only decide whether the read-only prerequisites justify a separately authorized Stage B role bootstrap. It cannot close the hard-link P1, prove host containment or recovery, create a sealed evidence generation, or accept Checkpoint 3B.
