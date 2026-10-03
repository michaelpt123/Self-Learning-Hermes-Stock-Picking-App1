# IR-S1 Replacement Full Candidate 52 — Independent Review Rejection

**Review record date:** `2026-10-03`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `6d15fb5b54bb378dd1d616bf34f988b2e0dcd846`
**Reviewed parent:** `5227605033c9ad4eb75e9d22a2ce77af2774ce1d`
**Reviewed tree:** `d689f1347c486b695fcfe5c1eff2687e75b99296`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,220 | `6CB4ABAD89FB6A8C9B516673E3241208B0A44B6458E36D387650DD722A265117` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,326 | `D926D31595E1E962DD1D4053C4092BF9442CFC1E2922BA060DF272E9A15D29FE` |
| `tests/test_ir_s1_boundary_adversarial.py` | 214,065 | `4EF903B758436C5C770D569E4EB0E9CB0D1D210FB33A4C9FB4256652ECC4C8C9` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 248,416 | `07EF6092FC25EA48044BA8CF04C3C39E620A78DD41E2A257C411C3206CA37CA3` |
| `src/mrie/doctor.py` | 61,444 | `E68FA0512B032E22C226B74861CC7AE442334FF627FAFF76E1F731011EDE9E24` |
| `tests/test_cli.py` | 12,896 | `F787FE20632F732C89CFF1B42A8226A015F413932483460B2E3D3824CBA2F1F6` |
| `tests/test_doctor.py` | 53,860 | `33E9F499023302A92650AD5529CAF03DEEBFDFD94EE066E38AB317E988547199` |
| `tests/test_ir_s1_synthetic_gate.py` | 367,422 | `888038DBD0B8C314825A52D87522CAE55D49551BDFB7E68FECDB9A373F5443EF` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`914096E36A5E1E205195C2C772F9038E9CBA1E0623D0200461EC638C300DE63F`.
The rejection applies to exactly these bytes and Git identity. Candidate 52
must not be executed.

## P1 — stale clean-state ceiling rejects valid retained evidence

Candidate 52's two entry-contract capacity copies correctly permit final
evidence paths through 228 characters and same-directory `.pending` paths
through 236 characters under the hard 240-character staged-path ceiling.
However, `Test-IrS1CleanState` in `scripts/security_check.ps1` retained the
older dominant check `$evidencePath.Length -gt 221` before its redundant
240-character check.

Two mandatory frozen selectors deterministically expose the contradiction:

- `completion_handoff_deadline_crossing` uses a 47-character rehearsal ID,
  creating a 183-character root and a 223-character continuous-revalidation
  batch final path. Its valid success path flushes the partial batch before
  the forced completion-handoff deadline crossing.
- `posttermination_observation_failure` uses a 46-character rehearsal ID,
  creating a 182-character root and a 222-character batch final path. Its
  one-second observation deadline, 50-millisecond cadence, and ten-sample
  batch produce a retained batch on the governed path.

The focused session fixture inventories existing roots before its sole
`yield`, so roots created later by those selectors remain after the focused
process. `scripts/check.ps1` then mandatorily invokes
`security_check.ps1 -RequireClean -IrS1OfflineVerification` before the
complete pytest/coverage gate. The stale 221-character check therefore
rejects valid retained evidence even when the focused selectors themselves
pass. This blocks the mandatory gate and is P1. The missing static regression
is supporting evidence for the same defect, not a separate finding.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the 1,175-byte compact manifest, complete
pending and normalized `CURRENT_PHASE.md` identities, all seven lifecycle
substitutions, every declared lifecycle, semantic, and source fingerprint,
the 68-selector 15/53 split, 38/76 command inventories, 90% branch and
statement no-omit policy, Git whitespace, append-only timeline, runtime-
residue absence, and a clean checkout.

Both entry-contract capacity copies correctly separate the canonical
236-character maximum staged path from each actual prospective path's
at-most-240 check. The broker uses `OrdinalIgnoreCase` for normalized Windows
runtime operands, and the coordinator explicitly sorts ordered-dictionary
records through the `role` key. No other deterministic startup mismatch was
found.

All four preserved aggregates remain exact and disjoint: Candidate 33 at 49
roots / 294 files / 596,618 bytes, Candidate 34 at 49 / 294 / 622,248,
Candidate 43 at 49 / 491 / 1,640,880, and Candidate 49 at 1 / 10 / 33,608.
Together they contain 148 roots, 1,089 files, and 2,893,354 evidence bytes.

Candidate 52 preserves exclusive same-directory `.pending` creation,
complete write and durable flush, writer close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, and strict final-read retention.
`SharedWriterExpected` and all former uses remain absent.

No Candidate 52 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, network, protected path, or candidate behavior ran during review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before the bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 52 preserved Candidate 46's staged atomic-publication correction;
Candidate 52 is rejected solely for the clean-state ceiling P1 above.

## Candidate 53 correction boundary

On October 3, 2026, the user explicitly instructed the work to continue
through successive candidates at GPT-5.6 Sol / Ultra until this portion passes
or Candidate 59 fails with Candidate 60 ready. That standing instruction
authorizes the bounded Candidate 53 correction: record this rejection; change
the clean-state final-evidence ceiling from 221 to 228 characters; add a
mandatory exact static regression that rejects restoration of 221; rotate the
governed lifecycle and static mirrors to Candidate 53; repin exact identities,
fingerprints, the normalized phase template, and compact manifest; preserve
all 148 exact roots and every other Candidate 52 implementation invariant;
perform static/parse-only checks; and freeze and commit Candidate 53.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 53 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
