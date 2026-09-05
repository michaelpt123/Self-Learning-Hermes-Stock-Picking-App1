# Phase 3B New Internal SSD Candidate-Root Finish Authorization

**Authorization date:** September 5, 2026

**Attempt ID:** `052edb2935aa4ee690a8c28cc1c42bfa`

**User authorization:** "I authorize one non-elevated Run invocation of the
frozen 47,792-byte script SHA-256
`6729FC3E9C2A4E910F38B848A39FA9BFCECAE74EC728881BEA26150274CD9838`
against Samsung SSD unique ID `eui.0025384561419547`, limited to creating and
securing the non-authoritative candidate folder and marker, followed by
verification."

## Final pre-authorization reconciliation

At `2026-09-05 10:53:56 -04:00`:

- the worktree was clean at freeze commit
  `bce5eac187944ac48e44d20fe3a6e58cd87404dd`;
- the frozen script remained exactly 47,792 bytes at the authorized SHA-256;
- its separate immutable runtime-result path was absent;
- non-elevated Plan returned `READY_TO_FINISH_CANDIDATE_ROOT` with
  `mutation_attempted=false`;
- Samsung unique ID `eui.0025384561419547`, disk GUID
  `{95efed31-6b17-4f6c-b270-d16290a97db1}`, Basic Data partition GUID
  `{73d9852e-d279-4337-8375-6da66d762103}`, and permanent volume ID
  `\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\` reconciled;
- Windows and PowerShell both bound `M:` to the exact volume, with the
  PowerShell filesystem root exactly `M:\`; and
- the candidate directory and marker remained absent.

## Exact authority

This authorizes one current-token, non-elevated, one-read, hash-verified
in-memory invocation of `Run` for the exact bytes frozen in
[`phase3b_new_internal_ssd_candidate_root_finish_execution_freeze.md`](phase3b_new_internal_ssd_candidate_root_finish_execution_freeze.md).

The only authorized target mutations are:

1. no-replace creation of `M:\Market Rotation Intelligence Engine` after all
   exact barriers pass;
2. application of the frozen protected three-ACE ACL to that candidate
   directory only; and
3. no-replace creation of its `NONAUTHORITATIVE_CANDIDATE.json` marker.

The run includes its frozen read-only verification and separate immutable
runtime result. It includes no elevation and no disk initialization,
partitioning, formatting, label or drive-letter change, volume-root ACL
change, project-content access, migration, cutover, network use, or later
checkpoint action.

Attempt `052edb2935aa4ee690a8c28cc1c42bfa` must be consumed before invocation.
No cancellation, blocked precheck, partial result, completed result, or
verification result restores retry authority.
