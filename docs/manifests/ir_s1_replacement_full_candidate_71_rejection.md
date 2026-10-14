# IR-S1 Replacement Full Candidate 71 — Independent Review Rejection

**Review record date:** `2026-10-14`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `fc9a174ad50c38fdd45142f407f3117093ba1b55`
**Reviewed parent:** `e84cfb48b41785d53146e95f1692cd28e99a613a`
**Reviewed tree:** `613800f36d40530f4ad3a5b1fb276282bc42ded5`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ZERO_P1 / TWO_P2 / ONE_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 243,634 | `7F80A06F9FE762A1719CC507FFDD652AE687BCB909CE7B39EEC34B3CCBDB3AF9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 435,826 | `27E63840BF97509096ED3A13A11B90BE6177ECD12B14C82AE42F80AE9F383FDE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 487,421 | `6DC65D00E2B624C650B47630856A80CD3F9B5E4EB71A997F31805C0B204F7B07` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 589,553 | `EA8869A9C8482A36EF35F437F21AED98F8AC091257E0A957310EFF11D5C56B33` |
| `src/mrie/doctor.py` | 99,062 | `D2E7A510943367E20AE9DB34A5BEF39A09F0F0F22FD25222A4D7A52FA659F6D8` |
| `tests/test_cli.py` | 12,896 | `AE30B5254EFF5EA2E7706D5CE11D0EE831B7F44F5EDC521FB9A8F8BDA80E3055` |
| `tests/test_doctor.py` | 60,672 | `E913B9F6CA00E1D9E2276C9ADB83EB6C3C29C73EDDFA0750814DB6161DAB5D12` |
| `tests/test_ir_s1_synthetic_gate.py` | 734,346 | `D4A2FF540FB25E2DB6B0F776FF1EDD91DAB16BFD6312F37B721666A72367FF97` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace or trailing newline, is exactly 1,175 UTF-8 bytes at SHA-256
`8602A44105D927FCF9C6FC2DB65D2FC8DC41B6007D06922C97367C8FC6698463`.
The rejection applies to exactly these bytes and Git identity. Candidate 71
must not be executed.

## P2 — two mandatory Ruff lint violations

Locked project-local Ruff 0.16.4 reports two `SIM300` violations in
`tests/test_ir_s1_boundary_adversarial.py`. The two equality assertions place
the derived expression on the left and `calculated_samples` on the right.
Ruff's deterministic correction reverses those operands without changing the
equality relation:

```text
calculated_samples == CAPACITY_FIXTURE_SAMPLES_PER_BATCH + 1
calculated_samples == 2 * 10
```

`scripts/check.ps1` mandatorily invokes `ruff check .`; the exact Candidate 71
bytes therefore cannot complete the governed gate. The two manifestations
share one static-quality root cause and count as one P2.

## P2 — four mandatory formatter failures

Locked project-local Ruff 0.16.4 reports that these four exact files would be
reformatted:

- `src/mrie/doctor.py`;
- `tests/test_doctor.py`;
- `tests/test_ir_s1_boundary_adversarial.py`; and
- `tests/test_ir_s1_synthetic_gate.py`.

`scripts/check.ps1` mandatorily invokes `ruff format --check .`; the exact
Candidate 71 bytes therefore cannot complete the governed gate. The four
manifestations share one formatter root cause and count as one P2. The
review's read-only Ruff commands made no writes.

## P3 — stale next-action handoff sentence

`docs/PROJECT_MEMORY.md` says the next action is the governed one-commit
Candidate 71 freeze followed by fresh review even though the exact freeze
commit already exists and the review recorded here has completed. This is one
stale operational-handoff sentence. It does not change runtime behavior.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the exact 1,175-byte compact manifest, the
complete normalized `CURRENT_PHASE.md` template and all seven substitutions,
the lifecycle and semantic maps, source and registry fingerprints, the
Candidate 70 immutable outcome and eighteenth-aggregate admission, and the
bounded five-token `$contractMatches` correction.

The production correction itself is sound: the bound `Test-IrS1CleanState`
block contains exactly five `$contractMatches` accumulator tokens and zero
lowercase `$matches` accumulator tokens, while both legitimate automatic
`$Matches[1]` references and the unrelated broker-local variable remain
intact. All five independent structural regressions reject a reversion to the
colliding name. Source-derived schema counts remain 12 / 11 / 9.

The review also reconciled all eighteen exact aggregates at 826 roots, 17,641
files, and 63,046,793 evidence bytes; the 68-selector inventory; 37/81 command
inventories; branch-enabled 90-percent coverage with no omissions; Candidate
46's same-directory exclusive `.pending` write, durable flush and close,
no-replace `MOVEFILE_WRITE_THROUGH` publication, and strict final retention;
complete `SharedWriterExpected` removal; the 228/236/240 path-capacity chain;
Git whitespace; append-only history; permitted residue; and a clean checkout.

No Candidate 71 test, Doctor command, project script, gate, entry path,
contract harness, coordinator, broker, fake backend, child, candidate
behavior, or embedded C# compiler ran during review. No network, source,
protected-data, `M:`, dependency, elevation, real host-security, outside-root
incident-path, later-checkpoint, irreversible, or Tier 1 action occurred.

## Candidate 72 correction boundary

After the exact Candidate 71 verdict and one bounded Tier 3 successor action
were presented, the user stated exactly: `continue straight thru. You have my
explicit authorization to just keep going. We don't need to keep wasting time
by you sitting there waiting for me to simply say continue. DISREGARD rule 8s
mandate of treating a general “continue indefinitely” instruction as reusable
authority when the work changes materially to a new candidate`. That action
is limited to recording this rejection; applying the two deterministic `SIM300`
operand reversals; applying locked Ruff 0.16.4 formatting only to the four
named files; correcting the stale handoff sentence; adding Candidate 71's
fixed rejection anchor; rotating the governed lifecycle to Candidate 72;
repinning every induced file identity, source fingerprint, lifecycle and
semantic identity, normalized phase template, and ordered compact manifest;
preserving all eighteen exact aggregates and every unrelated runtime
invariant; performing static/parser/Ruff verification; preparing and
committing one exact Candidate 72 freeze; and obtaining three fresh
independent exact-byte reviews plus root reconciliation.

This creates no Candidate 72 acceptance or execution authority. It authorizes
no test, gate, Doctor command, project script, entry path, harness,
coordinator, broker, child, candidate behavior, embedded compilation,
network/source access, live raw/private or `M:` access, dependency or
environment change, host-process or incident-path query, elevation, real
host-security action, later checkpoint, irreversible action, or Tier 1
authority.

## Review method and limitations

The disposition is based on static, project-local exact-byte review. Ruff was
invoked only in read-only check modes during review. No MRIE behavior was
executed. Candidate 72 requires its own exact freeze and fresh independent
exact-byte review before any acceptance decision may be considered.
