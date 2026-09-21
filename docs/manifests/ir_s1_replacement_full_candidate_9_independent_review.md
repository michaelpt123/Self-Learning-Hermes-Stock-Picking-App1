# IR-S1 Replacement Full Candidate 9 — Independent Static Review

**Review date:** `2026-09-20`
**Latest independent-review completion:** `2026-09-20T20:29:00-04:00`
**Root closing verification:** `2026-09-20T20:37:00-04:00`
**Governance recording timestamp:** `2026-09-20T20:40:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Candidate label:** `IR-S1 Replacement Full Candidate 9 — Unexecuted Static Candidate`
**Review type:** three fresh, independent, read-only, exact-byte static review tracks plus root closing re-hash
**Verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `INDEPENDENTLY_APPROVED / PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED / STATIC_ONLY`
**Execution status:** `NO_SCRIPT_OR_TEST_EXECUTION / NO_GATE_OR_DOCTOR_EXECUTION / NO_SYNTHETIC_EVIDENCE`
**Authority status:** `NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact approved static-candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 206,162 | `07E721580A9FC6F7CF625E4755CD9878D89351FF96693C7C10C56AFA63279DC2` |
| `scripts/ir_r1_no_egress_broker.ps1` | 358,057 | `3AC45983C629DC50BDE0CA98EE7CF92EF78C70DE96FAD899D2606C1C4123A45C` |
| `tests/test_ir_s1_boundary_adversarial.py` | 198,947 | `68014178C624267796627ECBDC37C2A3805D750F2509C50C0848A699C9F2DDA8` |
| `scripts/check.ps1` | 19,513 | `C36376CD2876B8DDFF50E9A34E0151D2F689EAD4A728E8E6888FD4296FFA5494` |
| `scripts/security_check.ps1` | 222,011 | `8D0E83CDB71E23BE63C6868CD7CDCA2BF3837B7B155F74E713F3DF4642C942CD` |
| `src/mrie/doctor.py` | 37,023 | `9243ADF785A920FCC24CAA12BA0EFF13A4560C9277852AFDEB4367AA5A24ABA5` |
| `tests/test_cli.py` | 12,416 | `09D5F6B2D560AE03C1ACC3FDEA58236D19C6755709174BEAF50CB7AF5E4493CD` |
| `tests/test_doctor.py` | 37,951 | `152358F3E5D5E7A663E828EDD2167EE83F5455C57E3D1E26BB2B6F3D52B6539E` |
| `tests/test_ir_s1_synthetic_gate.py` | 39,388 | `A6696D326C5FA3F56B573D845B99F2C12FEFDFF1BAE919988374039F5FE62D4C` |

The ordered compact JSON manifest is an array of the nine table entries in the
displayed order, using keys `path`, `bytes`, and `sha256`, with uppercase digests
and no insignificant whitespace. It is exactly 1,174 bytes and has SHA-256
`7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`.

All three independent reviewers re-hashed every artifact at opening and closing.
The root then independently re-hashed the same nine files and reconstructed the
ordered manifest. Every identity matched. The verdict applies only to these exact
bytes. Any change invalidates this review and requires a new exact freeze and fresh
independent review.

Earlier working freezes carrying the Candidate 9 label are superseded and retired;
they are not the reviewed candidate and may not be substituted for these bytes.
Candidate 8 and every earlier rejected candidate remain separately rejected and
unchanged.

## Candidate 8 P1 corrections verified closed

The reviewers independently confirmed that Candidate 9 closes all five Candidate 8
P1 findings:

1. `child_before_start` is no longer treated as a no-context permit case. Its fresh
   permit disposition, descriptor, deadline, retained child identity, transition,
   and terminal bindings are recomputed and validated consistently.
2. The fast-capacity path is included in the finite two-command/two-lease set, with
   both leases validated against ordinal, predecessor, descriptor, deadline, permit,
   child identity, and transition bindings.
3. Descriptor mutation, retained-child replay, and nonconvergence have explicit,
   finite semantic branches that validate their exact evidence and cleanup
   disposition; they no longer fall into the unexpected-artifact catch-all.
4. The mandatory synthetic gate validates literal registry tuples and separately
   proves the exact `frozenset(tuple_name)` AST structure without executing arbitrary
   AST nodes.
5. Timing-derived cadence observations are validated within each run but excluded
   from the cross-run invariant projection. The terminal permit-gate sequence is
   correctly classified as timing-derived as well.

## Additional pre-freeze corrections verified closed

The first review pass over an earlier Candidate 9 working freeze found stale
Candidate 8 identity pins, missing exact-handle active-liveness validation, and stale
Candidate 8/status labels. That working freeze was invalidated before this exact
candidate was formed. The fresh review of the exact identities above verified:

