# IR-S1 Replacement Full Candidate 20 — Independent Rejection

**Review date:** `2026-09-23`
**Independent-review completion:** `2026-09-23T12:30:41-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `e466fca0e0ae71dfb042177349cf5629db75c2fd`
**Reviewed parent:** `1ebd528325a28d71a321875891f25ff7b72f8e23`
**Reviewed tree:** `15bfb2525ef311cf0f29e5033647e5dd138c42f5`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO PROJECT SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR OR BROKER REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `51A692C198FB7470FD96FF6525248B9E599F3D4A3EFB6A87CE085B36F5391AC3` |
| `scripts/check.ps1` | 20,181 | `1F19857C82E062779A21AB0A7DEB069B56DA35AD91F660C35897DB581C0A960D` |
| `scripts/security_check.ps1` | 231,675 | `D6355473781C0AFE089A3DD3928D90A384F3910F2FB1E918272136756413502B` |
| `src/mrie/doctor.py` | 37,844 | `9A452A4C4B9C390DB8D9DF642D73F7F448A4EFDB74A3FF33E94DD9526A92B101` |
| `tests/test_cli.py` | 12,444 | `E78531F3F5909184814BC166AFEDEB1E8C9EA09F0447883E6223198553B2A3A4` |
| `tests/test_doctor.py` | 38,614 | `CFDE75CE97288D5DD89B5BD1AB13378F35A2DB5D3BEE5ACE0E79C0CA2A20CDA6` |
| `tests/test_ir_s1_synthetic_gate.py` | 65,374 | `24E0E32C99EDFBDB33EF527B8485DBB14B352B385323E58C9EF7BD42B94D158C` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and the root reconstructed
exactly 1,174 bytes at SHA-256
`62AAA98143AF339D50655AC6E68328BD60265C1836F0B5A0F52CC2A8CAF451C6`.
The reviewed commit, parent, tree, worktree bytes, and all nine Git blobs
reconciled exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Candidate 20
must not be edited, substituted, accepted, or executed.

## P2 — the transport regression does not bind the final launched command

The exact production helper safely builds a `powershell.exe -File <script>`
tuple, checks its modeled command-line length, and passes that tuple to
`subprocess.run`. The mandatory transport regression at
`tests/test_ir_s1_synthetic_gate.py:653–749`, however, validates the pure builder
result separately and then uses Python AST assertions that require one
`command = _windows_powershell_file_command(script_path)` assignment and a later
`subprocess.run(command)` call. Its store scan recognizes `ast.Assign` only. It
does not recognize `ast.AugAssign`, bind the exact value present at the launch
site, or prohibit mutation between the length check and process creation.

A read-only counterfactual inserted the following statement immediately before
the existing `subprocess.run` call:

```python
command += (script_path.read_text(encoding="utf-8-sig"),)
```

Every current structural assertion still passes: the separately checked builder
still returns the exact `-File` tuple without payload; the one recognized
`ast.Assign` remains; the exact builder call remains; the launch remains
`subprocess.run(command)`; and all writer, runner, BOM, and harness-path bindings
remain. `ast.AugAssign` is simply outside the regression's mutation model. The
appended trailing value is a PowerShell script argument after `-File <script>`,
and the generated harness does not reject or inspect its automatic `$args`.
Under the representative reviewed path, the counterfactual command remains below
the 32,767-character process-command-line limit, so the production-sized payload
can be delivered while the mandatory transport regression still passes.

This is P2 rather than P1 because the exact frozen launcher contains no such
mutation: its current final launch tuple is safe, short, and payload-free. The
defect is that the required regression does not prove or preserve that property
against a direct, credible maintenance counterfactual.

The same regression contract also models the Windows command line with
`len(subprocess.list2cmdline(command)) + 1`. Python `len` counts Unicode code
points, while Windows' 32,767 limit is measured in UTF-16 code units including
the terminating NUL. Every exact Candidate 20 launch path is ASCII and has very
large headroom, so this precision gap creates no distinct current-path finding.
It is part of the same transport-bound regression defect and must be closed by
the correction.

## Required correction boundary

Any Candidate 21 proposal requires new explicit user direction and must remain an
offline correction. At minimum it must:

1. make the regression capture or otherwise reconcile the exact final argument
   tuple passed to `subprocess.run`, without invoking Windows PowerShell inside
   the transport unit test;
2. reject every post-build store or mutation, including `AugAssign`, and prove
   that the final launched tuple is exactly the intended bounded `-File` tuple;
3. calculate the Windows command-line size in UTF-16LE code units including the
   terminating NUL and add a non-BMP-path counterfactual;
4. preserve the current safe file transport, UTF-8 BOM plus LF write, complete
   validator/security fingerprints, mandatory invocation and ordering, both
   exact-entry cases, fourteen negative mutation classes, differently worded
   stale-predicate counterfactual, 67-selector inventory, and unchanged 37/76
   production command boundaries;
5. update every affected byte-count and SHA-256 pin, advance labels, and form a
   distinct exact freeze; and
6. receive fresh independent exact-byte static review and later new explicit
   user acceptance before any execution.

This rejection does not authorize Candidate 21 correction or any execution.

## Reconciled positive evidence

The following positive static evidence does not offset the P2:

- the commit, parent, tree, nine Git blobs, worktree bytes, file modes, and ordered
  manifest identity reconciled exactly;
- Windows PowerShell 5.1 parsed all four PowerShell candidate files with zero
  errors;
- locked Ruff lint and format checks passed for all five Python bundle files;
- the exact current helper uses `-File`, models the command-line length before
  launch, writes the disposable harness with a Windows PowerShell 5.1-safe UTF-8
  BOM and LF newlines, and passes its checked command tuple directly to
  `subprocess.run` without any intervening mutation;
- the former behavior function alone produces 66,704 Base64 characters through
  the rejected `-EncodedCommand` transport, while the exact current file command
  is short and does not contain the production validator payload;
- the normalized 25,035-byte validator remains pinned at SHA-256
  `BB36892836A22B004B37A849FE8CCC3DE5410689C9CA4E24B0DECC9DE742692D`;
- the validator occurs once on the mandatory path after canonical known answers
  and before clean-state validation;
- both exact entries expose the reviewed ordered final `UnexpectedArguments`
  catch-all, sole `[Parameter(ValueFromRemainingArguments = $true)]`,
  `[object[]]`, `@()`, no aliases, no second catch-all surface, no `$args`, and the
  exact rejection guard;
- all fourteen negative mutation classes are represented coherently:
  `parameter_count`, `parameter_order`, `attribute_count`, `type_count`,
  `remaining_arguments_false`, `default_nonempty`, `alias`, `second_catch_all`,
  `automatic_args_case_variant`, `guard_position`, `guard_condition`,
  `guard_else`, `guard_body_count`, and `guard_throw_type`;
- the differently worded stale-predicate counterfactual remains present and
  correctly rejected;
- the focused inventory contains exactly 67 unique selectors: 14 synthetic and
  53 adversarial, with every referenced base function present;
- the coordinator inventory reconciles to 37 allowed and 37 actual commands and
  the broker inventory to 76 allowed and 76 actual commands, with zero unresolved
  or forbidden commands;
- every native import remains captured and names only `kernel32.dll`, while the
  frozen forbidden host, network, destination, live-data, and `M:` surfaces remain
  absent;
- both core-pin consumers agree with all three exact core identities;
- Candidate 19's exact rejection and every earlier rejection or failed-attempt
  history remain preserved; and
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the literal
  `%SystemDrive%` preparation-residue path were absent at review close.

## Independent review reconciliation

- transport, PowerShell, and security-contract track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`;
- regression fidelity and final-launch binding track:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`;
- exact identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; and
- root exact-byte, regression-counterfactual, and severity audit:
  `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3`.

The regression track and root independently established the same final-command
binding defect. It is counted once. The scoped approvals and all positive static
evidence cannot offset the P2 against the mandatory correction contract.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, entry path, contract behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No runtime result, `PASS_SYNTHETIC` result, or synthetic evidence exists. Static
PowerShell parser inspection and in-memory text, byte, hash, Python AST,
command-inventory, and command-length calculations did not invoke a candidate
entry path.

The exact ASCII launch paths mean the UTF-16 code-unit precision gap is not a
current execution danger. The disposable pytest path can remain briefly after a
test interruption under the existing project-local test convention; no live or
private data is involved. These are recorded limitations, not additional
findings.

Candidate 20 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, and 16 remain separately retired and must not be rerun.
Candidates 11 through 13, Candidate 15, and Candidates 17 through 20 remain
rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
