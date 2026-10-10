# IR-S1 Replacement Full Candidate 63 — Independent Review Rejection

**Review record date:** `2026-10-10`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `ab962efbe6f206299cc062f0decc8bb02ff805ab`
**Reviewed parent:** `f5ecf2b236bdb40d23cc18b6ca584ad15cb2c9d9`
**Reviewed tree:** `8376c2a108639418547d5d66d1104fc92dd853a1`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 242,614 | `980EA233D87E977F2AB015340E677FD247CB29FAC51B081462476FE917DEA33E` |
| `scripts/ir_r1_no_egress_broker.ps1` | 432,463 | `BDACD93FB1FCCA6B1FEBFF722FB61C1E3DA401E2189FE882CC0A43CD2C4D35A4` |
| `tests/test_ir_s1_boundary_adversarial.py` | 408,251 | `17014D1BE158F53B19FB42FED9F4525EBB002C20AEAE2DDDCE84CBB977D49D0B` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 498,293 | `1DCC75D84633E30522358A93D9111230B7A07CF57845FB1503901DE803F4CD49` |
| `src/mrie/doctor.py` | 82,002 | `033294B112E59E389B7E7501EA6745A45EC89A7072879E792867505778E0407E` |
| `tests/test_cli.py` | 12,896 | `1ACB498D217E6E2F90A7C1F1A741E348321BA9ACD225617DB9AC837A9E787111` |
| `tests/test_doctor.py` | 58,419 | `0388804C1579AAA9D4EA50AE07C2BE3FB03CADAF3314EE7C7EEED70066C0F2EC` |
| `tests/test_ir_s1_synthetic_gate.py` | 642,645 | `2DB515074CB103E2EFD35B32D878010E6C968312E4F99EF7ED617765098BF745` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`FCE5E0E7127B4943608F2109349A2008B2DB5514B3D6C1F901D12263CA849EF0`.
The rejection applies to exactly these bytes and Git identity. Candidate 63
must not be executed.

## P1 — the expanded record-contract identity is not canonical

Candidate 63 freezes the 41-record expanded record-contract manifest as
10,847 bytes at SHA-256
`D87C470A265123E58DFAB2A14EAF4CFB0EC077B42D240C2018A6B6BDEDBC48BB`.
That digest is the insertion-order serialization in which `max_count` precedes
`max_bytes`. The governing canonical serializer sorts object keys lexically,
so the exact same 10,847 bytes of logical content serialize with `max_bytes`
before `max_count` and hash to
`2814BCDD2ADACD519EE0A1BC002D329CC697AFF51A116EF2AB4CF885A1ECE5C6`.

Both production entry paths call the canonical key-sorting serializer and
then compare the result to the insertion-order digest. Each therefore throws
during preflight before a rehearsal can begin. The mandatory exact-contract
regression independently uses sorted-key serialization while asserting the
same stale digest. These manifestations share one root cause and count as one
P1 production blocker.

## P2 — the decomposed runtime-path oracle includes four unintended spaces

`tests/test_ir_s1_synthetic_gate.py::_runtime_path_guard_contract_results()`
constructs its expected production slice with a raw triple-quoted literal.
The literal's closing delimiter is indented four spaces, making those spaces
part of the expected value after the final newline. The expected value is
therefore 1,391 bytes while the exact coordinator slice is 1,387 bytes.

The named `guard.extracted_text` assertion is deterministically false even
though the production runtime-path prefix itself remains the correctly frozen
8,389 bytes at SHA-256
`1232CC39E1FE65F3C4D5587AC5628EE5B2ADC9C3B79E30BA80BE9FC917B3D699`.
This is one P2 mandatory static-regression defect, in the same class as the
stale runtime-path predicate corrected after Candidate 62.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the exact 1,175-byte compact manifest, complete
normalized `CURRENT_PHASE.md` template and all seven substitutions, five
Candidate 63 semantic lines, Candidate 62's fixed outcome, every declared
lifecycle, semantic, source, PowerShell, registry, and contract fingerprint,
the 68-selector inventory, exact 37/81 command inventories with zero
unresolved commands, 90% coverage/no-omit policy, Git whitespace,
append-only timeline, permitted ignored residue, and a clean checkout.

All eleven preserved aggregates independently rehashed exactly at 490 roots,
8,211 files, and 29,017,107 evidence bytes, with every per-candidate compact
manifest length and digest matching. No loose boundary file, reparse entry,
`.pending` artifact, Candidate 63 runtime root, focused-argument residue, or
new coverage residue was present.

Candidate 63's bounded corrections for Candidate 62's five P1 and four P2
runtime classes otherwise reconcile. Failure schema v3, terminal schema v8,
independent output and completion evidence, completed-child and command-
deadline precedence, governed fixture budgets, capacity bounds, preserved
primary diagnosis, create-once disposition, cadence-tail handling, decomposed
atomic-publication predicates, bounds-safe mutation discovery, and the
228/236/240 path-capacity chain remain coherent. Candidate 46's same-directory
exclusive `.pending` write, durable flush, writer close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, typed failure outcomes, and strict final
retention remain preserved. `SharedWriterExpected` and all former explicit
uses remain absent.

No Candidate 63 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, network, protected path, or candidate behavior ran during review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 63 preserved Candidate 46's staged atomic-publication correction;
Candidate 63 is rejected only for the distinct canonical-digest blocker and
four-space static-oracle defect above.

## Candidate 64 correction boundary

The user's standing explicit direction authorizes continued reversible,
project-local Phase 3 work until completion unless an irreversible action is
required. Under every narrower governing restriction, that authorizes only
recording this rejection; replacing the ten stale expanded-manifest digest
pins with the exact canonical sorted-key digest; removing the four unintended
spaces from the sole raw-literal closing boundary; adding Candidate 63's fixed
rejection anchor; rotating lifecycle semantics from Candidate 63 to Candidate
64; repinning every affected identity, fingerprint, normalized phase template,
and ordered compact manifest; preserving every runtime implementation
invariant and all eleven exact failed-attempt aggregates; performing only
static/parser verification; and preparing, freezing, committing, and
submitting Candidate 64 for fresh independent exact-byte static review.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 64 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
