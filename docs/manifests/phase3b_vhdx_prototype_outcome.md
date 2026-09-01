# MRIE Phase 3B Synthetic VHDX Host-Prototype Outcome

- **Run ID:** `vhdx-synthetic-20260901t145747z-c544137c`
- **Execution date:** September 1, 2026
- **Harness commit:** `2365eda2528b53655a7151d6c5bd1aa51545c6cb`
- **Harness SHA-256:** `E7208980BB9D701CABECD1642C7979D7850A5BD433E34412619D7BA7AE1E0BBE`
- **Result SHA-256:** `566F5CCD05CD04337EAE116DED2BA5664A4322EE40D09866385A08FB1634D5E6`
- **Status:** `PARTIAL`
- **Disposition:** `HOST_PROOF_INCOMPLETE`
- **Checkpoint candidate:** No

## Exact scope

The run used only deterministic synthetic artifacts beneath the exact ADR 0009
project-local subtree. The result records:

- `historicalRawAccess=false`;
- `networkAccess=false`;
- no account, service, task, Windows feature, or dependency created;
- no reboot; and
- `checkpointCandidate=false`.

No historical raw artifact or consumed marker was read, enumerated, copied, or
changed by the prototype.

## Result summary

The final result contains:

| Status | Count |
| --- | ---: |
| `PASS` | 31 |
| `FAIL` | 0 |
| `BLOCKED` | 9 |
| `NOT_EXECUTED` | 10 |
| `INFO` | 3 |

Selected executed checks support fixed-image creation and quiescence, read-only
attachment, exact inner inventory and identity checks, inner write/mutation
denials, same-volume control behavior, cross-volume hard-link denial, retained
host evidence, and deterministic teardown. These are bounded host facts only.

## Cleanup and retained artifacts

Cleanup was attempted and succeeded. All recorded child processes exited, every
image created by the run was detached, and transient mount points were removed.
The exact final cleanup record is:

- `runRootRemoved=false`;
- `preserved=true`; and
- `residual=[]`.

The preserved run directory is passive synthetic evidence, not an attached
image, mount path, live child, or production generation. Automatic recursive
deletion was deliberately not used because identity-bound removal remains
unproved.

## Unproved production requirements

The run did not prove distinct long-lived Reader and Custodian principals,
direct volume/device raw-read isolation, complete production activation custody,
the full crash-injection matrix, reboot recovery, or safe automatic cleanup.
Administrator, `SYSTEM`, kernel, trusted-role, physical, and offline-disk
compromise remain outside the threat claim.

## Disposition

ADR 0009's one-run authorization is consumed and closed. The outcome neither
closes the hard-link P1 nor authorizes production implementation, historical
replication, migration, a replacement candidate, or Checkpoint 3B acceptance.
ADR 0010 separately selects the future production architecture while preserving
all of those approval gates.
