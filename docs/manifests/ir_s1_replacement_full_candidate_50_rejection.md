# IR-S1 Replacement Full Candidate 50 — Independent Review Rejection

**Review record date:** `2026-10-03`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `119a21e051e6aea20733ed4355fb13c2fe685fbc`
**Reviewed parent:** `8b1b91dbf88d4395edb817f1a8ff9a6979c744ee`
**Reviewed tree:** `9f86a5a2143cd270056eaaaa85e78443ee4f9611`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / FIVE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,054 | `9D3019E146F379DFE83B49FCDC79DF6BE923B7D0B8AF86C34BCF9851FD6D3F53` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,099 | `4870329F94487F464D9E5D9A217978152E3111D6868E01DFA4E3201F40477415` |
| `tests/test_ir_s1_boundary_adversarial.py` | 213,316 | `0616D89EF53A8A9871A92FB2B359B52039D95432EAFED1B845EA25EB5D09EA43` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 248,416 | `5AFE2C3D5DB0AB4BFAF964DE591CBA202F3F602EEB72EF3A8D26FCDEAE89354B` |
| `src/mrie/doctor.py` | 57,853 | `DC3B3FC5703C3E5F2C635651DA25FBAFBB423A0CDD8F74701D860231C1EB6D10` |
| `tests/test_cli.py` | 12,896 | `AAF3E6A8CF662DAAECCBB0BCC5D91B0A5CCA389B57C9BB0B23DD80EA1C226B74` |
| `tests/test_doctor.py` | 53,412 | `6EE00326F4AAACDA631EA965305E16FF5678EAF863B447F111E92934BBC5D62A` |
| `tests/test_ir_s1_synthetic_gate.py` | 366,293 | `A2251CD6EB51909D203CD16217826D945139DEC175F4B98B0AEB7DF8B3F09D0E` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`3855F95AEB5327AE54D96B07AC3E03F4350AC9F9CEC136AD175CC63DA6C676FF`.
The rejection applies to exactly these bytes and Git identity. Candidate 50
must not be executed.

## P1 — mandatory security-function fingerprint is stale

Candidate 50 changed `Test-IrS1EntryContracts` by rotating the frozen
adversarial-file identity. Its exact newline-inclusive source is 27,746 bytes
at SHA-256
`D948268B500DB417104505EF1817057E36089D29B81FBDA726BC4E681693FB6E`,
but the mandatory focused regression and Candidate 50 freeze still pin
Candidate 49's `D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`.
The mandatory security-contract selector therefore cannot pass.

## P1 — actual rehearsal paths are incorrectly required to equal the maximum

Both state-capacity copies compute the current rehearsal's longest derived
path plus the eight-character `.pending` suffix, then require that actual
length to equal 236. The 236-character identity is the canonical maximum for
a 48-character rehearsal identifier, not the required length of every valid
rehearsal path. Consequently 47 valid-entry selectors with shorter identifiers
must fail before state-root creation. Only the maximum-length
`mutable_backend_replacement` case can pass this check, exactly matching the
Candidate 49 result topology: 20 passed, 48 failed, and one new root.

## P1 — equivalent Windows runtime paths are compared case-sensitively

The broker compares normalized `$PSHOME\powershell.exe` and
`$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe` with
case-sensitive `-cne` before `broker-started.json`. Candidate 49's preserved
runtime identity uses `C:\Windows`, while the host `SystemRoot` spelling is
`C:\windows`; ordinal comparison is false and ordinal-ignore-case comparison
is true. This reintroduces the Candidate 25 startup defect after the
coordinator had already been corrected to use `OrdinalIgnoreCase`.

## P1 — ordered-dictionary governing identities are not canonically sorted

`New-GoverningIdentityRecord` returns an `OrderedDictionary`, but the
coordinator applies `Sort-Object -Property role`. That property form does not
sort by the dictionary key and produces an unstable noncanonical order. The
preserved Candidate 49 payload begins with `RUNTIME_TRUST_BOUNDARY`; the broker
requires `ADR_0012` at index zero and must reject the manifest before
`broker-started.json`. An explicit dictionary lookup in the sort key is
required.

## P1 — the recorded session-fixture cascade diagnosis is impossible

Candidate 50 states that Candidate 49's newly created root was folded into the
Candidate 43 aggregate by the session-autouse fixture and caused all 48
failures. The fixture inventories and classifies every pre-existing root once
before its sole `yield`, while all 68 selectors run in that same process.
Candidate 49 preflight had 147 roots; the new root did not exist until later in
the run. It therefore could not affect fixture setup in that run. Candidate 50
corrects a necessary next-session preservation classification, but its false
causal diagnosis left the three actual mandatory implementation blockers
unchanged.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the 1,175-byte compact manifest, the 190,797-byte
normalized canonical phase template at SHA-256
`1EF4A2A3A39767700D1E8ACB9611ABFEC93E46DA384824ABB591B515264CB608`,
all seven lifecycle substitutions, every other declared lifecycle, semantic,
and source fingerprint, the 68-selector 15/53 split, 38/76 command inventories,
90% branch and statement no-omit policy, Git whitespace, append-only timeline,
runtime-residue absence, and a clean checkout.

All four preserved aggregates remain exact and disjoint: Candidate 33 at 49
roots / 294 files / 596,618 bytes, Candidate 34 at 49 / 294 / 622,248,
Candidate 43 at 49 / 491 / 1,640,880, and Candidate 49 at 1 / 10 / 33,608.
Together they contain 148 roots, 1,089 files, and 2,893,354 evidence bytes.

Candidate 50 otherwise preserves exclusive same-directory `.pending` writes,
complete write and durable flush, writer close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, and strict final-read retention.
`SharedWriterExpected` and all 23 former uses remain absent. Candidate 45's
publication-order defect is not reintroduced.

No Candidate 50 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, network, protected path, or candidate behavior ran during review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before the bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 50 preserved Candidate 46's staged atomic-publication correction;
Candidate 50 is rejected for the five distinct P1 findings above.

## Candidate 51 correction boundary

On October 3, 2026, the user explicitly instructed the work to continue
through successive candidates at GPT-5.6 Sol / Ultra until this portion passes
or Candidate 59 fails with Candidate 60 ready. That authorizes the bounded
Candidate 51 correction: record this rejection; preserve all 148 exact roots;
separate the canonical 236-character proof from actual at-most-240 checks;
restore `OrdinalIgnoreCase` in the broker; sort governing identities through
the dictionary `role`; correct the false causal narrative; add matching static
regressions; rotate and repin governance; perform static/parse-only checks; and
freeze and commit Candidate 51.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 51 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
