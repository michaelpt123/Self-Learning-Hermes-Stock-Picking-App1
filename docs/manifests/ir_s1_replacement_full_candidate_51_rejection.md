# IR-S1 Replacement Full Candidate 51 — Independent Review Rejection

**Review record date:** `2026-10-03`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `5227605033c9ad4eb75e9d22a2ce77af2774ce1d`
**Reviewed parent:** `119a21e051e6aea20733ed4355fb13c2fe685fbc`
**Reviewed tree:** `a97958f70ad614695927b8a8ccd1cff427de4384`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ZERO_P1 / ZERO_P2 / ONE_P3`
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
| `src/mrie/doctor.py` | 60,044 | `5CD2A93BADDD2A9F85D19C5B733E5EC8FEE39B4125E3AF29C678793BC9F9CD18` |
| `tests/test_cli.py` | 12,896 | `2B2A18C3BAE3134967C7EFD59B2C21DB966AEE365885D05BA1A695C622AFD41A` |
| `tests/test_doctor.py` | 53,636 | `8EB3A48FC968E726057D47BB5287183A55409944DEBAC54131B160E88B768975` |
| `tests/test_ir_s1_synthetic_gate.py` | 367,202 | `E27B068EB882A7E0A2B23B1B018B653AF660228872AAE45BAF5766B1DCCBB2A4` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`5161D6F896746914A8ECBC6646E46F14A53E900DC42E965E4A32E5E1B672F60A`.
The rejection applies to exactly these bytes and Git identity. Candidate 51
must not be executed.

## P3 — Candidate 49's executed check is attributed to Candidate 50

The maintained `docs/PROJECT_MEMORY.md` next-task handoff states that Candidate
49's shorter valid-entry identifiers failed "Candidate 50's" erroneous
exact-236 actual-path check. Candidate 49 was the candidate that executed that
check. Candidate 50 was created only after Candidate 49's failed attempt and
was never executed. The same memory's final summary and the canonical
Candidate 51 records attribute the failure correctly.

This is a chronology and continuity defect rather than an implementation or
safety defect. Candidate 51's freeze requires rejection for any P1, P2, or P3,
so the single P3 is dispositive.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, tree, all nine ordinary Git
blobs against worktree bytes, the 1,175-byte compact manifest, the complete
pending and normalized `CURRENT_PHASE.md` identities, all seven lifecycle
substitutions, every declared lifecycle, semantic, and source fingerprint,
the 68-selector 15/53 split, 38/76 command inventories, 90% branch and
statement no-omit policy, Git whitespace, append-only timeline, runtime-
residue absence, and a clean checkout.

Both capacity copies correctly separate the canonical 236-character maximum
staged path from each actual prospective path's at-most-240 check. The broker
uses `OrdinalIgnoreCase` for the exact normalized Windows runtime operands,
and the coordinator explicitly sorts ordered-dictionary records through the
`role` key. The complete bootstrap chain through broker readiness exposed no
additional deterministic mismatch.

All four preserved aggregates remain exact and disjoint: Candidate 33 at 49
roots / 294 files / 596,618 bytes, Candidate 34 at 49 / 294 / 622,248,
Candidate 43 at 49 / 491 / 1,640,880, and Candidate 49 at 1 / 10 / 33,608.
Together they contain 148 roots, 1,089 files, and 2,893,354 evidence bytes.

Candidate 51 preserves exclusive same-directory `.pending` creation,
complete write and durable flush, writer close, no-replace
`MOVEFILE_WRITE_THROUGH` publication, and strict final-read retention.
`SharedWriterExpected` and all former uses remain absent.

No Candidate 51 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, network, protected path, or candidate behavior ran during review.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before the bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 51 preserved Candidate 46's staged atomic-publication correction;
Candidate 51 is rejected solely for the continuity P3 above.

## Candidate 52 correction boundary

On October 3, 2026, the user explicitly instructed the work to continue
through successive candidates at GPT-5.6 Sol / Ultra until this portion passes
or Candidate 59 fails with Candidate 60 ready. That standing instruction
authorizes the bounded Candidate 52 correction: record this rejection; correct
the Candidate 49/Candidate 50 chronology; keep failed-attempt and rejected-
candidate sets disjoint; rotate the lifecycle and static mirrors to Candidate
52; repin exact identities, fingerprints, the normalized phase template, and
compact manifest; preserve all 148 exact roots and Candidate 51's
implementation corrections; perform static/parse-only checks; and freeze and
commit Candidate 52.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 52 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
