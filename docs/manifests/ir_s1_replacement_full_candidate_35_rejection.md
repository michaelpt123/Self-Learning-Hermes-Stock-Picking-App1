# IR-S1 Replacement Full Candidate 35 — Independent Review Rejection

**Review date:** `2026-09-27`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `4b3d386c190f92a5172a4eeb5df1c8b12dd1b61d`
**Reviewed parent:** `41931110e6588e8fd8355f42e035fac616dd3fcc`
**Reviewed tree:** `48d1e7de14814c9794691092ab36b1f0e591e81e`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review plus root audit and reconciliation
**Verdict:** `REJECT / ONE_P1 / ONE_P2 / ONE_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,198 | `C3F2CB844A151E51C5DE60F66DCF55798F92195FBF9609620B4C10AC3ABE2A22` |
| `scripts/ir_r1_no_egress_broker.ps1` | 361,749 | `E155B1FF92BB340A9A189279CCB70DD921D8887AB4DC6E33CEB399093CBEFD8A` |
| `tests/test_ir_s1_boundary_adversarial.py` | 204,661 | `FB11735E27BF5BD5925545703FE0C035289B095CFF856FC1C4B1A2B7219250C7` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `AC0279E0D6BFF48260D747578EFCFF942ABC56902CE067726FF0C97D13C8367E` |
| `src/mrie/doctor.py` | 40,654 | `6AAB6C6C279864D6FCDBC7D8A6FA40537D449079C1851398EA746DECD499F596` |
| `tests/test_cli.py` | 12,444 | `56561FBD1064A2D18857025D63F79FF52F5AA0CB0E87ABA6A7A00BA6DCA38678` |
| `tests/test_doctor.py` | 46,392 | `7699749F0EC90CA5C67703898A5016C10002365C01231FFC9653001DE600C9D7` |
| `tests/test_ir_s1_synthetic_gate.py` | 354,121 | `B7B14B98C50E96A781A13F88C3DDCFE2CCBC1A79405A8010FED3A010FC41308E` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`D0BF405A5D9176CB5EBB68246738AC66A9BF1ED5C7A6F30B1A001793FA9F83F6`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, hashes, and manifest identity reconciled exactly.

The verdict applies only to these exact bytes. Candidate 35 must not be edited,
substituted, accepted, tested, or executed.

## P1 — retained create/write files still reject the second identity open

Candidate 35 correctly removed unnecessary delete access from the second
identity-check handle and preserved delete sharing, but it did not account for
Windows' symmetric share-mode rule. `CreateWriteFlush()` retains the first file
handle with `GENERIC_WRITE`; its share mask admits read and, conditionally,
delete, but not write. `Revalidate()` then opens a second file handle whose
share mask also omits `FILE_SHARE_WRITE`. Because the existing retained handle
has write access, the new open is share-incompatible even though its requested
access is read-only.

Every production create-once JSON file uses the retained create/write path.
The coordinator creates four retained bootstrap files before its first
`Assert-RetainedPathIdentities` call, so after the directory correction the
universal coordinator path still fails closed at
`RETAIN_SYNTHETIC_DESTINATION` before broker startup. Candidate 35 therefore
cannot complete the mandatory rehearsal path or produce `PASS_SYNTHETIC`.

## P2 — one declared freeze fingerprint is false

The Candidate 35 freeze table declares the contiguous parent-death cleanup
predicate as 196,418 UTF-8 bytes at SHA-256
`820DA8D75CFC03F676EFD814DD74A27500CB1A9BE72DC5EA41D763F797CA84E7`.
Exact reconstruction under the freeze's own contiguous-source convention is
196,418 bytes at SHA-256
`53B286586BD26FAB9515128A4436D658B9CD63166AE83EE8F195E24B2BD5CF48`.
The other eighteen declared static fingerprints reconcile. The freeze is
therefore internally false and cannot serve as exact review evidence.

## P3 — project-memory sequence has a duplicate item number

`docs/PROJECT_MEMORY.md` numbers both the Candidate 35 preservation item and
the following vendor-reply item as `19.`. The content and authority boundary
are otherwise intact, but the maintained handoff sequence requires correction.

## Reconciled positive static evidence

The following evidence does not offset the P1, P2, or P3:

- all nine file identities, the exact 1,175-byte manifest, eighteen of nineteen
  declared fingerprints, and the clean committed worktree reconciled;
- both preserved failure-evidence aggregates independently reconciled exactly:
  Candidate 33 v1 at 49 roots / 294 files / 596,618 bytes / 64,877 manifest
  bytes / SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`,
  and Candidate 34 v2 at 49 roots / 294 files / 622,248 bytes / 64,877 manifest
  bytes / SHA-256
  `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`;
- the production-shaped raw-stderr transport, corrected startup AST grammar,
  exact three-call UTF-8 inventory, 68-selector 15/53 split, and 38/76 command
  inventories reconciled; and
- Python AST parsing, Windows PowerShell parser-only inspection, locked Ruff
  lint/format checks, Git whitespace checks, and residue checks passed.

## Candidate 36 correction boundary

The user's subsequent exact instruction — "explicitly authorize recording this
rejection and a bounded Candidate 36 offline correction for all three
findings." — authorizes recording this rejection and only the bounded Tier 3
correction of the three findings above.

Candidate 36 may carry retained write-access state into `Revalidate()`, make
the second file identity open share-compatible with a retained create/write
handle while preserving restrictive ordinary-file opens and existing directory
and delete-sharing behavior, update matching static regressions in both exact
copies, correct the false fingerprint, repair the project-memory numbering,
repin affected identities and fingerprints, update governance, create a new
exact freeze, and create an evidence commit. Both failure-evidence aggregates,
all unrelated implementation behavior, security/no-egress controls, coverage
floors, no-omit policy, and authority boundaries must remain unchanged.

This continuation creates no test, gate, doctor, entry-path, harness,
coordinator, broker, child, rehearsal, acceptance, execution, or Tier 1
authority.

## Review method and limitations

The review was strictly static and read-only. No pytest test, project script,
security or quality gate, doctor command, entry path, behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption occurred.

Candidate 35 remains unexecuted, not accepted, and prohibited from execution.
