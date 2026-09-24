# IR-S1 Replacement Full Candidate 24 — Independent Static Review

**Review date:** `2026-09-24`
**Independent-review completion:** `2026-09-24T11:34:25-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `eb9615edb4106ca6cf130dd4b2f0d44051a2acd0`
**Reviewed parent:** `a0be01d1878d00aaaff410cfb287d48fc1a4ed3e`
**Reviewed tree:** `30824765640f42d2e39db2ecf66cbe12bf5a50d3`
**Review type:** three fresh independent Ultra read-only exact-byte static review tracks plus root reconciliation
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `INDEPENDENTLY_APPROVED / PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact approved static-candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `5D47E0FCE79F53B678C46EBE02B14EAACCF588FE917740E2B900E0FC9806080E` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 231,675 | `E6BF6ED3BFBD7978ACDE13F8E1DE13763631B5D7A0804B3128DF45D0B95E40F0` |
| `src/mrie/doctor.py` | 38,145 | `9575934C91AED7734BD08A3BCF0BC868BBBC74A203541250A4FACE3FAFC2DD0B` |
| `tests/test_cli.py` | 12,444 | `A07DD45B9C39B8FC4540F46F01E47200ECE30133C1C20AA60BC5BBDD22067064` |
| `tests/test_doctor.py` | 38,883 | `21340AE7B957CEA881CBD28A54CD7AC841BFCFCEE6C6132DC71E1A285377897E` |
| `tests/test_ir_s1_synthetic_gate.py` | 84,826 | `C3FE39A829DAA3B3CB81EC996ABB8D149E576DDB811B79FF23F8B40848FECD9D` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. All three independent tracks and root reconciliation
reconstructed exactly 1,174 bytes at SHA-256
`6AD6B2CCC3CD68757F4F7D2436EB738F28AB490BEBB4073CE17FCEB8B6606052`.
The reviewed commit, parent, tree, nine ordinary Git blobs, worktree files, byte
counts, and SHA-256 identities reconciled exactly.

The verdict applies only to this exact commit and these exact bytes. Any
candidate-byte change invalidates the approval and requires a new freeze and
fresh independent exact-byte static review.

## Three fresh Ultra review tracks

### Track 1 — exact identity, history, and governance reconciliation

The first track independently reconciled the reviewed commit, parent, tree,
nine-file identity table, ordered-manifest construction, ordinary file modes,
clean reviewed worktree, Candidate 23 rejection, Candidate 24 freeze, and the
unchanged disposition of every earlier rejected or retired candidate. It found
no identity substitution, history rewrite, stale current-status claim, or
acceptance or execution claim.

### Track 2 — Candidate 23 correction closure and mandatory-gate contracts

The second track independently reviewed Candidate 23's two P1 findings and the
exact Candidate 24 corrections. The mandatory cache-provider assertion binds
the separate adjacent `-p` and `no:cacheprovider` response-file arguments. The
anchored success-summary contract accepts both the locked pytest 9.1.1
seconds-only form and its optional parenthesized `H:MM:SS` duration suffix while
retaining the exact 68-pass and no-skip/no-xfail/no-deselection rules. The static
short- and 60-second regression definitions, exact function fingerprints, and
68-selector inventory reconcile without weakening the nonzero-stop or cleanup
contracts.

### Track 3 — security, no-egress, and downstream consistency

The third track independently reviewed the unchanged coordinator, broker,
adversarial-test, and security-script bytes; the propagated Candidate 24 pins;
doctor and CLI status surfaces; security and no-egress boundaries; coverage and
omission constraints; and the downstream governance statements. It found no new
host-policy, network, elevation, live-data, dependency, or authority surface and
no P1, P2, or P3 issue.

All three tracks and root reconciliation returned
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

## Static limitations and acceptance boundary

This is exact-byte static approval only. Review did not run a pytest test,
project PowerShell script, security or quality gate, doctor command, candidate
entry path, contract behavior harness, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle. It produced no runtime result,
`PASS_SYNTHETIC` evidence, or runtime approval.

At this review milestone Candidate 24 remains unexecuted, not accepted, not
executable, and pending explicit user acceptance. This review does not authorize
or consume offline execution, network/source access, DNS/socket/HTTP activity,
live raw/private access, `M:` access, dependency/environment changes,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store access, an
IR-R1 action, Checkpoint 3C, `IR-A1`, Phase 6+ work, or any Tier 1 action.
