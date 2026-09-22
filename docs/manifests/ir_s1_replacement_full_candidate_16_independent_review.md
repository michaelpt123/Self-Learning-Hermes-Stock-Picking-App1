# IR-S1 Replacement Full Candidate 16 — Independent Static Review

**Review date:** `2026-09-22`
**Independent-review completion:** `2026-09-22T14:26:03-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `71c8dc4c2eb82a169cfa4b2c8f3acf5bed5809eb`
**Reviewed parent:** `cc937405559f105970cd39a0701d59aa895c1218`
**Reviewed tree:** `4dd2184e128f1df9543189912d52e9373f0567fb`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `INDEPENDENTLY_APPROVED / PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO HELPER_TRANSPORT / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact approved static-candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,286 | `8D1821DC4D2CA98204A85DAA4A76BC679CC1282D971E52D8978CD62D90072164` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `6DEF222B4DD2CF3F9158D6183D7B85B84397B297C9FF2EF71EA0C4D08512C9C7` |
| `scripts/check.ps1` | 19,975 | `BFAC85BAFD67593AB9590DBBCA378A2C5F4BE284FA2FEC060B26BEE63A970226` |
| `scripts/security_check.ps1` | 226,066 | `C8CC9E8AA2488703BA9FD76289C406BDE9A3EA29D0839966CE7F99B4887829C6` |
| `src/mrie/doctor.py` | 37,563 | `31D2E29569FC5389C653E0FBFC810440B3D85C9E1D2977604EBA6FD2ADE6F709` |
| `tests/test_cli.py` | 12,444 | `A63D77502C04B7967AE629A725F8720113DD237810B8167584E9E3DE1550BA18` |
| `tests/test_doctor.py` | 38,334 | `2E03643B3EF53C4DC3300A857CF70CA3E3694F91E2E771E80907670E04A5E3B2` |
| `tests/test_ir_s1_synthetic_gate.py` | 48,971 | `15748498B1D644E583BC23E3C4392FF49C1AA53EDF274600594566B9AA649FC0` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and the root reconstructed
exactly 1,174 bytes at SHA-256
`2F1399A26DFFC795486C4CC44C4540B99F9F5AADDE9FE635A764ADF68AF7B47F`.
The commit, parent, tree, worktree bytes, manifest table, and all nine Git blobs
reconciled exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Any
candidate-byte change invalidates the approval and requires a new freeze and fresh
independent exact-byte static review.

## Candidate 15 findings closed

### Windows PowerShell 5.1 input surface

The unsupported `ProcessStartInfo.StandardInputEncoding` assignment is absent.
`scripts/security_check.ps1:84–85` creates a strict UTF-8, no-BOM encoder and
encodes the complete invocation program before child launch. Lines 105–111 write
that exact byte array through `StandardInput.BaseStream.Write(byte[], int, int)`,
flush the base stream, and close standard input to deliver EOF.

Windows PowerShell `5.1.26100.9444` parsed the exact script with zero errors.
Read-only type-surface reflection confirmed that `StandardInputEncoding` is absent,
while `Process.StandardInput`, `StreamWriter.BaseStream`, the exact three-argument
byte-write overload, `Flush`, `Close`, strict output/error encoding setters,
asynchronous readers, and process disposal surfaces exist. The governed host's
console input encoding is IBM437 with an empty preamble, so closing the untouched
StreamWriter cannot append an encoding preamble after the exact raw bytes.

### Explicit isolated-child UTF-8

The exact command line at `scripts/security_check.ps1:88` is
`-I -S -B -X utf8 -`. The explicit interpreter flag binds isolated-child standard
output and standard error to UTF-8 without relying on ignored `PYTHON*` environment
variables or the host locale. The project-local static interpreter contract is
Python 3.12.10. Parent-side standard output and error retain strict UTF-8 decoders,
so invalid child bytes fail closed.

### Production-equivalent regression

