# IR-S1 Replacement Full Candidate 58 — Independent Review Rejection

**Review record date:** `2026-10-04`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `e03b047c8a92f34464975fde48899a072403b87d`
**Reviewed parent:** `0d53f685689b3157f0518f521e9f4d4f238ba821`
**Reviewed tree:** `dd971c81390db2eed86491277a7ec0db191efa12`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,866 | `E8BD9A74A166A507B51D490B5749AF6DAA0FF2E06F306BFC12649B540011A0C1` |
| `scripts/ir_r1_no_egress_broker.ps1` | 372,476 | `5B966056E9002A4B0DF2620326A49BA9FE4240F63A3073654FB7C5F745421718` |
| `tests/test_ir_s1_boundary_adversarial.py` | 269,749 | `BB06289E6B655B2F1118DE23C2D465EDAEDDFFB383336376D72BD2F76E00E593` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 334,673 | `EB49FE72B77FD6BDA98A6F100285B1D98D7EE9B7D206F79FFF58C3CE61C15B61` |
| `src/mrie/doctor.py` | 73,089 | `CE5BE45F74E2FF9F8FE302B9C94D6DF045E4582EE4CF9AA980E3DEB4F14932AF` |
| `tests/test_cli.py` | 12,896 | `EDEB48D8A5DDF85E1208546055C68528E2EA39A50FFA83E1522FF478B8B69BFA` |
| `tests/test_doctor.py` | 56,651 | `AEB3DB37CD3D28EEC056E992F9A392B00FE8905394626883F3A69CCD71965813` |
| `tests/test_ir_s1_synthetic_gate.py` | 468,555 | `959C4DED1CFB7CBB9AB5FAC593D3C6D80B9C1E7712B34A5C2674BF2CF172FD90` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`59CA1A6A6291FDD41D3CB535FD38DDD75BE8C5E2684CAF37099DBB5BADE65AA8`.
The rejection applies to exactly these bytes and Git identity. Candidate 58
must not be executed.

## P1 — stale preserved-state routing mirror makes the mandatory focused gate fail

`tests/test_ir_s1_synthetic_gate.py::_candidate27_security_contract_surface_is_exact()`
defines an exact `preserved_state_selection` multiline source block whose
routing ends with Candidate 56 and then falls through to the schema map. The
exact frozen `scripts/security_check.ps1` correctly contains the additional
Candidate 57 branch:

```powershell
elseif ([int]$aggregateContract.Candidate -eq 57) {
    $preservedStateNames = $candidate57StateNames
}
```

Consequently, `security_source.count(preserved_state_selection)` is zero
instead of one and the helper deterministically returns `False`. Mandatory
test `test_ir_s1_candidate23_security_contract_is_behaviorally_bound` asserts
that helper, and that test is explicitly present in `scripts/check.ps1`'s
frozen focused selector inventory. Candidate 58 therefore cannot pass its
mandatory focused proof. This is P1.

All three independent tracks converged on this finding. No additional P1, P2,
or P3 finding was identified.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the exact 1,175-byte compact manifest, complete
normalized `CURRENT_PHASE.md` template and all seven substitutions, every
declared lifecycle, semantic, doctor, security, broker, serializer,
adversarial, governed-source, and remaining-source fingerprint, the 68-
selector 15/53 split, exact 38/79 command inventories, 90% branch and
statement no-omit policy, Git whitespace, append-only timeline, permitted
residue, and a clean checkout.

Candidate 58's bounded broker diagnostics, captured child-output preservation,
three failure-writer inventory, and fresh deadline-admission ordering all
reconciled. Candidate 46's same-directory exclusive `.pending` write, durable
flush, writer close, no-replace `MOVEFILE_WRITE_THROUGH` publication, and
strict final retention remain preserved. `SharedWriterExpected` and all 23
former explicit uses remain absent, and the final/staged/hard path-capacity
chain remains 228/236/240 characters.

All eight failed-attempt aggregates independently reconciled at 344 roots,
4,475 files, and 14,984,245 evidence bytes, with every recursive compact
manifest digest matching. No `.pending` entry, reparse entry, or loose top-
level boundary file exists; the sole non-JSON evidence object remains the
governed four-byte Candidate 53 fixture.

No Candidate 58 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, network, protected path, or candidate behavior ran during review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before its bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 58 preserved Candidate 46's staged atomic-publication correction;
Candidate 58 is rejected only for the distinct stale static mirror above.

## Candidate 59 correction boundary

The user's standing explicit direction authorizes continued reversible,
project-local Phase 3 work until completion unless an irreversible action is
required. Under every narrower governing restriction, that authorizes only
recording this rejection; adding the exact Candidate 57 routing branch to the
stale `preserved_state_selection` mirror; binding a negative mutation that
proves removal or alteration of the branch is rejected; adding Candidate 58's
fixed rejection anchor; rotating lifecycle semantics from Candidate 58 to
Candidate 59; repinning every affected identity, fingerprint, normalized
phase template, and ordered compact manifest; preserving every runtime
implementation invariant and all eight failed-attempt aggregates; performing
only static/parser verification; and preparing, freezing, committing, and
submitting Candidate 59 for fresh independent exact-byte static review.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 59 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
