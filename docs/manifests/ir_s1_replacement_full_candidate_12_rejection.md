# IR-S1 Replacement Full Candidate 12 — Independent Rejection

**Review date:** `2026-09-22`
**Latest independent-review completion:** `2026-09-22T06:50:00-04:00`
**Root closing verification:** `2026-09-22T06:51:00-04:00`
**Governance recording date:** `2026-09-22`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed correction commit:** `9c282dd056eb7a170ca161b61a0afe40522778e9`
**Reviewed candidate commit:** `d9b4e3e0693bcf27db899ad408c4262d65762863`
**Candidate parent:** `5719f5975af9157fe373f762c964d3ccf6565f27`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and closing re-hash
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ONE_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_PROJECT_SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,151 | `B71E03129885A66CE2C91F81036D50A8326B5AE62361FF3D515A198E60C39110` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `0D9354BFFAC95B642B3DB0A06B1C4AB8961AE3A065382EEFC6C76D298B925CC2` |
| `scripts/check.ps1` | 19,760 | `BB8E9F84054D347EF7C067EB1FDCADEAC88929B0822B98818B178B4FC965C20B` |
| `scripts/security_check.ps1` | 222,280 | `55D844864DCD017801AC3AA68309D48FD5B37C23DFC83F563E0640DE63D488F6` |
| `src/mrie/doctor.py` | 37,305 | `15F7E3D36315934B1A673B36E1E56BA53E126DD3946B0EE015A44E2EF46718B8` |
| `tests/test_cli.py` | 12,444 | `FDE6647B23D712C07AEA58DBE6ADCF090C97419CB3C3209D5BEAD431DE586F87` |
| `tests/test_doctor.py` | 38,080 | `A17E25A35E0BAB0AE22F59DF293F034AF8B3B342AE0034377D7ED221B2F6606F` |
| `tests/test_ir_s1_synthetic_gate.py` | 41,915 | `0A95023B37528F4FFF1D305BF05AD711BC90BC07475B6337C0A694501E7F6E6B` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every exact-identity reconstruction returned 1,174 bytes
at SHA-256
`E3AA4D80C086963C4ADAE1607FEB4D90D17C4A69EA12180BEDE8A9757E7CF9E6`.
The later correction commit changed only `docs/CURRENT_PHASE.md`; all nine bundle
blobs and every prior rejection, acceptance, and execution record remained
byte-identical. The verdict applies only to these exact bytes.

## P1 — frozen entry-command inventory cannot pass the mandatory security gate

Candidate 12's exact coordinator and broker command inventories do not match the
allowlists frozen in `scripts/security_check.ps1`:

- coordinator allowlist: 36 names; parsed implementation: 37 names; actual-only
  `Get-FileSha256` and `Where-Object`; allowlist-only `ConvertTo-Json`;
- broker allowlist: 77 names; parsed implementation: 76 named commands;
  allowlist-only `ConvertTo-Json`; and
- broker line 4483 contains dynamic invocation `& $attempt.Action`, producing one
  `CommandAst` whose `GetCommandName()` is null.

`Test-IrS1EntryContracts` unconditionally rejects every unresolved command AST and
every allowlist difference at `scripts/security_check.ps1:291-297`. The exact gate
runs this security check first. It would reject the coordinator comparison before
reaching the broker; after that mismatch were corrected, the broker would
independently fail both unresolved-command and inventory-equality checks. The
mandatory complete gate is therefore statically impossible for Candidate 12 to
pass, before any coordinator, broker, or rehearsal lifecycle.

The Python inventory helper also projected `GetCommandName()` results through the
PowerShell pipeline before checking for null. A null result emits no pipeline
object, so the regression did not independently preserve the unresolved AST for
rejection. Candidate 13 must test the raw `CommandAst` collection before name
projection.

These are multiple manifestations of one frozen exact-entry contract reconciliation
failure and are counted once as P1.

## P3 — stale current-state authority heading

`docs/PROJECT_MEMORY.md` line 33 retained the present-tense heading “Candidate 12
is not authorized” under `## Current state`, immediately before the entry recording
Candidate 12's correction and freeze authorization. Later current-state and handoff
text made the intended limited authorization recoverable, and canonical authority
remained restrictive, so the defect did not expand authority. The unqualified
contradiction is P3 and must be made explicitly historical.

The two earlier `docs/CURRENT_PHASE.md` defects are closed by correction commit
`9c282dd056eb7a170ca161b61a0afe40522778e9`: Candidate 11's former freeze is
explicitly historical and superseded, and Candidate 12's freeze record is explicitly
included in the governing-documents section. That documentation-only correction
did not change the exact Candidate 12 bundle or grant execution authority.

## Reconciled positive evidence and limitations

This positive evidence does not offset or downgrade the findings:

- all three canonical serializer copies are byte-equivalent after whitespace
  normalization and use the corrected mutually exclusive escape control flow;
- strict UTF-8 initialization precedes canonical known-answer evaluation;
- all four canonical known answers reproduce their frozen lengths, bytes, and
  SHA-256 values;
- both exact core-pin consumers agree with the three live core identities;
- the focused inventory contains exactly 63 unique existing selectors;
- statement and branch coverage thresholds remain 90%, with no omission added;
- Python and PowerShell parsing passed;
- entry modes remain `REHEARSE_TOOL`, prohibited host/network surfaces are absent,
  and native imports remain `kernel32.dll` only; and
- the worktree was clean and `reports/ir-s1-boundary` plus
  `.mrie-coverage-check.json` were absent at review close.

The review was static and read-only. No pytest test, project PowerShell script,
security or quality gate, doctor command, candidate function, coordinator, broker,
fake backend, synthetic child, or rehearsal lifecycle ran. No `PASS_SYNTHETIC`
result or runtime evidence exists.

## Disposition and authority boundary

Candidate 12 is rejected, unexecuted, not accepted, and must never be executed.
Candidate 9 and Candidate 10 remain separately retired and must not be rerun.
Candidate 11 remains rejected and must never be executed.

Replacement Candidate 13 must reconcile both exact command allowlists, replace the
dynamic broker invocation with static dispatch, validate unresolved commands against
the raw AST collection, preserve every existing security and lifecycle contract,
update every affected byte-count/SHA-256 pin and candidate label, form a distinct
exact freeze, receive fresh independent exact-byte review, and receive new explicit
user acceptance before execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