`tests/test_ir_s1_synthetic_gate.py:222–358` extracts the exact committed helper
and bootstrap. Both wrappers run under `$ErrorActionPreference = "Stop"` and
`Set-StrictMode -Version Latest`. The success case transports quote-heavy,
multiline Unicode source, requires child exit zero and empty child standard error,
and verifies exact Unicode JSON output. The failure case requires child exit 23,
empty child standard output, nonempty Unicode standard error, and propagates and
verifies exact outer exit code 23.

The exact four production helper bindings remain frozen for the tracked scanner,
network scanner, warehouse status, and doctor. Each caller consumes the helper's
explicit output, error, and exit-code fields; none depends on native-pipeline
capture or `$LASTEXITCODE` for these children.

## Independent static evidence

The three review tracks and root audit independently established:

1. Both output drains begin before the synchronous input write. Standard input is
   flushed and closed before `WaitForExit`; both asynchronous drain tasks are
   resolved afterward; `Process.Dispose()` remains unconditional in `finally`.
   No concrete exact-payload pipe-cycle deadlock, BOM defect, or child leak was
   found.
2. All five Python candidate files parsed. All four PowerShell candidate files
   parsed under Windows PowerShell 5.1. Locked Ruff lint and format checks passed
   without changing files.
3. The coordinator command surface reconciled to 37 allowed and 37 actual unique
   names; the broker reconciled to 76/76. Both had zero unresolved command ASTs and
   zero allowlist differences.
4. Both exact static core-pin consumers matched the coordinator, broker, and
   adversarial-test byte counts and SHA-256 identities.
5. The focused inventory reconciled to exactly 65 unique selectors: 12 synthetic
   and 53 adversarial, with exact parameter IDs and no focused skip, skip-if, or
   expected-failure path.
6. The four canonical known answers, 41 compact/expanded record contracts,
   timeout/command/job/terminal registries, 87-key terminal contract, and three
   logic-equivalent exclusive serializer branches retained their frozen identities
   and semantics.
7. Coordinator and broker bytes are unchanged from Candidate 15. The adversarial
   file changes only its candidate-labelled function name. Gate changes are exact
   selector-label updates. The 90% statement/branch thresholds, omission guards,
   security-pass ordering, schemas, scenarios, capacity bounds, containment rules,
   and lifecycle contracts were not weakened.
8. Candidate 9, Candidate 10, and Candidate 14 remain retired and must not be
   rerun. Candidates 11 through 13 and Candidate 15 remain rejected, unexecuted,
   not accepted, and prohibited from execution. No earlier failure was relabeled
   as a pass or synthetic proof.
9. The reviewed worktree was clean. `reports/ir-s1-boundary`,
   `.mrie-coverage-check.json`, and the literal `%SystemDrive%` preparation-residue
   path were absent. `git diff --check` passed.

All three independent tracks and the root returned the same verdict:
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

## Review-process note

Two initial root-only inline audit commands stopped on defects in the disposable
review commands, not in Candidate 16: the first used a Windows-native path spelling
as a dictionary key where a forward-slash key was expected; the second applied the
focused skip-marker assertion to all five Python files instead of the two focused
IR-S1 sources. Neither command imported or executed project code or changed a
file. The corrected, properly scoped static audit passed completely. These review-
tool defects are not candidate evidence and do not alter the verdict.

## Limitations and execution boundary

This is exact-byte static approval only. No pytest test, project PowerShell script,
security or quality gate, helper transport, doctor command, coordinator, broker,
fake backend, Candidate helper child, synthetic child, or rehearsal lifecycle ran. No runtime
result or `PASS_SYNTHETIC` evidence exists.

Candidate 16 remains unexecuted, not accepted, and not executable. A new explicit
user acceptance of this exact 1,174-byte ordered bundle and SHA-256 is required
before any bounded Candidate 16 offline execution.

This review does not authorize or consume network/source access, DNS/socket/HTTP
activity, live raw/private access, `M:` access, dependency/environment changes,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store access, any
IR-R1 action, Checkpoint 3C, `IR-A1`, Phase 6+ work, or Tier 1 authority.
