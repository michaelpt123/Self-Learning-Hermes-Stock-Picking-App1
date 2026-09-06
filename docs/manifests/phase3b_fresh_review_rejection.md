# MRIE Checkpoint 3B Fresh Review Rejection

- **Checkpoint:** Phase 3, Checkpoint 3B — Core 19-instrument controlled acquisition
- **Review date:** August 31, 2026
- **Reviewed evidence commit:** `e43167770224b08466c8d32fe522bb4bd4be071e`
- **Reviewed corrective implementation:** `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`
- **Historical acquisition implementation:** `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`
- **Verdict:** Rejected — two P1 and three P3 findings
- **Current status:** Checkpoint 3B remains unaccepted; no replacement candidate exists

## Reviewed bundle identity

The fresh independent review used only `phase3b_p1_correction_final_review_bundle_e431677.zip`. The superseded ZIP was not used. The reviewed bundle reconciled exactly as follows:

- SHA-256: `4C3105C560D308A03CE4E09D48709F9854011787F2A70A6B993A3E568DAD4939`;
- size: 563,578 bytes;
- 171 ZIP entries representing 139 tracked files and 32 directories;
- CRC-valid, path-safe, duplicate-free, and byte-identical to evidence commit `e43167770224b08466c8d32fe522bb4bd4be071e`.

The review also reconciled the historical acquisition, dependency, Git, quality, one-shot, and ignored raw-artifact evidence read-only. Those reconciliations did not cure the publication defects below.

## Findings

### P1 — caller collections were consumed more than once

`publish_snapshot_last()` expanded caller-owned `Sequence` inputs for outer-inventory membership and then iterated the original objects again during verification. A stateful sequence could therefore present different prerequisite or payload membership at the two security-sensitive uses. Publication inputs must be materialized and structurally validated once, before inventory capture, and only those frozen values may be used afterward.

### P1 — a new hard-link alias could cross the final validation/commit boundary

The retained evidence handles denied ordinary write and delete sharing but did not prevent a new hard link from being added to an already validated evidence file. The link count could therefore change after final evidence validation and before the COMPLETE snapshot became durably committed.

Follow-up disposable Windows probes confirmed that ordinary new-destination hard-link creation is not excluded by the tested `CreateFileW` share modes, a modern Read-Handle oplock, or a legacy Filter oplock. No tested read-only user-mode handle protocol continuously enforces `nlink == 1` from final validation through native snapshot commit. Rechecking before or after close only moves the race; changing raw evidence metadata, weakening the unique-link invariant, introducing protected/WORM storage, or using privileged filesystem enforcement would require a separate explicit governance decision.

### P3 — malformed paths escaped the typed failure contract

The new set comprehensions hashed `.path` before structural validation. An exact `PublishedManifest` or `StoredPayload` carrying an unhashable forged path could raise raw `TypeError` instead of `ImmutableWriteError`.

### P3 — the close-failure mock no longer matched production

The governed-created-file close mock omitted the production keyword-only `closed_callback`. The test passed through an unintended signature `TypeError`, rather than the injected `OSError` branch it claimed to cover.

### P3 — the inventory-divergence evidence claim exceeded its tests

The correction record claimed deterministic outer-versus-inner path-map and filesystem-identity divergence coverage, but the two corresponding rejection branches were not executed by the submitted tests or full-gate coverage.

## Disposition and boundary

The user supplied the rejection and instructed Codex to act on it while preserving the existing boundary: ignored raw artifacts may be inspected read-only only; no old ZIP may be used. That authorizes a bounded, offline follow-up correction of the reported findings but does not authorize raw-artifact metadata changes, a network request, acquisition rerun, marker removal, storage migration, filesystem driver or service, security-invariant downgrade, Checkpoint 3C or 3D, or any later-phase work.

The input-freezing and P3 repairs can proceed within the existing boundary. The hard-link P1 cannot be represented as closed unless the user first selects and explicitly authorizes a filesystem/governance model that can continuously preserve the unique-link invariant through commit. Until then, Checkpoint 3B remains rejected and unaccepted, no replacement final-review bundle may be represented as approval-ready, and the historical acquisition remains bound to implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`.

## Subsequent governance — non-superseding note

Later work does not change this rejection verdict. The stateful-sequence and P3
defects were corrected after the reviewed `e431677` bundle, and the user later
selected the fixed-VHDX/inner-NTFS production direction through ADR 0010. The
ADR 0009 synthetic prototype remained `PARTIAL / HOST_PROOF_INCOMPLETE`.

Architecture selection satisfies the prerequisite to define a future solution;
it is not implementation evidence and does not close the hard-link P1. This
rejection remains controlling until a separately authorized implementation,
complete host proof, any separately authorized historical replica, fresh
independent review, and explicit user acceptance occur.

## Subsequent governance — ADR 0011 non-superseding note (September 6, 2026)

This verdict is unchanged: corrective implementation
`8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` remains rejected as a Checkpoint 3B
implementation candidate, and no replacement candidate was created. On
September 6, 2026 the user exercised the "separate explicit governance
decision" named in the hard-link finding above through
[`../adr/0011-content-hash-evidence-invariant-and-tiered-authority.md`](../adr/0011-content-hash-evidence-invariant-and-tiered-authority.md):
for the authorized root the unique-link invariant is re-scoped from a
continuously enforced publication precondition to a point-in-time fail-closed
validation plus content-hash verification; the residual same-account alias
window is accepted as a labeled `BELIEVED` / `NOT_VERIFIED` limitation; and the
historical `COMPLETE` snapshot is admitted as labeled research input
(`UNSEALED_HISTORICAL_EVIDENCE`). The condition in "Disposition and boundary"
assumed a model that preserves the invariant; ADR 0011 instead redefines it.
The historical publication remains not retroactively provable as linearizable.
Checkpoint 3B is closed as "candidate rejected, evidence admitted."
