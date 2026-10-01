# IR-S1 Replacement Full Candidate 44 — Independent Review Rejection

**Review record date:** `2026-10-01`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `ce8c3faf869d155f8de717e4d00a9ade4c2cfbb8`
**Reviewed parent:** `e5e5b9189db842bd1aab1f6cf0f2d5287da990d9`
**Reviewed tree:** `54c0e9124608eda11fae4f14838fc3457c438863`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / FIVE_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,078 | `C4A9C4DE39149BFE4C8FB6A4B4370B2E72AC1BDDD1933474589E79DCF2862C62` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,629 | `9AF1A8CBED4428CCC036268F644A0D4A9B223B4A57A3A4AEC4CFC15AD8434EFA` |
| `tests/test_ir_s1_boundary_adversarial.py` | 206,105 | `39A4134591526C1DA008296DD4AB741248C49F5350D7C1B913671DC409921D17` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `371D7C0D4E2D734F7CFCB58E522227D9C288D52A0123F4517595DD965D27DCEA` |
| `src/mrie/doctor.py` | 49,112 | `1AD28265FAE0053F8DEC5614A249AF39F6CC89BD3426421510851444EBA93FF2` |
| `tests/test_cli.py` | 12,896 | `803E29A01408EE607688031CBA1C9F1C9A29CE38E7702A01AE23388537140268` |
| `tests/test_doctor.py` | 52,080 | `FF242D43938B055B2C94781A28ED535B9DCF1133BFDC132043D78C39A7D1B365` |
| `tests/test_ir_s1_synthetic_gate.py` | 355,496 | `A7623C7CA0292A214D3B29E58083BE41EB2189D05453863B03FF825965725C6C` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`854A55528BDB823FD7C67D88E28BA9C79B9C28170D88A69E189B24637F2A6707`.
The rejection applies to exactly these bytes and Git identity. Candidate 44
must not be executed.

## P1 — mandatory frozen-core identities retain stale byte counts

The mandatory entry contract retained the preceding candidate's byte counts
for the coordinator, broker, and adversarial regression while carrying
Candidate 44 hashes. The exact Candidate 44 files were 212,078, 362,629, and
206,105 bytes, but the mandatory frozen-core table required 211,450, 362,001,
and 205,579 bytes. Initial security would therefore reject the frozen
candidate before the intended offline proof.

## P1 — create-once registry entries omit the shared-writer capability

Both retained-path registries added `SharedWriterExpected` to ordinary
acquisition entries but omitted it from create-once publisher entries. The
registry contract therefore had two inconsistent shapes and could not safely
support capability comparison and later reuse under strict mode.

## P1 — both embedded retained-path C# helpers fail compilation

Both embedded C# copies referenced `expectSharedWriter` inside
`OpenWithCapabilities` without declaring it as a parameter or local. Each
copy would fail compilation with `CS0103`, so the mandatory entry path could
not reach the candidate proof.

## P1 — mandatory clean-state security rejects Candidate 43's admitted aggregate

Candidate 43's failed execution left a separately admitted, immutable
49-root aggregate containing 491 files and 1,640,880 evidence bytes. Candidate
44's mandatory clean-state security recognized only the Candidate 33 and 34
aggregates, so the exact admitted Candidate 43 roots would be rejected as
unexpected state before the focused proof could begin.

## P1 — path-derived `ShareWrite` weakens retained-path TOCTOU protection

Candidate 44 inferred peer-writer sharing from every ordinary file below the
boundary root. That included nonpublisher mutable fake-backend paths. An
in-place writer could therefore coexist with retained read identities that
were intended to deny mutation, creating a mandatory-entry false-pass class.
Sharing must be an explicit caller-supplied capability limited to known live
opposite-process publishers, with nonpublisher and replacement paths strict.

## P2 — `PROJECT_MEMORY.md` contains a contradictory stale handoff

The maintained memory's current-state section described Candidate 44, while
its next-task section still said the Candidate 44 diagnosis and correction had
not occurred and that no Candidate 44 existed. That stale handoff contradicted
canonical state and could misdirect a continuity task.

## Reconciled positive static evidence

The review reconciled all nine ordinary Git blobs to worktree bytes, the exact
Git commit/parent/tree, the 1,175-byte manifest, the pending and normalized
`CURRENT_PHASE.md` identities, all governed lifecycle substitutions, the
declared source fingerprints, Python and PowerShell parsing, Ruff lint and
format status, selector and command inventories, coverage/no-omit policy,
Git whitespace, timeline append-only status, runtime-residue absence, and the
Candidate 33, Candidate 34, and Candidate 43 preserved-failure aggregates.
Those positive facts do not offset any P1 or P2 finding.

No Candidate 44 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, or candidate
behavior ran during review. Candidate 44 produced no runtime approval or
`PASS_SYNTHETIC` evidence.

## Candidate 45 correction boundary

On October 1, 2026, after this root-reconciled rejection and the exact bounded
next action were stated, the user stated exactly: `continue`. Under the user's
standing context-bound instruction, that authorizes only recording this
rejection; correcting the five P1 findings and stale memory; matching static
regressions and final-identity repins; preserving all three aggregates;
static/parse-only verification; Candidate 45 exact freeze; governance
recording; and the evidence commit.

It creates no acceptance, test, gate, doctor, candidate execution,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 45 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
