# IR-S1 Replacement Full Candidate 8 — Independent Rejection

**Review timestamp:** `2026-09-14T20:51:00-04:00`
**Governance recording timestamp:** `2026-09-14T20:53:01-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 8 — Unexecuted Static Candidate`
**Review type:** fresh, independent, read-only, exact-byte static review
**Verdict:** `REJECT / FIVE_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,192 | `195281B93AB3365FC24736FA72378628CB06BA3C27DE1630307DFC9652CFEF39` |
| `scripts/ir_r1_no_egress_broker.ps1` | 357,141 | `9D0A9045919E0C4E5C7D4C9E93672AD79EE40531801DABB33F687837AD8E364F` |
| `tests/test_ir_s1_boundary_adversarial.py` | 193,202 | `10A05A12ED1B5C3DE7B57B5791086267E6617B31D92ADF973D8FA9AA96D8DF2F` |
| `scripts/check.ps1` | 19,513 | `388454FAC189F3A9FB4E5E374D929885F92CD06B675A1F9FC24FA37F8B33DFB6` |
| `scripts/security_check.ps1` | 221,497 | `E62F77DBEEE1C06A2B3DCBB86FECE9873F9CE26285145A5083C821B73F31934E` |
| `src/mrie/doctor.py` | 37,023 | `AA4766F6E20D43610B682530653BB4D63D13F31CAC8763BEF69216002E2F2ADA` |
| `tests/test_cli.py` | 12,416 | `282E5021C3C17402C0667A72A76FAF043A912A3F48448BEAC31DD40BC2F0D14D` |
| `tests/test_doctor.py` | 37,951 | `05BE3734763B5323EBBC2E36476882A10900EBB0E0EB437DD375BA1AB438E9CA` |
| `tests/test_ir_s1_synthetic_gate.py` | 38,183 | `17A4D7F6F3F57C774D9EC0124F8345F95280C17960F732C920FAE3703CB2187B` |

Before any governance edit, all nine live project-local files were independently
re-hashed and their byte lengths were checked against the reviewed identities above;
all nine matched exactly. The verdict applies only to these exact identities.

This is the eighth full nine-file replacement candidate. It does not merge,
replace, or relabel any earlier rejected artifact. The original Candidate 7
rejection and its supplemental review remain separate and unchanged.

## P1 — child-before-start contradicts the fresh-permit lifecycle

For `child_before_start`, the broker follows its normal lifecycle and computes a
fresh permit at `scripts/ir_r1_no_egress_broker.ps1:6265`–`6288`,
`6351`–`6364`, `7129`–`7133`, and `7276`–`7305`. The coordinator at
`scripts/invoke_ir_r1_offline_verification.ps1:3649`–`3664`, security gate at
`scripts/security_check.ps1:2692`–`2707`, and Python harness at
`tests/test_ir_s1_boundary_adversarial.py:3464`–`3478` instead require permit
disposition `NOT_APPLICABLE`. The same governed scenario therefore has mutually
exclusive producer and consumer contracts.

Replacement Candidate 9 must remove `child_before_start` from the no-context set,
recompute and validate its fresh permit, and reconcile the exact permit disposition,
descriptor, deadline, child identity, transition, and terminal bindings across every
producer and consumer.

## P1 — fast capacity is still omitted from the two-lease helper

The broker's fast-capacity path executes two commands at
`scripts/ir_r1_no_egress_broker.ps1:6351`–`6364`. The Python lease helper at
`tests/test_ir_s1_boundary_adversarial.py:2991`–`3016` expects two leases only for
`success` and `replayed_lease`; its caller at lines `3690`–`3707` therefore rejects
the valid fast-capacity lifecycle.

Replacement Candidate 9 must include fast capacity in the finite two-command set and
validate both leases with exact ordinal, predecessor, command descriptor, deadline,
permit chain, child PID/start identity, and transition bindings.

## P1 — registered parameter scenarios fall into a rejecting catch-all

The parameterized registry at
`tests/test_ir_s1_boundary_adversarial.py:194`–`203` includes descriptor mutation,
child replay, and nonconvergence scenarios. The catch-all at lines `4050`–`4076`
treats their governed artifact as unexpected, even though the broker creates it only
for the exact scenario at `scripts/ir_r1_no_egress_broker.ps1:7311`–`7319`. The
test's own cleanup mapping at lines `3979`–`3982` anticipates those exact artifacts,
contradicting the catch-all.

Replacement Candidate 9 must add explicit finite semantic branches for each
registered scenario, validate its exact evidence and cleanup disposition, and reject
the artifact everywhere else. The scenario registry, broker injection, cleanup
mapping, security gate, and focused tests must share one contract.

## P1 — mandatory gate cannot literal-evaluate frozenset assignments

The adversarial harness defines registries through `frozenset(...)` calls at
`tests/test_ir_s1_boundary_adversarial.py:103`–`128`. The synthetic gate at
`tests/test_ir_s1_synthetic_gate.py:440`–`447` and `484`–`504` passes those `Call`
nodes to `ast.literal_eval`, which rejects them. The mandatory gate therefore fails
before it can reconcile the registries.

Replacement Candidate 9 must evaluate the underlying literal registry tuples and
separately verify the exact `frozenset(tuple_name)` call structure, or use literal
sets throughout. It must not execute arbitrary AST nodes or weaken structural
validation.

## P1 — determinism projection retains timing-derived cadence observations

The determinism projection at
`tests/test_ir_s1_boundary_adversarial.py:4170`–`4215` retains cadence sample values
derived from live scheduling. The success child timing is configured at
`scripts/invoke_ir_r1_offline_verification.ps1:2392`–`2396`; cadence admission,
ticks, and sample/batch state arise at
`scripts/ir_r1_no_egress_broker.ps1:4503`–`4508`, `4668`–`4679`,
`4752`–`4766`, `4772`–`4804`, and `4869`–`4871`. Those observations can validly
differ between otherwise equivalent runs, so the asserted whole-projection equality
is not a deterministic contract.

Replacement Candidate 9 must validate timing-derived observations independently per
run and exclude them from the cross-run invariant projection, or replace the target
with a truly deterministic governed clock/schedule. Run-bound differences must still
be validated for internal consistency, bounds, provenance, and chain integrity.

## Reconciled anchors and positive evidence

The reviewer reconciled the following exact anchors. This positive evidence does not
offset or downgrade any P1 and cannot convert Candidate 8 into an executable or
accepted candidate.

| Anchor | Count | Canonical bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Record-contract tuple | 41 | 5,076 | `ED8114A7A43AD5A7DF731A032BB16A374BBA5B86C7CBE219F41F7F4A3762C082` |
| Expanded record-contract manifest | 41 contracts | 10,848 | `2C42DC06254BF21E7F2B2DD4AA585BFC0E8E27BB371C7B433345FD8052E6D183` |
| Timeout-scenario registry | 9 | 276 | `28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052` |
| Job-reconciliation receipt fields | 18 | 514 | `7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498` |
| Command-timeout fields | 32 | 885 | `71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B` |
| Terminal fields | 87 | 2,556 | `3258998EC10C9B0EF5765D1ABF29D0D2BCBB1D4E11593E528EF919FFB4CF83E0` |

The focused inventory reconciled to 61 cases: 8 dedicated cases plus 53
parameterized cases. The independent canonical known-answer tests matched their
frozen expected bytes and digests.

## Review method and limitations

The reviewer performed a full read-only exact-byte static review and independently
re-hashed all nine identities at opening and closing; the hashes were unchanged. No
source or governance file was edited by the reviewer. No project code, test, script,
gate, doctor, `.venv`, or synthetic lifecycle was executed. Static inspection cannot
provide runtime proof. No P2 or P3 finding was reported.

The existing `Add-Type` / `csc` execution-review trust-base limitation remains
documented and was not recounted as a finding.

## Execution and authority boundary

Candidate 8 is rejected, not accepted, and must never be executed. It cannot support
Tier 1 authorization, IR-R1 freeze preparation, or any live action. Replacement Full
Candidate 9 may proceed only as project-local offline design and implementation
inside the active `OFFLINE_IMPLEMENTATION_ONLY / NO_TIER_1_AUTHORITY` checkpoint.
It requires a new exact freeze and fresh independent exact-byte static review before
any synthetic execution.

No network or source access, elevation, UAC, real firewall/filter/BFE/service/profile
or policy-store query or mutation, other host-policy action, live raw/private access,
or `M:` access occurred. No IR-R1 authority artifact, second vintage, or Tier 1
authority was created or consumed. Live retrieval, egress, environment repair,
Checkpoint 3C, `IR-A1`, and Phases 6–11 remain unauthorized. This rejection cannot
be converted into approval.
