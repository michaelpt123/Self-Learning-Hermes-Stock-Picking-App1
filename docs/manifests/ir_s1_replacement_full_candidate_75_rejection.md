# IR-S1 Replacement Full Candidate 75 — Independent Review Rejection

**Review record date:** `2026-10-15`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `e105d23e61d26fa8d5368a47ea82a88d95b99955`
**Reviewed parent:** `76e0fc5d63c2ce2c401ee49dd68b4ce176b9f36c`
**Reviewed tree:** `c73df641b63175653120df4488869f2a6fc51e93`
**Review type:** three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static tracks plus root reconciliation
**Verdict:** `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 495,071 | `500EAB46AA286E2383CEA09DB1652906E0126978239CB2965010B10349FE7F19` |
| `scripts/check.ps1` | 25,403 | `C9D8488C5861577FB0B189636F0BA20FF280E76AE75AA2D2A2AE2335A953CFCC` |
| `scripts/security_check.ps1` | 600,756 | `A21C124821E14D6A16AFB3F1015DAC327809A4CD2E25CFE89A67B9EC21CBC993` |
| `src/mrie/doctor.py` | 105,144 | `CAA1658E98BCF090155B6EB88C7A85B80A623DA033ACBD64A53FDE6AE0D4E163` |
| `tests/test_cli.py` | 12,896 | `7C4F80FC39E044277077510095628FC69765E670821DC6CBE4CB3FFD9CC22A35` |
| `tests/test_doctor.py` | 61,832 | `63C9BD9C77345AA938C3B5B1C9C33051A8AE61E23D8A4A4B87ECA822B17742E1` |
| `tests/test_ir_s1_synthetic_gate.py` | 747,400 | `6EBC068C6A737194B4998980A34C542B4AC4CB81342BC7FFF1272F0B2E2BC614` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace or trailing newline, is exactly 1,176 UTF-8 bytes at SHA-256
`B83C85CF9FC158B9FF3E3C66BBCBEB7652FED47EF92230DD61F2AEE0EEF4DA89`.
The rejection applies to exactly these bytes and Git identity. Candidate 75
must not be executed.

## P2 — deterministic historical-handoff oracle contradiction

The mandatory
`test_candidate_74_governance_corrections_are_durable` selector asserts that
the exact 303-byte `CANDIDATE_74_DURABLE_HANDOFF` sentence is absent from
`docs/PROJECT_MEMORY.md`. The exact reviewed memory instead contains that
sentence once, intentionally quoted as immutable historical contract text.

All ten surrounding assertions evaluate true statically. The defective test
is included exactly once in the 16-function synthetic tuple and exactly once
in the 69-selector focused inventory. Candidate 75 therefore would safe-fail
the mandatory focused gate at this assertion. This is one P2 gate-oracle
defect, not a safety-boundary bypass and not an additional documentation
finding.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary
`100644` Git blobs against worktree bytes, the 1,176-byte compact manifest,
the complete normalized phase template, all seven lifecycle substitutions,
the lifecycle and 44-key semantic maps, source and registry fingerprints, the
117,509/117,462-byte preservation fixtures, and every unrelated runtime and
evidence invariant.

The exact inventory contains 16 synthetic plus 53 adversarial selectors, 69
total, with the Candidate 74 durability selector present once. All nineteen
aggregate identities reconcile to 874 roots, 19,002 files, and 67,955,401
evidence bytes. Candidate 74's aggregate remains exactly 48 roots, 1,361
files, and 4,908,608 bytes, with 40 narrow terminals, eight expected
containment failures, zero incomplete roots, 36 output manifests, and four
intentional no-output dispositions.

The review also reconciled 37/81 command inventories, branch-enabled
90-percent coverage without omissions, Candidate 46's exclusive
same-directory staged write, durable flush and close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, strict final retention, complete
shared-writer removal, and the 228/236/240 path chain. The timeline remains
strictly append-only, Git whitespace and file hygiene are clean, no tracked
cache/bytecode/coverage/`.pending` residue exists, and the checkout remained
clean.

No test, Doctor command, project script, gate, entry path, harness,
coordinator, broker, fake backend, child, candidate behavior, embedded
compiler, network/source access, protected data, `M:`, host-security action,
outside-root path, irreversible action, or Tier 1 action occurred.

## Candidate 76 correction boundary

Immediately after the completed Candidate 75 verdict presented one distinct
Candidate 76 correction-and-fresh-review action as the next step and expressly
excluded Candidate 75 acceptance or execution, the user stated exactly:
`continue`. This fresh context-bound reply authorizes only the reversible
Tier 3 successor work recorded here.

The bounded Candidate 76 successor is limited to recording this exact
rejection; replacing the false absence assertion with exact historical
one-occurrence preservation semantics; creating Candidate 76's current
handoff while preserving predecessor freeze evidence; adding Candidate 75's fixed rejection
anchor; rotating the governed lifecycle to Candidate 76; repinning every
induced candidate-file, manifest, lifecycle, semantic, template, and source
identity; preserving every runtime and evidence invariant; static/parser/Ruff
verification; one exact freeze and project-local commit; and three fresh
independent exact-byte review tracks plus root reconciliation.

This creates no Candidate 76 acceptance or execution authority. It authorizes
no test, gate, Doctor, project script, candidate behavior, embedded
compilation, network/source, live raw/private or `M:` access, dependency or
environment change, host-process or incident-path query, elevation, real
host-security action, later checkpoint, Candidate 77 or other materially new
candidate, irreversible action, or Tier 1 authority.

## Review method and limitations

The disposition is based on static, project-local exact-byte review. Ruff was
invoked only in read-only check modes. No MRIE behavior was executed.
Candidate 76 requires its own exact freeze and fresh independent exact-byte
review before any acceptance decision may be considered.
