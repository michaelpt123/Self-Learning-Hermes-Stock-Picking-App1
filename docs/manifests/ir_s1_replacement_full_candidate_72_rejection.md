# IR-S1 Replacement Full Candidate 72 — Independent Review Rejection

**Review record date:** `2026-10-14`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `8f33400641b691c6d0fcc04efdf459c765cc8a29`
**Reviewed parent:** `fc9a174ad50c38fdd45142f407f3117093ba1b55`
**Reviewed tree:** `d4d1aacc685657b338c77e9d8425e667096adbe3`
**Review type:** three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static tracks plus root reconciliation
**Verdict:** `REJECT / ZERO_P1 / ZERO_P2 / ONE_P3`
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
| `src/mrie/doctor.py` | 100,135 | `0A75F43650A7BC1D3493BEC5131C22B2589DE53BBE1186287C379ADF94A710A0` |
| `tests/test_cli.py` | 12,896 | `728FE90A3267CDDB97FF7A101D14F3894C09241778CF5F3C67090C38812BF9AA` |
| `tests/test_doctor.py` | 60,943 | `B044D257836D4BF75D640E6411F5B0702ACB97D90AACCDD817AC788E4E762571` |
| `tests/test_ir_s1_synthetic_gate.py` | 734,514 | `597B0496E7A9E8C61B5A0A591ABCA5DB810812DEE85E9327699A42DF63F69500` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace or trailing newline, is exactly 1,176 UTF-8 bytes at SHA-256
`CD1F90D824FC8F8404A1F2F7EA6AA25B720A13399A82D65C670A9D4D33FB1161`.
The rejection applies to exactly these bytes and Git identity. Candidate 72
must not be executed.

## P3 — stale next-action chronology

`docs/PROJECT_MEMORY.md` states that the next action is one Candidate 72
evidence commit followed by three fresh independent exact-byte review tracks
and root reconciliation. At reviewed HEAD
`8f33400641b691c6d0fcc04efdf459c765cc8a29`, that exact Candidate 72
evidence/freeze commit already exists and is the commit under review. The next
action at that committed handoff was review and reconciliation, not creation
of another Candidate 72 evidence commit.

This repeats the documentation-only chronology defect recorded for Candidate
71 and contradicts Candidate 72's claim that the stale handoff sentence was
corrected. It does not alter runtime behavior and counts as one P3 class.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary
`100644` Git blobs against worktree bytes, the 1,176-byte compact manifest,
the complete normalized phase template, all seven lifecycle substitutions,
the lifecycle and 41-key semantic maps, source and registry fingerprints, the
109,154/109,107-byte preservation fixtures, and the bounded Candidate 72
corrections.

Both `SIM300` assertions and the embedded `_capacity_contract` mirror have the
corrected orientation; no stale orientation remains. Locked Ruff 0.16.4
repository-wide lint and format checks pass. The bound clean-state block has
exactly five `$contractMatches`, zero lowercase `$matches` accumulator tokens,
and two legitimate `$Matches[1]` reads. Source-derived schema counts remain
12 / 11 / 9.

All eighteen aggregate identities reconcile to 826 roots, 17,641 files, and
63,046,793 evidence bytes. Candidate 70's split remains 40 narrow terminals,
eight expected containment failures, and zero incomplete roots. The review
also reconciled 68 unique selectors, 37/81 command inventories,
branch-enabled 90-percent coverage without omissions, Candidate 46's
exclusive same-directory staged write, durable flush and close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, strict final retention, complete
shared-writer removal, and the 228/236/240 path chain.

The timeline is strictly append-only, file hygiene and Git whitespace are
clean, no tracked cache/bytecode/coverage/`.pending` residue exists, and the
checkout remained clean.

No test, Doctor command, project script, gate, entry path, harness,
coordinator, broker, fake backend, child, candidate behavior, embedded
compiler, network/source access, protected data, `M:`, host-security action,
outside-root path, irreversible action, or Tier 1 action occurred.

## Candidate 73 correction boundary

The user stated exactly: `continue straight thru. You have my explicit
authorization to just keep going. We don't need to keep wasting time by you
sitting there waiting for me to simply say continue. DISREGARD rule 8s
mandate of treating a general “continue indefinitely” instruction as reusable
authority when the work changes materially to a new candidate`.

Consistent with that explicit straight-through instruction, the reversible
Candidate 73 successor is limited to recording this exact rejection;
correcting the one stale project-memory sentence so the committed handoff
names fresh Candidate 73 review as the next action; adding Candidate 72's
fixed rejection anchor; rotating the governed lifecycle to Candidate 73;
repinning every induced candidate-file, manifest, lifecycle, semantic,
template, and source identity; preserving every runtime and evidence
invariant; static/parser/Ruff verification; one exact freeze and project-local
commit; and three fresh independent exact-byte review tracks plus root
reconciliation.

This creates no Candidate 73 acceptance or execution authority. It authorizes
no test, gate, Doctor, project script, candidate behavior, embedded
compilation, network/source, live raw/private or `M:` access, dependency or
environment change, host-process or incident-path query, elevation, real
host-security action, later checkpoint, irreversible action, or Tier 1
authority.

## Review method and limitations

The disposition is based on static, project-local exact-byte review. Ruff was
invoked only in read-only check modes. No MRIE behavior was executed.
Candidate 73 requires its own exact freeze and fresh independent exact-byte
review before any acceptance decision may be considered.
