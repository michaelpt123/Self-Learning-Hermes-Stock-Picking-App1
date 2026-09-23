# IR-S1 Replacement Full Candidate 21 — Exact Static Freeze

**Freeze date:** `2026-09-23`
**Freeze preparation timestamp:** `2026-09-23T15:30:36-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 21 — Unexecuted Static Candidate`
**User direction:** `I explicitly authorize Candidate 21’s narrow offline regression correction, final-launch capture, post-build mutation rejection, UTF-16-unit calculation, non-BMP regression, repinning, and exact freeze.`
**Preparation type:** bounded Tier 2/3 offline regression correction plus static identity and source-contract reconciliation only
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact frozen candidate identities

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

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`1D05DF57444421FBC2013718188D4A88290E597C98DC4BAF371B9B5BE265290A`.

The freeze applies only to these exact bytes. Any change invalidates the freeze
and requires a new identity table, ordered-manifest digest, and fresh independent
exact-byte static review.

## Candidate 20 rejection preserved

Candidate 20 remains `REJECTED / ZERO_P1 / ONE_P2 / ZERO_P3 / UNEXECUTED /
NOT_ACCEPTED / MUST_NOT_BE_EXECUTED` at ordered-manifest SHA-256
`62AAA98143AF339D50655AC6E68328BD60265C1836F0B5A0F52CC2A8CAF451C6`.
Its exact final-launch regression-binding and UTF-16-unit finding remains governed
by
[`ir_s1_replacement_full_candidate_20_rejection.md`](ir_s1_replacement_full_candidate_20_rejection.md).
Candidate 20's exact freeze and rejection records were not edited, substituted,
accepted, executed, or represented as synthetic proof. Candidates 9, 10, 14, and
16 remain separately retired after failed exact attempts and must not be rerun.
Candidates 11 through 13, Candidate 15, and Candidates 17 through 20 remain
rejected and must never be executed.

## Candidate 21 final-launch regression correction

1. The existing test-only behavior harness remains a disposable
   `entry-contract-harness.ps1` file written with `utf-8-sig` encoding and LF
   newlines. Its Windows PowerShell 5.1-safe BOM and payload-free
   `powershell.exe -File <path>` transport are preserved.
2. The mandatory transport regression calls the actual
   `_run_entry_contract_harness` and `_run_windows_powershell_file` path with
   `subprocess.run` mocked. It therefore captures and reconciles the exact final
   positional tuple passed at the sole launch site without starting Windows
   PowerShell.
3. The captured tuple must exactly equal the intended bounded sequence:
   `powershell.exe`, `-NoLogo`, `-NoProfile`, `-NonInteractive`,
   `-ExecutionPolicy`, `Bypass`, `-File`, and the disposable harness path. The
   production validator payload remains absent from every process argument.
4. Static runner-shape binding permits only the reviewed initial `command`
   assignment. Every additional `Store` or `Del` rooted at `command` is rejected,
   `AugAssign` is expressly rejected, the length check remains between
   construction and launch, and the sole return-site call remains
   `subprocess.run(command)`.
5. `_windows_process_command_line_length` now converts the exact
   `subprocess.list2cmdline` result to strict UTF-16LE and counts code units plus
   the terminating NUL. This models Windows' 32,767-code-unit process-command-line
   limit rather than Python Unicode code points.
6. The same mandatory regression contains a non-BMP rocket-path counterfactual.
   It proves the legacy code-point count can remain within the Windows limit while
   the exact UTF-16-unit count exceeds it, and proves the exact helper rejects that
   command before the mocked process creation call.
7. The complete normalized 25,035-byte production
   `Test-IrS1EntryContracts` validator is repinned at SHA-256
   `DF51C1A1E16F715E8EBC3234FD3157ADE3F5E7D1A8C35E9B3E5C5FD9313BC6D1`.
   Its mandatory invocation still occurs once after canonical known answers and
   before clean-state validation.
8. Both exact-entry cases, all fourteen negative mutation classes, and the
   differently worded stale-predicate counterfactual remain bound. The focused
   selector inventory remains exactly 67 unique selectors: 14 synthetic and 53
   adversarial.
9. The coordinator and broker remain byte-identical to Candidate 20. Their
   production command inventories remain 37 and 76 respectively, with no
   production entry, lifecycle, cleanup, containment, or authority-boundary
   change.

No production entry-contract predicate, canonical serializer, known answer,
record contract, schema, scenario, production capacity maximum, containment rule,
cleanup rule, no-network boundary, no-host-policy boundary, or authority boundary
was weakened.

## Static-only freeze reconciliation

The bounded preparation established only static candidate facts:

- all nine byte counts and SHA-256 values reconcile to the table above;
- the ordered compact manifest reconstructs to exactly 1,174 bytes and the
  recorded SHA-256;
- the complete normalized validator is exactly 25,035 bytes at the recorded
  SHA-256;
- the two exact core production files remain byte-identical, while both static
  core-pin consumers use the Candidate 21 adversarial identity;
- the focused source inventory remains exactly 67 unique selectors, with 14
  synthetic and 53 adversarial selectors;
- the coordinator and broker command inventories remain 37 and 76;
- Candidate 21 labels, doctor/CLI assertions, selector names, validator/security
  fingerprints, and affected exact identities are advanced consistently; and
- Candidate 20's rejection and every earlier rejection or failed-attempt history
  remain preserved.

No pytest test, PowerShell project script, security or quality gate, doctor
command, entry path, contract behavior harness, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle was executed. Candidate 21 therefore has
no runtime result and no `PASS_SYNTHETIC` evidence.

## Review and execution boundary

Candidate 21 requires a fresh independent exact-byte static review at the highest
available model capability and effort. This freeze is not approval or execution
authorization. Even if review returns
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, a new explicit user acceptance of this
exact bundle is required before any Candidate 21 synthetic execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
