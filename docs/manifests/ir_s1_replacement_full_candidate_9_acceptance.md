# IR-S1 Replacement Full Candidate 9 — User Acceptance and Offline Execution Authorization

**User decision date:** `2026-09-21`
**Governance recording timestamp:** `2026-09-21T08:52:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 9 — Unexecuted Static Candidate`
**Accepted commit:** `c6b9a6ad61bd9e9e5226635b7b085e14d280da8e`
**Accepted ordered bundle:** 1,174 bytes / SHA-256 `7D5D18DAA00E8BCBCEB5D0D7DAB8DFDAD772F7453A3E48CFA36C7269140DF724`
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `EXPLICITLY_ACCEPTED / AUTHORIZED_FOR_BOUNDED_OFFLINE_SYNTHETIC_EXECUTION / UNEXECUTED`
**Authority tier:** `TIER_2_3_ONLY / NO_TIER_1_AUTHORITY`

## User decision

Immediately after being asked to explicitly accept the exact Candidate 9 bundle and
authorize the bounded offline fake-backend rehearsal and complete-gate sequence, the
user replied:

> ok let's continue you're on high

In that direct context, this response is the user's acceptance of the exact reviewed
Candidate 9 bundle and direction to continue with the bounded offline next step. The
requested model/effort for that work is `GPT-5.6 Sol / High`.

This decision does not accept any earlier Candidate 9 working freeze. It applies only
to the exact identities below and the ordered bundle digest above.

## Exact accepted identities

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

The identities and ordered digest were revalidated against a clean worktree at
commit `c6b9a6ad61bd9e9e5226635b7b085e14d280da8e` immediately before this record was
created.

## Authorized bounded next step

This decision authorizes only the active checkpoint's Tier 2/3 sequence:

1. execute the exact accepted coordinator and broker entry paths non-elevated against
   the deterministic project-local fake firewall/policy/service/profile backend and
   harmless synthetic child commands;
2. run the governed `REHEARSE_TOOL` success, deterministic-repeat, and adversarial
   lifecycles;
3. run the dedicated complete IR-S1 quality/security gate, focused synthetic tests,
   and project-local doctor/check coverage required by the accepted entry path;
4. write only disposable project-local synthetic evidence in the locations already
   permitted by `docs/CURRENT_PHASE.md`;
5. verify `PASS_SYNTHETIC`, `PROJECT_LOCAL_FAKE`, and both authority domains as
   `NOT_GRANTED / NOT_CONSUMED`; and
6. form an exact post-execution evidence/review bundle for fresh independent
   exact-byte review.

The accepted nine candidate files must be executed as reviewed. Editing or
substituting any of them before execution invalidates this acceptance target and
requires a new freeze and review. A discovered defect must be recorded accurately;
it may not be hidden by relabeling or by presenting partial evidence as a pass.

## Explicit exclusions

This decision grants no Tier 1, live, external, or host-security authority. It does
not authorize network or source contact; DNS, socket, HTTP, or connectivity probing;
Yahoo or any other provider access; a second vintage; live raw/private access;
reading `data/raw/yahoo` or `data/private`; any access to `M:`; dependency or
environment changes; elevation or UAC; real NetSecurity, firewall, filter, BFE,
service, profile, or policy-store access; real-gate or IR-R1 launcher activation;
ACL, owner, registry, scheduled-task, persistent process-security, or other host
mutation; IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`; Phase 6 or later;
brokerage connectivity; recommendations; orders; or trades.

If the exact offline sequence requires any excluded or unclear action, it must stop.
No result from this sequence authorizes a real firewall boundary, live retrieval, or
any other Tier 1 action.

## Post-execution boundary

The offline sequence must stop after evidence capture and deterministic verification.
Its exact post-execution identities and evidence require a fresh independent
exact-byte review at the highest available model capability and effort. Only a later
zero-finding reviewed offline result could support preparation of a separate exact
Tier 1 host-boundary authorization request; it could not itself authorize that
action.
