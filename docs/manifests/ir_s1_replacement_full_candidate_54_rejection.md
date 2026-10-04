# IR-S1 Replacement Full Candidate 54 — Independent Review Rejection

**Review record date:** `2026-10-03`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `8629e3c15f1eeaa32d47ee409ffc1268866990ce`
**Reviewed parent:** `a42aa5ee4188ee2f124592bc5dabbd6a5f898636`
**Reviewed tree:** `afc27361ff1b5fe8a3c8f6e2aadb264188a04e99`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ONE_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,220 | `6CB4ABAD89FB6A8C9B516673E3241208B0A44B6458E36D387650DD722A265117` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,542 | `9F3228A0739E3D77455AE7C29A12E2B337ECD8897E5A7984149D3C9D8C8E1AE9` |
| `tests/test_ir_s1_boundary_adversarial.py` | 217,997 | `F085A1F361BA166996CF19B3744F6687D98C6240FB18C291D34DED2515A52F3B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 255,104 | `653BFFEC9FD98A4DFA6A6168FADD4728105CB64DC2BA070774F735F6E0463792` |
| `src/mrie/doctor.py` | 64,742 | `64FE2DD2DAC524EF22F153F537C28384449D6A1446B51C708937533F25A4DF7D` |
| `tests/test_cli.py` | 12,896 | `DEE5C9BF9A457C4B2E328ED5B8D663A681EAAAB8086112836B4F701A77A81AC3` |
| `tests/test_doctor.py` | 54,302 | `1F116F0006D529F6944789A25EF22107644B2ACE7D9A6BAAB6FBB3CEA4E00836` |
| `tests/test_ir_s1_synthetic_gate.py` | 377,727 | `30B99264402519C1A2D2248E0ADE3CC6DD86390A167F8ADB60E382D22F38E7A5` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`A8CB0EE2393426D01D037CC76DCC422CD10EFCDD56946A80A1439B7BBFE654B1`.
The rejection applies to exactly these bytes and Git identity. Candidate 54
must not be executed.

## P1 — preserved-evidence reads precede retained-inventory validation

Production security takes one retained-handle inventory of the IR-S1 boundary,
then `Get-IrS1PreservedFailureStates` reads `candidate-identities.json` and a
selected Candidate 53 root's `failure.json` before its later recursive reparse-
point rejection. A new ordinary state directory inserted after the initial
tree guard could therefore contain a reparse-point `candidate-identities.json`;
the path-based `ReadAllText` would follow the target before recursive topology
validation or final aggregate rejection. That creates an out-of-root read
opportunity and breaks parity with the adversarial fixture, which rejects a
linked or non-regular child before reading it.

The retained tree already supplies exact path/type entries and retained
handles, but Candidate 54 did not bind the paths it read to that pre-read
inventory. Static assertions checked fragments without enforcing the missing
pre-read ordering. This is a project-boundary safety defect and is P1.

## P3 — incomplete `phase.current` failure explanation

The production doctor correctly requires Candidate 53's exact execution-
outcome anchor as part of the whole-document lifecycle predicate. Its failure
explanation enumerates fixed historical anchors beginning with Candidate 52,
however, and omits Candidate 53. Validation remains fail-closed, so this does
not weaken the predicate; it makes the diagnostic incomplete and is P3.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the 1,175-byte compact manifest, complete
pending and normalized `CURRENT_PHASE.md` identities, all seven lifecycle
substitutions, every declared lifecycle, semantic, and source fingerprint,
the 68-selector 15/53 split, 38/76 command inventories, 90% branch and
statement no-omit policy, Git whitespace, append-only timeline, runtime-
residue absence, and a clean checkout.

The broker correction correctly uses sorted `IDictionary.Keys` for dictionary-
backed values while retaining the JSON-object adapted-property path and exact
missing/extra-field rejection. Candidate 53 selection correctly binds the
historical 197,522-byte `CURRENT_PHASE.md` identity and its exact failure
schema/status with no terminal record. All five aggregates remain exact and
disjoint: Candidate 33 at 49 roots / 294 files / 596,618 bytes, Candidate 34
at 49 / 294 / 622,248, Candidate 43 at 49 / 491 / 1,640,880, Candidate 49 at
1 / 10 / 33,608, and Candidate 53 at 49 / 585 / 1,675,458. Together they
contain 197 roots, 1,674 files, and 4,568,812 evidence bytes.

Candidate 54 preserves exclusive same-directory `.pending` creation,
complete write and durable flush, writer close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, and strict final-read retention.
`SharedWriterExpected` and all former uses remain absent.

No Candidate 54 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, network, protected path, or candidate behavior ran during review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before the bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 54 preserved Candidate 46's staged atomic-publication correction;
Candidate 54 is rejected for the distinct P1 and P3 above.

## Candidate 55 correction boundary

On October 3, 2026, the user explicitly granted authority to continue until
Phase 3 is completed. Under the still-controlling project restrictions, that
authorizes the bounded Candidate 55 offline correction: record this rejection;
bind every boundary evidence content read, hash, and length to the retained
pre-read inventory; derive top-level candidate-state and nonpreserved evidence
selections from that inventory while binding every preserved discovery to it
before use; recursively reconcile the complete boundary tree at entry and exit
with the successful exit as the namespace linearization point; add exact ordering and negative-mutation
regressions; correct the doctor diagnostic to name Candidate 53;
rotate the governed lifecycle and static mirrors to Candidate 55; repin exact
identities, fingerprints, the normalized phase template, and compact manifest;
preserve all 197 exact roots and every other Candidate 54 invariant; perform
static/parse-only checks; and freeze and commit Candidate 55.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 55 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
