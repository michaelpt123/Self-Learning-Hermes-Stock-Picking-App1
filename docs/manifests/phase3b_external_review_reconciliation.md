# MRIE Checkpoint 3B External Review Reconciliation and Offline Reliability Authorization

- **Reconciliation date:** September 1, 2026
- **Checkpoint:** Phase 3, Checkpoint 3B — Core 19-instrument controlled acquisition
- **Historical acquisition implementation:** `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`
- **Rejected corrective implementation:** `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`
- **Rejected evidence commit:** `e43167770224b08466c8d32fe522bb4bd4be071e`
- **Current status:** Bounded offline reliability correction and production storage-model selection authorized; Checkpoint 3B remains rejected and unaccepted

## Exact review inputs

The canonical fresh review remains the independent review of only
`phase3b_p1_correction_final_review_bundle_e431677.zip`:

- SHA-256: `4C3105C560D308A03CE4E09D48709F9854011787F2A70A6B993A3E568DAD4939`;
- size: 563,578 bytes;
- 171 ZIP entries representing 139 tracked files and 32 directories;
- evidence commit: `e43167770224b08466c8d32fe522bb4bd4be071e`;
- corrective implementation: `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`; and
- historical acquisition implementation: `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`.

The superseded ZIP was not used.

The later user-supplied Claude review text was preserved as a separate external
opinion, not as a replacement for the canonical fresh review. Its exact supplied
attachment was 21,480 bytes with SHA-256
`1E21B67E72BF238E3398CFE7BF71AD34FEED23AC157A978FE81D1087378BB459`.

## Reconciliation disposition

The external review's approval conclusion does not supersede or rebut the two
canonical P1 findings. In particular, it did not establish continuous exclusion
of a new same-volume hard-link alias through the native `COMPLETE` commit. The
hard-link P1 therefore remains open.

The external review identified one additional confirmed P2 reliability defect:
a response from an earlier retry could be published as `INVALID`, then submitted
again with the same manifest identity but a later clock-derived `created_at` when
the successful retry subsequently failed exact-window or chart validation. That
identity collision could interrupt terminal evidence handling and suppress the
`FAILED` run record. This must be corrected before any future acquisition is
considered.

The review's Ruff-format count allegation is rebutted by exact offline
reproductions with the locked Ruff 0.16.4 and no cache:

- implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`: `103 files already formatted`;
- corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`: `104 files already formatted`.

The alleged count of 40 is not reproducible and is not a project finding.

Two canonical post-bundle repairs already exist at later implementation
`a4b902d`: publication inputs are frozen before security-sensitive use, and the
outer-versus-inner inventory-divergence regressions were added. They are later
work, not evidence that the rejected `e431677` bundle passed.

The following future-live gaps are confirmed and included in this pass:

- terminal evidence failures must not suppress a `FAILED` run;
- inherited `ws_connect` transport must fail closed before transport;
- any non-`None` Yahoo crumb must fail closed;
- critical governed reads must retain a Windows guard that denies concurrent
  write/delete access for the complete read; and
- crash and runtime residue classifications must be operator-visible before any
  future one-shot operation.

## User authorization

On September 1, 2026, after receiving the recommended next step, the user
explicitly authorized it. The authorization permits one bounded offline pass to:

1. correct the confirmed retry/failure-evidence defect with deterministic,
   advancing-clock regressions;
2. close the future-live `ws_connect`, crumb, critical governed-read, and
   failure-recording boundaries using synthetic and offline tests only;
3. define operator-visible crash, residue, retention, and eligibility states;
4. select a production filesystem-enforced immutable-evidence architecture; and
5. update tracked governance and verification evidence.

## Continuing exclusions

This authorization does not permit reading or enumerating ignored historical raw
artifacts, accessing or changing the consumed marker, making any Yahoo/yfinance
or other network request, performing another acquisition, copying historical raw
evidence, implementing or activating production VHDX storage, creating an
identity/service/task/dependency, rebooting, changing a contract or database,
running a migration, beginning Checkpoint 3C or 3D, or starting any later phase.

Architecture selection is not implementation authorization. The synthetic VHDX
prototype remains host proof only and cannot close the hard-link P1 by itself.
Any historical sealed replica, production activation, replacement candidate,
fresh review, or Checkpoint 3B acceptance requires its own later authorization
or explicit decision.
