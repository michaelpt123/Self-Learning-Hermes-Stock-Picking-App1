# IR-S1 Replacement Full Candidate 11 — Independent Rejection

**Review date:** `2026-09-21`
**Latest independent-review completion:** `2026-09-21T18:12:00-04:00`
**Root closing verification:** `2026-09-21T18:12:49-04:00`
**Governance recording timestamp:** `2026-09-21T18:13:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `86e4e6036cddfbbda9fa7e50c8d28ab04c8586d1`
**Reviewed parent:** `32d82c748d11a57ded5ac01ac65276f17319c69e`
**Review type:** three fresh independent read-only exact-byte static review tracks plus root audit and closing re-hash
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_PROJECT_SCRIPT / NO TEST / NO GATE / NO DOCTOR / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,164 | `CB9AAE1208B24868E591208C4C6A1B8B6B2246CDBD1D35594B31BCAE37C7B0C9` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,059 | `4744086A1F824267B96526DB9FF5903C21CBE5BDA2A95DA5BA02AA5D4F2D1414` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,746 | `2D97BCD4515E38ED57F67389DEF742D375AFB3D3D7B6245738DB6C25EA414FB4` |
| `scripts/check.ps1` | 19,740 | `AECA2542461C5B8D43890D54D45681E4D001BB5A141F2E6D3B0C73E925AE4F37` |
| `scripts/security_check.ps1` | 222,280 | `02C520EDEAA232AA65A362E08209D29C386FDBA78DC8FB8793271FC691446D70` |
| `src/mrie/doctor.py` | 37,219 | `79077895D6CBA71B83DC068A9A3C90CE74E28AE8F868166640EE72D53BD8712F` |
| `tests/test_cli.py` | 12,444 | `F683691862919530F481986023E7161AC84A89A1417061D186D5CC7500535EDC` |
| `tests/test_doctor.py` | 38,015 | `DDB19BC0FB7DE93146B4836087FC126113FE70B4C3918446084C7963A34E4524` |
| `tests/test_ir_s1_synthetic_gate.py` | 41,430 | `F3991E707297C618A8A72660B90A7936A909C7988D43F4E290DA002D890FF7E3` |

The ordered compact JSON manifest is the array of these nine entries in displayed
order with keys `path`, `bytes`, and `sha256`, uppercase digests, and no
insignificant whitespace. Every review track and the root reconstructed exactly
1,174 bytes at SHA-256
`95D4F9299A746BC3AD335A1828FD198F1216F97D8B92C978336466502BF29E88`.
Opening and closing checks resolved the reviewed commit and parent above with a
clean worktree and absent residue paths. The verdict applies only to these bytes.

## P1 — canonical serializer correction is absent from both runtime copies

Candidate 11 corrects string escape control flow only in the security-gate copy at
`scripts/security_check.ps1:573–583`. The exact frozen coordinator retains
`switch ($unit)` with switch-local `continue` at
`scripts/invoke_ir_r1_offline_verification.ps1:303–310`, followed by the generic
second-append path at lines `312–316`. The exact frozen broker retains the same
defect at `scripts/ir_r1_no_egress_broker.ps1:243–250`, followed by lines
`252–256`.

Independent Windows PowerShell 5.1 probes confirmed that `continue` exits the
`switch`, then execution reaches the post-switch append path. One probe serialized
`C:\X` as the invalid JSON string bytes represented by hex
`22433A5C5C5C5822` (`"C:\\\X"`); `ConvertFrom-Json` rejected the result. This is
runtime-relevant: mandatory command descriptors contain full Windows paths and
environment values at coordinator lines `1069–1080`, are canonicalized at line
`2414`, and are published at lines `2449–2452`; the broker parses canonical records
at lines `842–856`.

Candidate 11's added regression reads only `SECURITY_SCRIPT` at
`tests/test_ir_s1_synthetic_gate.py:318–341`, so that new regression does not inspect
the coordinator or broker copies. The existing exact-contract test does inspect all
three: `tests/test_ir_s1_synthetic_gate.py:460–468` strips whitespace and requires
the coordinator and broker serializer blocks to equal the corrected security
serializer. Static reconstruction produced:

- security: 5,548 normalized characters, SHA-256
  `8BD8F85659BC4050C8EBB8E4E70AA904EA99549E3B8183E7D939BEAB1CD3E756`;
- coordinator: 5,481 normalized characters, SHA-256
  `2A9A7428C4E29D4F37478E00D382A9D73D2A0AFB27D25F900DDB05AC4BB6C069`;
- broker: the same 5,481 characters and SHA-256 as the coordinator.

The mandatory 63-test focused proof is therefore statically guaranteed to fail
before any rehearsal, while the two runtime entry paths retain the exact escaping
defect Candidate 11 claims to close. Candidate 11 cannot be accepted or executed.

Replacement Candidate 12 must apply one reviewed escape implementation to all three
serializer copies, make the source regression inspect every copy, preserve the
existing cross-copy equality assertion and all four unchanged known answers, update
every affected byte-count/SHA-256 pin and selector/status label, form a distinct
exact freeze, receive fresh independent exact-byte review, and receive new explicit
user acceptance before execution.

## Reconciled anchors and positive evidence

This positive evidence does not offset or downgrade the P1:

- Candidate 11's ordinal dictionary preserves decomposed `e` plus `U+0301` and
  precomposed `U+00E9` as distinct keys under Windows PowerShell 5.1;
- all four known-answer length, hex, and SHA-256 triples are internally consistent
  and unchanged;
- strict UTF-8 initialization precedes canonical-byte use;
- both exact core-pin consumers match the three live core identities;
- the focused inventory contains exactly 63 unique selectors in exact order: ten
  synthetic selectors and 53 adversarial selectors;
- Python and PowerShell AST parsing succeeded;
- Candidate 9 and Candidate 10 failure history and the Candidate 11
  unexecuted/not-accepted/not-executable boundary remain preserved;
- coverage thresholds remain 90%, no omission or skip/xfail mechanism was added,
  and no network, real-host-policy, protected-data, `M:`, or later-phase capability
  entered the candidate delta; and
- `reports/ir-s1-boundary` and `.mrie-coverage-check.json` remained absent.

## Independent review reconciliation

- exact-contract, pin, inventory, and canonical-semantics track:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`;
- lifecycle, security, and Windows PowerShell semantics track:
  `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`;
- governance, Python, coverage, and non-authorization track:
  `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`, with no additional finding; and
- root closing audit: `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`.

The two rejecting tracks and root independently found the same incomplete
three-copy correction. It is counted once. The governance track's scoped positive
result cannot offset a P1 in the runtime/security contract.

One governance-review helper initially used Windows backslash path keys and stopped
with a reviewer-only `KeyError`; a corrected read-only wrapper passed. The helper
did not import MRIE, execute candidate code, change files, or create residue. It is
not a candidate finding.

## Review method, limitations, and authority boundary

The review was read-only and static. No pytest test, project PowerShell script,
security or quality gate, doctor command, candidate function, coordinator, broker,
fake backend, synthetic child, or rehearsal lifecycle ran. No `PASS_SYNTHETIC`
result or synthetic evidence exists. Static positive evidence is not runtime proof.

Candidate 11 is rejected, not accepted, unexecuted, and must never be executed.
Candidate 9 and Candidate 10 remain separately retired and must not be rerun.
Candidate 12 correction is not authorized by this review and requires a new explicit
user direction.

No network/source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, live raw/private
access, `M:` access, dependency/environment change, IR-R1 action, Checkpoint 3C,
`IR-A1`, Phase 6+ action, or Tier 1 authority creation or consumption occurred.
