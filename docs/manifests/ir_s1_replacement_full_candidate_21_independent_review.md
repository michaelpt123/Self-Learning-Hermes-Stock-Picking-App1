# IR-S1 Replacement Full Candidate 21 — Independent Static Review

**Review date:** `2026-09-23`
**Independent-review completion:** `2026-09-23T21:19:01-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `773a033a874152882619bdb71d5aaca66bb11db9`
**Reviewed parent:** `25bc02c7284c421babbf1a14e00d9d3ffa56eeca`
**Reviewed tree:** `dcf03c53ff7c668e55c3264e40e4f14e54c3ad20`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `INDEPENDENTLY_APPROVED / PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact approved static-candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `A92E99B9030726F7B55ECA5045D09EA244DC5910396DEFF6DFC94C52CD339050` |
| `scripts/check.ps1` | 20,181 | `674F9C374BB7E856CDB90740782DD433C57F1E6A315F5EC4A4F92E44179E81E0` |
| `scripts/security_check.ps1` | 231,675 | `00833C8B01B150A52FF0F43C53825F8B433FD5CC1F9FC861F2680CF1CF499DD5` |
| `src/mrie/doctor.py` | 37,904 | `94058735DC34F93B0F9412C81B84C5AD5808DF955232E1C994CA8DB699720F3B` |
| `tests/test_cli.py` | 12,444 | `AAA0E2995010B4FEDACD97E6D82CE4DC4A43116965C5BD782565D6342CFC9243` |
| `tests/test_doctor.py` | 38,679 | `8170127CC65E797D57958D27692627A57C434BD57187B5CB2E544E27C3381C21` |
| `tests/test_ir_s1_synthetic_gate.py` | 70,975 | `0126115136CD9F452770890058CF67750D56E5226F8A37C2E88DCE6F5B11F11F` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. The exact-identity and security-contract tracks plus
the root independently reconstructed exactly 1,174 bytes at SHA-256
`1D05DF57444421FBC2013718188D4A88290E597C98DC4BAF371B9B5BE265290A`.
The commit, parent, tree, worktree bytes, freeze table, and all nine Git blobs
reconciled exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Any
candidate-byte change invalidates the approval and requires a new freeze and fresh
independent exact-byte static review.

## Candidate 20 finding closed

### Exact final-launch binding and post-build mutation rejection

The mandatory transport regression calls the actual `_run_entry_contract_harness`
and `_run_windows_powershell_file` chain with `subprocess.run` mocked. It captures
the exact positional tuple and complete keyword set at the sole process-creation
site without launching Windows PowerShell. The captured tuple is exactly the
reviewed eight-element `powershell.exe -File <harness>` command and contains no
validator payload.

The runner has the exact top-level shape `Assign`, `Assign`, `If`, `Return`.
Its one `command` binding is the direct result of
`_windows_powershell_file_command(script_path)`; its length check consumes that
same immutable tuple; and its sole launch is `subprocess.run(command)`. The
regression rejects every additional `Store` or `Del` rooted at `command`, direct
or rooted `AugAssign`, and attribute or subscript mutation. Those bindings cover
ordinary assignment, annotated assignment, named expression, destructuring,
deletion, and the exact Candidate 20 `command += payload` counterfactual.

### Windows UTF-16 command-line sizing

`_windows_process_command_line_length` applies `subprocess.list2cmdline` to the
exact tuple, encodes the result as strict UTF-16LE, divides the byte length by two
to obtain Windows code units, and adds one for the terminating NUL. The guard
rejects values greater than the 32,767-code-unit process-command-line limit before
the mocked process call.

The ordinary rocket-path case proves one non-BMP scalar contributes one extra
UTF-16 code unit while preserving the exact short `-File` command. The independent
counterfactual reconstructs a legacy code-point length of 16,531 and an exact
UTF-16-unit length of 32,931. The former model would accept the command; the exact
helper rejects it before process creation.

The disposable harness remains exactly UTF-8 BOM plus the expected LF-only
program bytes. The full validator remains absent from every process argument.

## Independent static evidence

The three fresh scoped review tracks and root audit collectively established:

1. All five Python candidate files parse. Locked Ruff lint and format checks pass
   without changing any file. Windows PowerShell 5.1 parser-only inspection finds
   zero errors in all four PowerShell candidate files.
2. The complete normalized `Test-IrS1EntryContracts` validator is exactly 25,035
   bytes at SHA-256
   `DF51C1A1E16F715E8EBC3234FD3157ADE3F5E7D1A8C35E9B3E5C5FD9313BC6D1`.
   Its sole mandatory invocation remains after canonical known answers and before
   clean-state validation. Strict UTF-8 initialization remains before canonical
   byte use under strict mode.
3. Both exact core-pin consumers match the coordinator, broker, and adversarial
   test byte counts and SHA-256 identities. The coordinator and broker are
   byte-identical to Candidate 20.
4. The focused inventory resolves to exactly 67 unique selectors: 14 synthetic
   and 53 adversarial. All functions and all 44 parametrized selector IDs resolve,
   with no focused skip, skip-if, or expected-failure marker.
5. Coordinator and broker command surfaces reconcile to 37 allowed/37 actual and
   76 allowed/76 actual names, with zero unresolved commands, zero allowlist
   differences, and no new forbidden host or network surface.
6. Candidate 20's freeze and rejection records remain byte-identical. No earlier
   candidate manifest changed. The append-only timeline preserves all 302,709
   parent bytes as an exact prefix and appends only Candidate 21's freeze history.
7. Candidate 21 is consistently recorded as frozen, unexecuted, not accepted,
   not executable, and without Tier 1 authority. No acceptance, execution,
   runtime approval, or `PASS_SYNTHETIC` claim exists.
8. The reviewed worktree was clean. `reports/ir-s1-boundary`,
   `.mrie-coverage-check.json`, and the literal `%SystemDrive%` preparation-residue
   path were absent. `git diff --check` passed.

All three independent tracks and the root returned the same verdict:
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`.

## Review-process note

Two initial root-only read-only audit commands stopped on defects in their
disposable review wrappers, not in Candidate 21. A PowerShell-sensitive
`commit^{tree}` spelling was corrected to a quoted format query, and the first
parser-only wrapper's output-format expression was corrected before the complete
four-file parser pass. Neither command executed project code, changed a file, or
produced candidate evidence. The corrected identity and parser checks passed.

## Limitations and execution boundary

This is exact-byte static approval only. No pytest test, project PowerShell script,
security or quality gate, doctor command, entry path, contract behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No runtime result or `PASS_SYNTHETIC` evidence exists.

Candidate 21 remains unexecuted, not accepted, and not executable. A new explicit
user acceptance of the exact nine-file bundle identified by the 1,174-byte
ordered manifest and its SHA-256 is required before any bounded Candidate 21
offline execution.

This review does not authorize or consume network/source access, DNS/socket/HTTP
activity, live raw/private access, `M:` access, dependency/environment changes,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store access, any
IR-R1 action, Checkpoint 3C, `IR-A1`, Phase 6+ work, or Tier 1 authority.
