# Phase 3B New Internal SSD Provisioning Replacement Authorization

**Authorization date:** September 5, 2026

**User authorization:** "I authorize one replacement elevated provisioning
run of frozen script SHA-256
`7EA566F330F679B735C4F6F3D2D5EDFB77F6082DA95B3D51D983D12CFCACCABF`
against the Samsung SSD, after confirming the prior launch made no changes."

## Preconditions confirmed before recording

At `2026-09-05 09:55:37 -04:00`, a fresh read-only reconciliation returned:

- exactly one disk matching Samsung serial `0025_3845_6141_9547.` and unique
  ID `eui.0025384561419547`;
- `RAW` partition style and zero partitions;
- zero volumes assigned to `M:`;
- no prior provisioning runtime-result file;
- a clean worktree at execution-freeze commit
  `5174b02e5aa483cf9a3609ccbd6a54f9e005d2a4`; and
- exact frozen script length `39,753` bytes and SHA-256
  `7EA566F330F679B735C4F6F3D2D5EDFB77F6082DA95B3D51D983D12CFCACCABF`.

These facts confirm that the preceding timed-out UAC handoff made no storage
change and did not start the frozen workflow.

## Exact replacement scope

This authorizes one replacement elevated invocation of the exact script bytes
and `Run` mode frozen in
[`phase3b_new_internal_ssd_provisioning_execution_freeze.md`](phase3b_new_internal_ssd_provisioning_execution_freeze.md).
It does not expand the target, mutation shape, security model, or stop
boundaries in the controlling completion authorization.

The replacement is consumed when its UAC launch is initiated. Any result must
be reconciled from the persistent runtime record and exact Samsung state before
another execution decision. No implicit further retry is granted.
