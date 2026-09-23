# IR-S1 Replacement Full Candidate 19 — Independent Rejection

**Review date:** `2026-09-23`
**Independent-review completion:** `2026-09-23T06:53:49-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `9e0103e66e214eefb381a1f3062ed7eb87dc3e67`
**Reviewed parent:** `746a5ae8eed77863e0dc5062a4b25eca3c05d16b`
**Reviewed tree:** `0d5b33975b0d4f440d3abbb812701fc89ebe8e82`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO PROJECT SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR OR BROKER REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 207,207 | `BD47B9E98B3F5BEE38AA57772313182752FBC09D7EEE098589DA52614B1DD83A` |
| `scripts/ir_r1_no_egress_broker.ps1` | 359,237 | `CA00A1BEF7657E23BDE90DF065DC53C277F840CBD7A4099DB180F0AEC914BF7D` |
| `tests/test_ir_s1_boundary_adversarial.py` | 199,535 | `5E39815F1A513BFB482C2A7D5DE3E4C76713581CAC01704A9398E9D0613999D8` |
| `scripts/check.ps1` | 20,081 | `FC7412E103334C037D3B8A826AA70BABDCB703EAEB09A0AD309CE6CCF8E99EFF` |
| `scripts/security_check.ps1` | 231,675 | `EF706FF53FB70174793170140C7CF2A94179F4CDDD7AC349D95164711E56CFD1` |
| `src/mrie/doctor.py` | 37,777 | `33FD5823693749076204D9C7D52FF3D4248A57C28258B0612302719DBFCCDC27` |
| `tests/test_cli.py` | 12,444 | `63110386179BB867A3A7C4C0C20246E34F8DC8781E29FA0E5D92810FB9E51182` |
| `tests/test_doctor.py` | 38,549 | `EF0E19FD57C384B21AB518767AE0B76CF7A625A32BB77CD680AABA2B1737E428` |
| `tests/test_ir_s1_synthetic_gate.py` | 59,359 | `9020B322751E9BEA2AF94D9F9ECD0DC26F18B78AD79E2EC3D05179651BB3B8DC` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every independent track and the root reconstructed
exactly 1,174 bytes at SHA-256
`0281E5FF858FA330016EC9D9E3501D1BE0DC04A15A937EB95B6B8000746B828F`.
The reviewed commit, parent, tree, worktree bytes, and all nine Git blobs
reconciled exactly. Every reviewed artifact retains ordinary Git mode `100644`.

The verdict applies only to this exact commit and these exact bytes. Candidate 19
must not be edited, substituted, accepted, or executed.

## P1 — the mandatory behavior harness exceeds the Windows process command-line limit

The new regression derives a behavior-only copy of the complete production
`Test-IrS1EntryContracts` function and passes it to
`_run_entry_contract_harness`. That helper interpolates the function into one
PowerShell program at `tests/test_ir_s1_synthetic_gate.py:226–242`.
`_run_windows_powershell_program` then UTF-16LE/Base64 encodes the entire program
and supplies it directly as the value of `powershell.exe -EncodedCommand` at
`tests/test_ir_s1_synthetic_gate.py:156–175`.

Independent reconstruction from the exact frozen bytes produced these lower
bounds:

- the exact production function is 25,035 characters/UTF-8 bytes at SHA-256
  `BA3B39F9F15B57D3587A453F35ED9F62B74784AB05B620576665481903E3A91B`;
- the behavior-only function after its one specified loop replacement is 25,014
  characters;
- that behavior function alone is 50,028 UTF-16LE bytes and therefore 66,704
  Base64 characters; and
- the Base64 argument alone exceeds Windows process creation's 32,767-character
  command-line maximum by at least 33,937 characters, before the wrapper,
  executable path, switches, quoting, and separators are counted.

The helper uses direct `subprocess.run`, supplies no response file or bounded
script-file transport, and explicitly sets standard input to `DEVNULL`. Windows
must therefore reject process creation before Windows PowerShell can start. The
exact-entry case at `tests/test_ir_s1_synthetic_gate.py:618–626` is the first
behavior-harness call; every negative case depends on the same transport.

`scripts/check.ps1` includes
`test_ir_s1_candidate19_security_contract_is_behaviorally_bound` in the mandatory
66-selector focused proof. The exact complete gate is therefore statically
guaranteed to stop in its focused pre-gate. It cannot obtain the claimed exact or
negative behavior proof and cannot reach a coordinator/broker rehearsal
lifecycle. This is P1 because the defect blocks the mandatory accepted entry path,
not merely an optional diagnostic or future-maintenance assertion.

## Required correction boundary

Any Candidate 20 proposal requires new explicit user direction and must remain an
offline correction. At minimum it must:

1. transport the generated behavior harness through a Windows-PowerShell-safe
   mechanism whose process arguments remain below the Windows command-line limit,
   such as bounded standard input or a bounded disposable script-file path;
2. add a regression that binds the actual launch path to that transport and
   demonstrates that no production-function-sized payload is placed in a process
   argument;
3. preserve the complete validator/script fingerprints, mandatory invocation and
   ordering, exact-entry acceptance specification, fourteen negative mutation
   classes, and differently worded stale-rejection counterfactual;
4. preserve Candidate 19's exact reviewed production semantics, unchanged 37/76
   command allowlists, capacity arithmetic, containment, cleanup, no-network, and
   no-host-policy boundaries;
5. update every affected byte-count and SHA-256 pin, advance labels, and form a
   distinct exact freeze; and
6. receive fresh independent exact-byte static review and later new explicit user
   acceptance before any execution.

This rejection does not authorize Candidate 20 correction or any execution.

## Reconciled positive evidence

The following positive static evidence does not offset the P1:

- the commit, parent, tree, nine Git blobs, worktree bytes, file modes, and ordered
  manifest identity reconciled exactly;
- Windows PowerShell 5.1 parsed all four PowerShell candidate files with zero
  errors;
- the exact validator fingerprint and the complete security-script fingerprint
  match their frozen values;
- the validator occurs once on the mandatory path after canonical known answers
  and before clean-state validation;
- both exact entries expose the reviewed ordered final `UnexpectedArguments`
  catch-all, sole `[Parameter(ValueFromRemainingArguments = $true)]`,
  `[object[]]`, `@()`, no aliases, no second catch-all surface, no `$args`, and the
  exact third-statement rejection guard;
- the coordinator inventory reconciles to 37 allowed and 37 actual commands and
  the broker inventory to 76 allowed and 76 actual commands, with zero unresolved
  or forbidden commands;
- every native import remains captured and names only `kernel32.dll`, while the
  frozen forbidden host, network, destination, live-data, and `M:` surfaces remain
  absent;
- strict UTF-8 initialization remains before canonical-byte use;
- read-only counterfactual inspection confirmed that removing the mandatory
  invocation, removing or changing validator branches, or inserting the specified
  differently worded stale predicate invalidates the structural predicate;
- all fourteen required mutation classes and expected rejection classes are
  represented coherently;
- the focused inventory contains exactly 66 unique selectors: 13 synthetic and 53
  adversarial, with all referenced base functions present;
- both core-pin consumers agree with all three exact core identities;
- Candidate 18's exact rejection and every earlier rejection or failed-attempt
  history remain preserved; and
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the literal
  `%SystemDrive%` preparation-residue path were absent at review close.

## Independent review reconciliation

- PowerShell, security-contract, and command-inventory track:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`;
- regression fidelity and exact-entry track:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`;
- identity, governance, and history track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`; and
- root exact-byte, mandatory-path, and transport audit:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`.

The security track, regression track, and root independently established the same
oversized command-line transport defect. It is counted once. The scoped identity
approval and all positive static evidence cannot offset the P1 against the
mandatory focused gate.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, entry path, contract behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No runtime result, `PASS_SYNTHETIC` result, or synthetic evidence exists. Static
PowerShell parser inspection and in-memory text, byte, hash, AST, command-inventory,
and command-length calculations did not invoke a candidate entry path.

Candidate 19 is rejected, not accepted, unexecuted, and must never be executed.
Candidates 9, 10, 14, and 16 remain separately retired and must not be rerun.
Candidates 11 through 13, Candidate 15, Candidate 17, Candidate 18, and Candidate
19 remain rejected and must never be executed.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or
consumption occurred.
