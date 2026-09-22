# IR-S1 Replacement Full Candidate 15 — Independent Rejection

**Review date:** `2026-09-22`
**Governance recording date:** `2026-09-22`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed candidate commit:** `0e23a332ec974e71b05b22d8cbe62ce56952c680`
**Candidate parent:** `927888f7b272368a033e5946adbb42ec26855568`
**Candidate tree:** `530e276f440fb58d73ff5777f6523785d8f9db47`
**Review type:** fresh independent read-only exact-byte static review tracks plus root audit and reconciliation
**Verdict:** `REJECT / TWO_P1 / ONE_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_PROJECT_SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,256 | `7C7F8FD83AFC90627F73335CA46689C77180650B91381BCB7E910EEEDD0834DC` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,286 | `8D1821DC4D2CA98204A85DAA4A76BC679CC1282D971E52D8978CD62D90072164` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `9FE204EA5CD5670768B36B28F4925A8A639F5D0BA6ED3FE1299EABFC9F24552B` |
| `scripts/check.ps1` | 19,975 | `3F183B3824A99A994DC6D214426050B7A66311A7B1A4A1F79E517F5E742EC488` |
| `scripts/security_check.ps1` | 225,912 | `88C898482492DB5179CB238D44114CC9E30F875B94D9EB7E0BC76696EBE1CD00` |
| `src/mrie/doctor.py` | 37,496 | `6787F2620CFA616FA326A4816F61513B7405EE32B8D20925C94283C1913FBEB3` |
| `tests/test_cli.py` | 12,444 | `8A83714C2B8C77C2025D8F97315C8B9041EF7A4E4534A618589C0BE98B6C4246` |
| `tests/test_doctor.py` | 38,269 | `F34A20345E73FDE9D8F74EB6B2F730B436B4CC55AFE26BEC6E1A9425F750D573` |
| `tests/test_ir_s1_synthetic_gate.py` | 46,882 | `0698979D81D5CF8703083F8C7713F8CDA56DC64E952EB7D71369C7094EFFB325` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Independent reconstruction returned exactly 1,174 bytes
at SHA-256
`04A03FD23F49E71567307593780C50D5C353FFCDF1F28C20C24C29A47E601F67`.
The reviewed commit, parent, tree, worktree blobs, and all nine identities
reconciled exactly. The verdict applies only to these exact bytes.

## P1 — production Windows PowerShell fails before child launch

`scripts/security_check.ps1:9` runs with `$ErrorActionPreference = "Stop"` and the
new helper assigns `ProcessStartInfo.StandardInputEncoding` at line 93 before
calling `Process.Start()`. Windows PowerShell 5.1 runs on .NET Framework, whose
`ProcessStartInfo` surface does not provide `StandardInputEncoding`. Under the
frozen production stop semantics, that property assignment is terminating and the
first embedded-Python invocation fails before child launch.

A bounded read-only type-surface probe independently confirmed the governed host
is Windows PowerShell `5.1.26100.9444`, with `StandardInputEncoding` absent while
`StandardOutputEncoding` and `StandardErrorEncoding` are present.

The mandatory transport regression extracts only the helper and bootstrap; it
does not reproduce the production `$ErrorActionPreference = "Stop"` or strict-mode
prologue. Under the regression's default continuation behavior, the missing-property
assignment can emit an error and execution can continue to a successful child
result. The preparation probe and frozen regression therefore cannot establish
that the production security entry point reaches `Process.Start()`. Candidate 15
cannot complete its first mandatory security pass.

## P1 — isolated child output encoding is not bound to UTF-8

The helper launches Python with `-I -S -B -` at `scripts/security_check.ps1:87`
and configures the parent readers with strict UTF-8 decoders at lines 94–95.
`scripts/check.ps1:117` sets `PYTHONUTF8=1`, but Python isolated mode ignores
`PYTHON*` environment variables; the command line does not add `-X utf8`.
`ProcessStartInfo.StandardOutputEncoding` and
`StandardErrorEncoding` configure parent-side decoding and do not force the child
stdio encoding.

The transported doctor command serializes `CURRENT_CHECKPOINT`, which contains
the non-ASCII em dash `U+2014`, with `ensure_ascii=False`. On a Windows redirected-
stdio locale that is not UTF-8, the child can therefore emit locale-code-page bytes
while the parent requires strict UTF-8, causing output collection to fail before
doctor JSON can be parsed. The frozen regression emits ASCII-only JSON and cannot
detect the mismatch. The frozen candidate neither binds nor verifies the host code
page, so it does not provide a deterministic lossless output contract.

A bounded read-only isolated-interpreter encoding probe on the governed host
reported `locale=cp1252`, `stdout=cp1252`, `stderr=cp1252`, and `utf8_mode=0`.
Thus the exact host supplies the incompatible child-side encoding identified by
the source audit.

## P2 — the transport regression does not prove the production contract

In addition to omitting production stop and strict semantics in the extracted
wrapper at `tests/test_ir_s1_synthetic_gate.py:269–280`, the mandatory regression
does not assert that standard error is empty and does not exercise a nonzero child
result to prove exact exit-code propagation. Its only executed assertion at line
301 checks a successful return code. Its success case can
therefore pass despite a PowerShell property-assignment error on stderr, and its
nonzero branch exists only as unexercised source. The ASCII-only output gap is
supporting evidence for the second P1 and is not counted as another finding.

A replacement regression must execute the exact production-compatible helper
under the same stop and strict semantics, require empty stderr on success, exercise
and verify nonzero exit propagation, and transport non-ASCII stdout and stderr
under an explicit child UTF-8 mode.

## Reconciled positive evidence and limitations

This positive evidence does not offset or downgrade the findings:

- all nine reviewed identities, commit blobs, and the ordered manifest reconciled
  exactly;
- both exact core-pin consumers agree with the three live core identities;
- the focused inventory contains exactly 65 unique existing selectors: 12
  synthetic selectors and 53 adversarial selectors with exact parameter IDs;
- coordinator and broker command inventories reconcile at 37/37 and 76/76, with
  zero unresolved commands or differences;
- Python and PowerShell AST parsing succeeded;
- bounded read-only Windows PowerShell type-surface and isolated-interpreter
  encoding probes corroborated both blockers without invoking Candidate 15;
- Candidates 9, 10, and 14 remain retired, Candidates 11 through 13 remain
  rejected, and no prior outcome was relabeled;
- `reports/ir-s1-boundary`, `.mrie-coverage-check.json`, and the temporary literal
  `%SystemDrive%` preparation residue were absent at review close; and
- the worktree was clean at the reviewed commit and no frozen bundle byte changed.

The candidate review was static and read-only; the two compatibility probes did
not import or execute project code. No pytest test, project PowerShell script,
security or quality gate, doctor command, coordinator, broker, fake backend,
synthetic child, or rehearsal lifecycle ran. No runtime result, `PASS_SYNTHETIC`
result, or synthetic evidence exists. Static positive evidence is not runtime proof.

## Disposition and authority boundary

Candidate 15 is rejected, unexecuted, not accepted, and must never be executed.
Candidates 9, 10, and 14 remain separately retired and must not be rerun.
Candidates 11 through 13 remain rejected and must never be executed.

Candidate 16 correction is not authorized by this review and requires a new
explicit user direction. Any future correction must use a Windows PowerShell
5.1-compatible redirected-process surface, force isolated-child UTF-8 explicitly,
add production-equivalent stop/strict, empty-stderr, nonzero-exit, and non-ASCII
transport regressions, preserve all existing security and lifecycle contracts,
update every affected byte-count/SHA-256 pin and candidate label, form a distinct
exact freeze, receive fresh independent exact-byte review, and receive new explicit
user acceptance before execution.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live
raw/private access, `M:` access, dependency/environment change, IR-R1 action,
Checkpoint 3C, `IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption
occurred.
