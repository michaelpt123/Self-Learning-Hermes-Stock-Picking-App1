# IR-S1 Replacement Full Candidate 61 — Independent Review Rejection

**Review record date:** `2026-10-09`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `1035c06c51992e3884112e780cc269459291c87c`
**Reviewed parent:** `a42606431a1e95b68d9569009db87a99adc3a410`
**Reviewed tree:** `0eff7d73d164692f69143de4c6a37fa7f951d3a0`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 240,891 | `7B5D4C24DF849CE4CC9AC740F36C8D35D6E4B44A9F7D88F9A4C18EE52C1303DF` |
| `scripts/ir_r1_no_egress_broker.ps1` | 426,633 | `F3775F4F81652F8155A81E09142FD802426E9B266DED91968E8E9E3F46DF729D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 372,254 | `781136569FD4BF4D300D9CAE774BE23BDE12EB26DCC6A5557C23C4D82DE685A8` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 451,008 | `A4E0650274161875FD8AD6F6D982B75B11911D99B9E6B928FBD20691EEC49ECA` |
| `src/mrie/doctor.py` | 79,785 | `2C91397C0A461A1F6412136B9C80D3B3783BA41DD4056EB7C7D46190818DB855` |
| `tests/test_cli.py` | 12,896 | `5EF3CF5F03F8A9918E53828566A2EB27B3DA33BBE56D8F262E76466534D1F63E` |
| `tests/test_doctor.py` | 57,819 | `8D6A33A59346AA3D8E5BB9EA0491FBD2909AB2A428BC72E7292D6CC02A6F874C` |
| `tests/test_ir_s1_synthetic_gate.py` | 608,660 | `7FBE042AF966E0C347F274208A9B86D71726FCDE911811C4D5A2E214DE8DB244` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`9295714901782DFB213F22B23529E50826607AE981C1680F36B8E501DEC3C2DF`.
The rejection applies to exactly these bytes and Git identity. Candidate 61
must not be executed.

## P1 — Candidate 60 is routed through the wrong aggregate layout

`scripts/security_check.ps1::Get-IrS1PreservedFailureStates()` records
Candidate 60's exact contract as 49 roots, 1,233 files, 4,436,611 evidence
bytes, and a 273,022-byte manifest at SHA-256
`21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D`.
Its classification and outcome checks correctly identify all 49 Candidate 60
roots. The later manifest-path branch, however, enumerates every direct file
only for Candidates 43, 49, 55, 56, 57, and 59. Candidate 60 falls through to
the six-file legacy list.

That fallback can yield at most 294 fragments across 49 roots, while the
contract requires 1,233. Some Candidate 60 roots also lack one or more legacy
names, which can fail the guarded read before the final cardinality check. The
mandatory production security gate therefore cannot validate the admitted
Candidate 60 aggregate and Candidate 61 could not complete the mandatory entry
sequence. This is P1.

All three independent tracks and root reconciliation converged on this one
finding. No additional P1, P2, or P3 finding was identified.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the exact 1,175-byte compact manifest, complete
normalized `CURRENT_PHASE.md` template and all seven substitutions, five
Candidate 61 semantic lines, Candidate 60's fixed outcome, every declared
lifecycle, semantic, source, AST, PowerShell, embedded-source, and C#
fingerprint, the 68-selector inventory, exact 37/80 command inventories with
zero unresolved commands, 90% coverage/no-omit policy, Git whitespace,
append-only timeline, permitted ignored residue, and a clean checkout.

All ten preserved aggregates independently rehashed exactly at 442 roots,
6,893 files, and 23,663,732 evidence bytes, with every per-candidate compact
manifest length and digest matching. No loose boundary file, reparse entry,
`.pending` artifact, Candidate 61 runtime root, focused-argument residue, or
new coverage residue was present.

Candidate 61's four bounded corrections for Candidate 60's failed runtime
attempt otherwise reconcile: feasible cadence and deadlines, exact forced-
overrun precedence, fresh ordinary timeout reconciliation, LF-exact harness
transport, retained predecessor hashing, and the 13-second outer failure-
publication budget. Candidate 46's same-directory exclusive `.pending`
write, durable flush, writer close, no-replace `MOVEFILE_WRITE_THROUGH`
publication, typed failure outcomes, and strict final retention remain
preserved. `SharedWriterExpected` and all former explicit uses remain absent,
and the final/staged/hard path-capacity chain remains 228/236/240 characters.

No Candidate 61 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, network, protected path, or candidate behavior ran during review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 61 preserved Candidate 46's staged atomic-publication correction;
Candidate 61 is rejected only for the distinct Candidate 60 aggregate-routing
omission above.

## Candidate 62 correction boundary

The user's standing explicit direction authorizes continued reversible,
project-local Phase 3 work until completion unless an irreversible action is
required. Under every narrower governing restriction, that authorizes only
recording this rejection; adding Candidate 60 to the exact direct-file
aggregate enumeration branch; binding a targeted source and negative-mutation
regression that proves removal or alteration of Candidate 60's membership is
rejected; adding Candidate 61's fixed rejection anchor; rotating lifecycle
semantics from Candidate 61 to Candidate 62; repinning every affected identity,
fingerprint, normalized phase template, and ordered compact manifest;
preserving every runtime implementation invariant and all ten exact failed-
attempt aggregates; performing only static/parser verification; and preparing,
freezing, committing, and submitting Candidate 62 for fresh independent
exact-byte static review.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 62 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
