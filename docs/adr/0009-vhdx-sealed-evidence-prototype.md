# ADR 0009 — Fixed-VHDX Sealed-Evidence Host Prototype

**Status:** Accepted for synthetic feasibility only

**Date:** August 31, 2026

## Context

Fresh independent review of the corrected Checkpoint 3B candidate found that ordinary same-volume hard-link creation can change an evidence file's link count after final validation and before native publication commit. The design-only feasibility pass in [`../PHASE3B_FILESYSTEM_IMMUTABILITY_FEASIBILITY.md`](../PHASE3B_FILESYSTEM_IMMUTABILITY_FEASIBILITY.md) concluded that a dedicated NTFS evidence volume inside a fixed VHDX, attached read-only at the block layer, is the preferred project-local candidate. That conclusion remains conditional on host proof.

The user explicitly directed MRIE to proceed with a disposable, synthetic-only VHDX host prototype and expressly excluded historical raw access. This decision records only the assumptions and mutations needed to evaluate that prototype.

## Decision

MRIE may run one bounded host-feasibility prototype using a small fixed VHDX and deterministic synthetic evidence beneath an exact disposable project-local subtree.

For this prototype only, the user provisionally accepts evaluation of these design assumptions:

1. If the design is later adopted, the authoritative evidence objects would be the files inside the sealed guest NTFS volume. Strict `nlink == 1` applies to those inner files.
2. The outer VHDX is a content-addressed, digest-protected container. Its host-volume link count is diagnostic and excluded from the inner-evidence invariant.
3. The threat model covers ordinary unprivileged processes. Administrator, `SYSTEM`, kernel, trusted Sealer or Custodian, physical-access, and offline-disk compromise remain outside the claim.
4. One exact verified project-local mounted-folder path may be treated as a narrowly governed volume-mount-point exception. Ordinary reparse points remain prohibited.

These assumptions are provisional test inputs, not final production architecture acceptance and not an Architecture Blueprint amendment.

## Authorized prototype actions

The prototype may:

- add one standalone project-local PowerShell harness outside `src/mrie`;
- use only built-in Windows and project-local facilities, with no dependency installation;
- create, initialize, format, flush, attach, detach, and delete one small fixed VHDX containing deterministic synthetic files;
- create and remove exact transient mounted-folder paths beneath the disposable subtree;
- perform ACL and owner probes only on the synthetic image and its disposable subtree;
- use existing Windows identities and filtered/elevated tokens to characterize the proposed authority boundary;
- use child processes to test failure and cleanup behavior without rebooting; and
- retain tracked, non-sensitive result summaries after deleting all VHDX, mount, and temporary artifacts.

Every generated artifact must remain beneath `data/quarantine/vhdx-prototype/<run-id>/` or `reports/prototypes/phase3b-vhdx/<run-id>/`. Cleanup must resolve and verify exact targets before removal. Any result must be labeled `PASS`, `FAIL`, or `PARTIAL`, never `COMPLETE`, `ACTIVE`, or an accepted Checkpoint 3B candidate.

## Explicit exclusions

This decision does not authorize:

- reading, enumerating, hashing, copying, or changing `data/raw/yahoo` or any historical raw artifact;
- Yahoo, yfinance, or other network access; a rerun; incremental retrieval; or removal of the consumed marker;
- a new account, credential, service, scheduled task, driver, Windows feature, package, or dependency;
- a reboot or reboot-recovery test;
- a production sealed-evidence implementation, source, contract, schema, migration, or `src/mrie` change;
- a historical `SEALED_REPLICA`, storage migration, or replacement Checkpoint 3B candidate; or
- Checkpoint 3C, Checkpoint 3D, or later-phase work.

If the existing identities cannot prove role separation, the result must be `NOT_PROVEN`; the prototype must not create an identity to cure the limitation. Reboot recovery remains pending unless separately authorized.

## Required evidence and consequence

The prototype must bind its harness commit, command, Windows build, privilege state, fixed-image identity, storage chain, volume identity, inner inventory and hashes, individual adversarial results, image digest before and after read-only attachment, cleanup result, and every unexecuted requirement. Failure of either retained-host-guard/read-only-attach compatibility or exclusion of a pre-existing writable handle or mapped section rejects the current design.

A successful bounded run would establish host feasibility only. It would not close the hard-link P1 or authorize implementation or historical copying. A failed or partial run leaves the fixed-VHDX direction unproven and requires a new design decision before any broader action.
