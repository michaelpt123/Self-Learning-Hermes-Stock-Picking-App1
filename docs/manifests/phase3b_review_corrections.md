# MRIE Checkpoint 3B P1 Review Correction Candidate

- **Checkpoint:** Phase 3, Checkpoint 3B — Core 19-instrument controlled acquisition
- **Correction authorization date:** August 31, 2026
- **Correction authorization commit:** `41f1cce491bc3918ecf9b839f4aed861f13714d7`
- **Authorization-date amendment:** `8a1221baff87af04cc149c168776327bdcdb94d2`
- **Historical acquisition implementation:** `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`
- **Rejected evidence commit:** `5f5d60c679547fb1f6b4874344ff25caaac5210d`
- **Corrective implementation:** `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`
- **Status:** Rejected by fresh independent review; see [`phase3b_fresh_review_rejection.md`](phase3b_fresh_review_rejection.md)

## Rejected-candidate disposition

Independent review rejected the prior Checkpoint 3B candidate for one P1 finding. In `publish_snapshot_last()`, the raw-payload and prerequisite-manifest guards completed before the COMPLETE snapshot transaction committed. A referenced file could therefore be mutated or replaced after validation but before publication became durable. The review reported no P2 or P3 findings, but the P1 required rejection.

The rejected implementation and evidence remain preserved as historical records. They are not approval evidence. The successful acquisition is still bound to implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`; corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` did not perform or rerun that acquisition.

## Authorized correction boundary

The user authorized only:

- making COMPLETE publication linearizable with the exact raw-payload and prerequisite-manifest evidence graph;
- preserving native-handle close-failure, rollback, retry, and duplicate-COMPLETE behavior;
- adding deterministic mutation, replacement, insertion, missing-then-restored, and close-boundary regressions;
- updating completion evidence; and
- producing a replacement final-review bundle.

The correction used no network, made no Yahoo request, did not invoke the acquisition command, did not remove or replace the one-shot marker, did not write under `data/raw/yahoo`, installed no dependency, and created no later-checkpoint capability.

## Corrective implementation

Corrective commit `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` changes only:

- `src/mrie/errors.py`;
- `src/mrie/paths.py`;
- `src/mrie/sources/manifests.py`;
- `src/mrie/sources/storage.py`;
- `tests/test_governed_files.py`; and
- `tests/test_source_manifests.py`.

The corrected protocol:

- keeps independent outer retention guards alive through COMPLETE snapshot commit;
- performs inner validation immediately before commit and requires its exact path and filesystem-identity maps to match the retained outer evidence;
- requires every supplied raw and prerequisite-manifest path to be an exact member of the guarded inventories;
- binds validated raw entries to their still-live governed inventory;
- marks a created-file transaction committed and finished inside the native-close callback protected by the existing interrupt deferral;
- makes rollback and finalizer paths explicit no-ops after native commit;
- normalizes only the typed post-commit governed-handle release report, while allowing unexpected post-commit failures to propagate without deleting the committed snapshot; and
- retains duplicate COMPLETE rejection and pre-commit rollback semantics.

The linearization point for namespace membership is the successful exit from the inner validation guards. Exact referenced file identities remain held through native snapshot commit. An insertion that occurs after that point is later inventory state rather than evidence used by the committed snapshot.

## Adversarial regression evidence

The correction adds or strengthens deterministic coverage for:

- raw-payload and request/source/run/quality-manifest mutation and same-content replacement before and after native snapshot commit;
- missing referenced raw or manifest evidence that is restored before the inner scan;
- raw-inventory insertion before validation linearizes;
- outer-versus-inner path and filesystem-identity divergence;
- raw-guard and manifest-guard failure before commit, exact rollback, and clean retry;
- native-close failure before commit and successful retry;
- state acknowledgement after native close;
- destructor behavior after a committed native close;
- typed outer raw and manifest handle-release reports;
- propagation of unexpected post-commit guard failures while retaining committed evidence; and
- duplicate COMPLETE rejection without rollback, byte drift, hash drift, or identity replacement.

The final focused correction suite passed with 163 tests and one documented Windows symbolic-link privilege skip.

## Clean committed correction gate

The complete offline project-local gate passed on clean committed `main` at corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`, with no Git remote:

- 700 tests collected: 693 passed and seven documented skips;
- six skips were limited to unavailable Windows symbolic-link privilege error 1314, and one negative-path calendar test was skipped because the exact calendar dependency was installed;
- statement coverage: 94.64%;
- branch coverage: 90.03%;
- combined coverage: 93.54%;
- Ruff lint passed and all 104 checked files were already formatted;
- strict mypy passed across 40 source files;
- `pip check`, exact dependency integrity, installed import-origin isolation, module commands, and console commands passed;
- DuckDB Migration 1 remained checksum-valid and current at version 1 of 1;
- doctor reported 34 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO` for clean Git status; and
- security, tracked-history secret, Git-topology, lock-hash, warehouse, and unauthorized-scope checks passed.

The exact installed dependency inventory remains 65 distributions. The lockfile remained byte-unchanged at SHA-256 `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`.

Three targeted read-only implementation re-audits found no remaining P1, P2, or P3 within the corrected publication, native-close, identity-map, missing/restored-evidence, rollback, duplicate-publication, and scope slices. Those internal checks support candidate preparation; they do not replace the required fresh independent final review.

## Preserved acquisition evidence

A read-only post-correction reconciliation confirmed that the ignored acquisition evidence remained unchanged:

- 62 unique regular files;
- 918,622 aggregate bytes;
- aggregate inventory SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`;
- 319-byte one-shot marker SHA-256 `A5F2CF6214E57CB73F8371075BADA2BDA92041F15E985DCC049C9975252A1DB5`; and
- no reparse-point evidence files.

The historical acquisition identity and result remain:

- run `c3b-20260828-20260831t023624z-8bcd4e003943`;
- snapshot `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`;
- code identity `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`;
- snapshot-manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`;
- all 19 ordered instruments, exactly 400 XNYS sessions each from `2025-01-27` through `2026-08-28`, and 7,600 records;
- publication state `COMPLETE`, quality state `WARN`, and history basis `LATEST_REVISED_HISTORY`.

The one-shot marker remains present and the authorized attempt remains consumed. No rerun is possible through the governed command without new explicit authorization and deliberate governance action.

## Limitations and scope

The corrected candidate preserves the same explicit quality limitations: availability is inferred, licensing is `UNKNOWN`, revision sensitivity is unavailable because only one received vintage exists, downstream capital-gains mapping is `DATA_INSUFFICIENT`, and the evidence is Demand Proxy only.

No silver or Parquet output, Migration 2, breadth input, ETF-flow evidence, macro data, feature, relative-strength calculation, rotation calculation, score, model, report, scheduler, additional Yahoo access, Checkpoint 3C or 3D, brokerage connection, order, or trading functionality entered scope.

## Exit and acceptance boundary

Corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` was an unaccepted corrected completion candidate when this record was prepared. Fresh independent review later rejected it for two P1 and three P3 findings, as preserved in [`phase3b_fresh_review_rejection.md`](phase3b_fresh_review_rejection.md). No replacement candidate exists. Checkpoint 3B remains rejected and unaccepted; the consumed acquisition authorization remains exhausted, and Checkpoints 3C–3D and Phases 4–11 remain unauthorized.
