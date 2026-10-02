# IR-S1 Replacement Full Candidate 45 — Independent Review Rejection

**Review record date:** `2026-10-01`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `746ec10fc228cd2216af31db9aa4fe7de2fdf3df`
**Reviewed parent:** `ce8c3faf869d155f8de717e4d00a9ade4c2cfbb8`
**Reviewed tree:** `4c11e696346f099ac3e73c689241e8e82c12bcf4`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 214,076 | `35D0826C439A47798521D227102B3A485737CD076678F0CDD0C4722C49AE6BCC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 365,385 | `59452CD9A437AA52EA0F53C08542DFE36C4ED28D2D7C2910B782BF3A7ABA66CA` |
| `tests/test_ir_s1_boundary_adversarial.py` | 213,216 | `AE88215C619C86FD403692A7703AB1546B626B69BA8EC897A0EB1C429C6668AC` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 247,019 | `70A79C27E7B3C19CB7FE3A33124C950945C56B4BBC8D36584EF22D4881EBAA98` |
| `src/mrie/doctor.py` | 51,472 | `797FCE15046B284834A969D0ED172995CEECFDFFA5CDE47B00BF8B91CFEFDF73` |
| `tests/test_cli.py` | 12,896 | `94DFB93C8B29A1E8BB3A54ABE5CDA87EDE842DE19C0190A0D4F069DFE6D76B21` |
| `tests/test_doctor.py` | 52,304 | `4D261DBBA457F85EE024D180A86F592332CA28AB8D21F40C821D34EF61EF433C` |
| `tests/test_ir_s1_synthetic_gate.py` | 362,934 | `655A22535178618C957BDB8E326DBC1CBD194BD6E0E90607C7811D1E187BD508` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`DB6424AE449ADCE317466EA1FA6D484C9F2D270993FE966D01520D4187F6A0F8`.
The rejection applies to exactly these bytes and Git identity. Candidate 45
must not be executed.

## P1 — final-path visibility precedes complete durable publication

Both embedded `CreateWriteFlush` implementations created the governed final
pathname before writing, flushing, and closing the publisher handle. Waiters
treated final-path existence as publication, and Candidate 45 explicitly
allowed peer readers to open that live file with `ShareWrite`. A trusted
scheduler interleaving could therefore expose zero-length, prefix-only, or
not-yet-durably-flushed bytes to a mandatory peer read. There was no commit
marker or retry protocol. The mandatory entry could falsely fail even though
the publisher would have completed a valid record, which is the same
mandatory-entry false-pass/false-fail severity class as Candidate 38's first
P1.

The separate late-publisher-exit concern was withdrawn during reconciliation.
External same-account mutation is excluded by the explicit runtime trust
boundary, synthetic cleanup is a durable `PRE_INVENTORY` handoff, and a dead
coordinator cannot create the required output manifest. Those facts do not
correct the pre-publication visibility race above.

## Reconciled positive static evidence

The review reconciled all nine ordinary Git blobs to worktree bytes, the exact
Git commit/parent/tree, the 1,175-byte manifest, the 180,986-byte pending
`CURRENT_PHASE.md` digest, the 180,940-byte normalized-template digest, all
seven governed lifecycle substitutions, 22 adversarial whole-document
mutations, every declared source fingerprint, Python and PowerShell parsing,
Ruff lint and format status, the 68-selector 15/53 split, 38/76 command
inventories, the 90% coverage/no-omit policy, Git whitespace, timeline
append-only status, runtime-residue absence, and the Candidate 33, Candidate
34, and Candidate 43 preserved-failure aggregates. Those positive facts do
not offset the P1.

No Candidate 45 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, or candidate
behavior ran during review. Candidate 45 produced no runtime approval or
`PASS_SYNTHETIC` evidence.

## Candidate 46 correction boundary

On October 1, 2026, after the root-reconciled rejection and the exact bounded
next action were stated, the user stated exactly: `cpntinue`. Under the user's
standing context-bound instruction, that authorizes only recording this
rejection; replacing direct final-path publication with same-directory staged
write, durable flush, no-replace write-through atomic move, and strict final
read retention; removing the shared-writer exception; updating matching
static regressions; repinning final identities; preserving all three failure
aggregates; static/parse-only verification; Candidate 46 exact freeze;
governance recording; and the evidence commit.

It creates no acceptance, test, gate, doctor, candidate execution,
compiler, network/source, protected-data, `M:`, dependency/environment,
elevation, real host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 46 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
