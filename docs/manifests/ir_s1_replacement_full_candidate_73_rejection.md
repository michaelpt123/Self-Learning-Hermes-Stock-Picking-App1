# IR-S1 Replacement Full Candidate 73 — Independent Review Rejection

**Review record date:** `2026-10-14`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `8edb3ef87006b8acc789c163814b3b576df04b57`
**Reviewed parent:** `8f33400641b691c6d0fcc04efdf459c765cc8a29`
**Reviewed tree:** `8e5af0475856a6363b0e39ef59a5023dbb41f15b`
**Review type:** three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static tracks plus root reconciliation
**Verdict:** `REJECT / ZERO_P1 / ZERO_P2 / THREE_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 486,716 | `ED523AD0505AD0AB12C8A9E7307AB05CF47BCAE874166258641B6E5BFDF63A0B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 589,553 | `7A81D119086E206FE3778262F00A46385CBAC849DA5383A3B0228DD3575F7BF7` |
| `src/mrie/doctor.py` | 101,362 | `468885FFFC5A5C3D58F522C0FEF9AA949FE3DDD2EAB027B196B7A56860CC00CA` |
| `tests/test_cli.py` | 12,896 | `E38037DCA120C59BCBA9C705B5B34ABF753BB65E39A25420FFC86E39603DEA73` |
| `tests/test_doctor.py` | 61,185 | `BFD29F816652EAF48F6EF795C229DEA8D3BAA4ADF07386E273FC5E53FD7A1C53` |
| `tests/test_ir_s1_synthetic_gate.py` | 734,682 | `D50BC40048EAC7DEAD5BF7DDC0317D76123CC4093982826633D5A39CD162A186` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace or trailing newline, is exactly 1,176 UTF-8 bytes at SHA-256
`A817BFE452FE7FBEA30FC20501BE3D021915D5CBBCA88765A4CBABD340C2A48B`.
The rejection applies to exactly these bytes and Git identity. Candidate 73
must not be executed.

## P3 — stale repository-wide Ruff file count

The static freeze states that locked Ruff 0.16.4 formatting verification
reported all 428 files formatted. Against the exact reviewed commit, the same
locked read-only format check reports 429 files already formatted. The command
passes, so this is a stale documentary count rather than a formatting defect.

## P3 — claimed exact handoff sentence is absent

The static freeze says that `docs/PROJECT_MEMORY.md` uses one specified exact
commit-safe replacement sentence and later states that this exact chronology
occurs once. That specified sentence occurs zero times, including after
whitespace normalization. The memory file contains a semantically equivalent
but textually different handoff. Runtime behavior is unaffected, but the
exact-byte freeze description is false.

## P3 — inaccurate Candidate 72 chronology description

Rule 57 in `docs/PROJECT_MEMORY.md` says to preserve Candidate 72's “corrected
chronology.” Candidate 72's sole independent-review finding was that its
project-memory chronology remained stale. The rule must preserve what
historically occurred without inaccurately describing the rejected result as
corrected.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary
`100644` Git blobs against worktree bytes, the 1,176-byte compact manifest,
the complete normalized phase template, all seven lifecycle substitutions,
the lifecycle and 42-key semantic maps, source and registry fingerprints, the
109,154/109,107-byte preservation fixtures, and every runtime invariant.

Locked Ruff 0.16.4 repository-wide lint and format checks pass. All four
PowerShell candidate files parse with zero errors, and all five Python
candidate files parse to AST without importing MRIE. All eighteen aggregate
identities reconcile to 826 roots, 17,641 files, and 63,046,793 evidence
bytes. Candidate 70's split remains 40 narrow terminals, eight expected
containment failures, and zero incomplete roots.

The review also reconciled 68 unique selectors, 37/81 command inventories,
branch-enabled 90-percent coverage without omissions, Candidate 46's
exclusive same-directory staged write, durable flush and close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, strict final retention, complete
shared-writer removal, and the 228/236/240 path chain. The timeline remains
strictly append-only, Git whitespace and file hygiene are clean, no tracked
cache/bytecode/coverage/`.pending` residue exists, and the checkout remained
clean.

No test, Doctor command, project script, gate, entry path, harness,
coordinator, broker, fake backend, child, candidate behavior, embedded
compiler, network/source access, protected data, `M:`, host-security action,
outside-root path, irreversible action, or Tier 1 action occurred.

## Candidate 74 correction boundary

The user's direct straight-through instruction authorizes continuing this
same reversible Tier 3 correction-and-review loop despite a materially new
candidate. The bounded Candidate 74 successor is limited to recording this
exact rejection; removing the stale Ruff count; describing the memory handoff
without claiming absent exact text; correcting Rule 57's historical wording;
adding Candidate 73's fixed rejection anchor; rotating the governed lifecycle
to Candidate 74; repinning every induced candidate-file, manifest, lifecycle,
semantic, template, and source identity; preserving every runtime and evidence
invariant; static/parser/Ruff verification; one exact freeze and project-local
commit; and three fresh independent exact-byte review tracks plus root
reconciliation.

This creates no Candidate 74 acceptance or execution authority. It authorizes
no test, gate, Doctor, project script, candidate behavior, embedded
compilation, network/source, live raw/private or `M:` access, dependency or
environment change, host-process or incident-path query, elevation, real
host-security action, later checkpoint, irreversible action, or Tier 1
authority.

## Review method and limitations

The disposition is based on static, project-local exact-byte review. Ruff was
invoked only in read-only check modes. No MRIE behavior was executed.
Candidate 74 requires its own exact freeze and fresh independent exact-byte
review before any acceptance decision may be considered.