- security and synthetic-gate pins exactly match the live coordinator, broker, and
  adversarial-test identities;
- no Candidate 8 label, hash, selector, or test name remains in the nine-file bundle;
- retained child identity and active liveness are separate invariants;
- a zero-time exact-handle liveness check is enforced at all four suspended-child
  boundaries: bound-child construction, retained-command binding, pending
  next-command binding before deadline issuance, and the pre-start binding gate;
- post-exit completion and terminal-permit paths intentionally use identity-only
  revalidation, so a correctly exited retained child is not misclassified as an
  active-liveness failure; and
- the adversarial replay proof requires the second command's deadline, lease, and
  running record to remain absent after a retained-child replay is detected.

## Reconciled anchors and inventories

| Anchor | Count | Canonical bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Record-contract tuple | 41 | 5,076 | `ED8114A7A43AD5A7DF731A032BB16A374BBA5B86C7CBE219F41F7F4A3762C082` |
| Expanded record-contract manifest | 41 contracts | 10,848 | `2C42DC06254BF21E7F2B2DD4AA585BFC0E8E27BB371C7B433345FD8052E6D183` |
| Timeout-scenario registry | 9 | 276 | `28D90DA8ED9D46B5F7C371859877D7332430166B9432732927480D327334D052` |
| Job-reconciliation receipt fields | 18 | 514 | `7833057F3D09AFCE24B526F7C98A222E2480DE1D7FB4F8E5C32CDF4C735C8498` |
| Command-timeout fields | 32 | 885 | `71067DDD2A355E98E96B37BC8C771F1A5A3B45B21B3ABBC86F02366A9CCD7D4B` |
| Terminal fields | 87 | 2,556 | `3258998EC10C9B0EF5765D1ABF29D0D2BCBB1D4E11593E528EF919FFB4CF83E0` |

The coordinator, broker, and test scenario inventories reconcile at 46 governed
scenarios. The focused mandatory gate contains exactly 61 unique selectors: 8
dedicated synthetic cases and 53 adversarial cases. The timing partition contains 9
identity-bound fields, 13 timing-derived fields, and 65 cross-run-invariant fields.
Canonical known-answer encodings and their frozen expected lengths and hashes match.

As supplemental governance scope, all reviewers read the pre-recording
`docs/CURRENT_PHASE.md` identity at 87,695 bytes and SHA-256
`D5F10E7A8692DD4E98BCA9851B59E393C0E413579CDA21E8122F1194DE77EBA3`.
This file necessarily changes when the approved review outcome is recorded; it is
not one of the nine candidate artifacts and is not included in the bundle digest.

## Independent review tracks

The three fresh review tracks were intentionally overlapping:

- a P1-closure and regression review covering both newly corrected areas and all
  five Candidate 8 findings;
- a gate, schema, inventory, canonicalization, and exact-evidence review; and
- a security, child/job lifecycle, lease, deadline, containment, reconciliation,
  terminal-publication, and stale-value review.

All three returned `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. Each reported unchanged
opening and closing identities. The root closing verification independently matched
the same bytes and ordered bundle digest.

## Method and limitations

This was a static exact-byte review only. No project code, PowerShell script, Python
test, quality/security gate, doctor command, `.venv`, compiler path, or synthetic
lifecycle was executed. Static review cannot prove runtime behavior. The existing
`Add-Type` / `csc` execution-review trust-base limitation remains documented and was
not recounted as a finding.

No network or source access, DNS/socket/HTTP activity, elevation, UAC, real
firewall/filter/BFE/service/profile/policy-store query or mutation, host-security
mutation, live raw/private access, `M:` access, IR-R1 authority artifact, second
vintage, or Tier 1 authority creation or consumption occurred.

## Acceptance and execution boundary

This record independently approves only the exact unexecuted static candidate. It
does not constitute the user's explicit acceptance and does not authorize execution.
Until the user explicitly accepts this exact bundle and directs the next bounded
offline step, Candidate 9 remains `PENDING_EXPLICIT_USER_ACCEPTANCE / UNEXECUTED /
STATIC_ONLY`.

Even after acceptance, the candidate could enter only the project-local,
non-elevated, deterministic fake-backend `REHEARSE_TOOL` and dedicated complete-gate
sequence already bounded by `docs/CURRENT_PHASE.md`. Any runtime evidence would
require a new exact post-execution freeze and fresh independent exact-byte review.
No static or synthetic result can authorize a real firewall boundary, IR-R1, live
retrieval, egress, Checkpoint 3C, `IR-A1`, or Phases 6–11. Every Tier 1 or live action
requires a separate exact authorization after the required review.
