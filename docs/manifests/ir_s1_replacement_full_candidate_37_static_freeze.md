# IR-S1 Replacement Full Candidate 37 — Unexecuted Static Freeze

**Freeze date:** `2026-09-28`
**Preparation timestamp:** `2026-09-28T10:04:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Preparation parent:** `8197a468e0cdf1e38f29693b2138c4d0e8fcf48a`
**User authorization:** `authorize a bounded Candidate 37 offline diagnosis and correction for the stale doctor/CLI lifecycle anchors, including regression coverage for the required post-review acceptance and authorization states.`
**Scope:** bounded Tier 3 correction of Candidate 36's stale doctor/CLI lifecycle-anchor P1, with exact preservation of the Candidate 33 v1 and Candidate 34 v2 failure-evidence aggregates
**Candidate status:** `FROZEN / PENDING_FRESH_INDEPENDENT_EXACT_BYTE_STATIC_REVIEW / UNEXECUTED / NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY`
**Execution status:** `NO TEST / NO GATE / NO DOCTOR / NO ENTRY_PATH_EXECUTION / NO CONTRACT_HARNESS_EXECUTION / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC_EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Candidate 36 failure incorporated

Candidate 36's exact one-attempt command exited 1 during initial security because
the frozen doctor required its temporary pre-review pending/not-accepted/not-
executable sentence after the governed workflow necessarily recorded fresh
approval, explicit acceptance, and separate one-attempt authorization. The
doctor returned 31 pass, one fail, and four info checks; only `phase.current`
failed. `pip check` and the 68-selector focused gate never started. Candidate 36
is retired and must not be rerun. Exact evidence remains in
[`ir_s1_replacement_full_candidate_36_execution_outcome.md`](ir_s1_replacement_full_candidate_36_execution_outcome.md).

## Exact frozen candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 42,370 | `459113B29279B20000601692348235A1432C1341FB120F37B65A44C2BA55AAEB` |
| `tests/test_cli.py` | 12,624 | `C04026A500F1C4508FC9D1C9AB6B6971AFF1C9837D7F0A3F7F64AE1952CAEA5D` |
| `tests/test_doctor.py` | 48,869 | `88A3FB8703D9B699F5C534F909DE81D1D941245E760EC2362F096A0C088EFDE2` |
| `tests/test_ir_s1_synthetic_gate.py` | 355,755 | `4B7FA8B4CF2AD55A0B5D232988372FB5B1D25FFBBD82F8928D78FBAC75E5D04E` |

The ordered compact JSON manifest is the array of these nine entries in
displayed order with keys `path`, `bytes`, and `sha256`, uppercase digests, and
no insignificant whitespace. It is exactly 1,175 UTF-8 bytes at SHA-256
`44D96941B41B6CB77D0FBD2354FD9B9262F606B01E4C074CA5697A379CD88F38`.

The freeze applies only to these exact bytes. Any candidate-byte change
invalidates the freeze and requires a new identity table, ordered-manifest
digest, and fresh independent exact-byte static review.

## Lifecycle-anchor correction

Candidate 37 keeps `CURRENT_CANDIDATE_PHASE_ANCHORS` for immutable historical
retirement and rejection boundaries. Candidate 36 is represented there only by
its terminal `retired and must not be rerun` disposition, not by its obsolete
pre-review sentence.

The new immutable `CURRENT_CANDIDATE_LIFECYCLE_ANCHORS` tuple defines exactly
three Candidate 37 workflow states:

1. `PENDING_FRESH_INDEPENDENT_REVIEW`;
2. `INDEPENDENTLY_APPROVED_AND_ACCEPTED`, which remains unexecuted and has no
   execution authority; and
3. `SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION`, which remains unexecuted and
   binds only one later exact bounded offline action after a separate user
   decision and governance commit.

`_current_candidate_lifecycle_state()` accepts a state only when exactly one
known full marker occurs exactly once and the document contains exactly one
Candidate 37 lifecycle label. A missing, duplicated, unknown, or conflicting
marker returns no state and makes `phase.current` fail closed. The doctor output
uses a stable Candidate 37 governed-lifecycle identity plus the detected state,
so the required acceptance and authorization document transitions do not make
the exact candidate reject its own governance.

This correction is `BELIEVED / NOT_RUNTIME_VERIFIED`. Candidate 37 has not
executed and does not claim `PASS_SYNTHETIC` evidence.

## Regression coverage

The doctor fixture now carries Candidate 36's terminal disposition and the
Candidate 37 pending marker. Static test definitions require:

- the committed pending-review state to reconcile;
- each of the pending, accepted-but-not-authorized, and separately-authorized
  lifecycle states to pass independently;
- conflicting lifecycle markers to fail;
- the doctor explanation and CLI human/JSON surfaces to report the current
  pending state; and
- the mandatory synthetic gate's governance assertion to bind all three known
  state names, Candidate 36's terminal anchor, and the committed pending state.

The compact ordered lifecycle-anchor JSON is 589 UTF-8 bytes at SHA-256
`84A1ADB02EA97C96D6F88AE26E61DF10C4AA1780122133AC5489F7BE1DD73A86`.
The exact lifecycle helper source is 479 UTF-8 bytes at SHA-256
`780EF769E1CEC49F193CB627DC26D43CE5A6E91528BB1E894EB967080371978E`.
The seven named CLI/doctor/synthetic lifecycle regression function chunks,
joined in declared file/name order by one LF, are 15,925 UTF-8 bytes at SHA-256
`175C25CD41EAAA03B62DAF4540CCE6B460BF2446D9A057BB0702F5D73F11B620`.

## Preserved failure evidence

Candidate 37 does not delete, rewrite, move, merge, or reinterpret either
preserved aggregate. Static read-only reconstruction continues to classify them
as a disjoint 98-root set:

| Aggregate | Roots | Files | Evidence bytes | Manifest bytes | Manifest SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Candidate 33 / `mrie.ir_s1_stop_request.v1` | 49 | 294 | 596,618 | 64,877 | `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77` |
| Candidate 34 / `mrie.ir_s1_stop_request.v2` | 49 | 294 | 622,248 | 64,877 | `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8` |

## Unchanged static fingerprints and inventory

The Candidate 36 implementation, gate, security, coordinator, broker,
adversarial module, and their established nineteen exact code-surface
fingerprints remain byte-identical except for the separately frozen doctor/CLI
and lifecycle-regression files above. The prior nineteen fingerprints therefore
remain exactly as declared in
[`ir_s1_replacement_full_candidate_36_static_freeze.md`](ir_s1_replacement_full_candidate_36_static_freeze.md).

The focused inventory remains exactly 68 unique selectors: 15 synthetic plus 53
adversarial. No selector was added, removed, renamed, skipped, xfailed, or
deselected. Coordinator and broker command inventories remain 38 and 76. The
coverage floors remain 90% and no omission entries exist.

## Static verification performed

Freeze preparation performed only non-executing checks:

- exact byte and SHA-256 reconciliation for all nine candidate files;
- exact 1,175-byte ordered-manifest reconstruction at the digest above;
- Python AST parsing for all five Python candidate files;
- Windows PowerShell parser-only verification for all four PowerShell files;
- locked Ruff lint and format checks for all five Python files;
- exact lifecycle-anchor, helper-source, and seven-function regression
  fingerprints;
- exact selector and coordinator/broker command-inventory reconciliation;
- read-only reconstruction of both preserved failure-evidence aggregates;
- Git whitespace, governance, and runtime-residue checks; and
- Git blob-versus-worktree identity after the evidence commit.

No pytest test, project script, security or quality gate, doctor command, entry
path, behavior harness, coordinator, broker, fake backend, synthetic child, or
rehearsal lifecycle ran. No Candidate 37 runtime result or `PASS_SYNTHETIC`
evidence exists.

## Review and execution boundary

Candidate 37 is frozen only for fresh independent exact-byte static review. It
is unexecuted, not accepted, not executable, and static only. Review must verify
the exact commit, parent, tree, nine ordinary Git blobs and worktree files,
ordered-manifest digest, lifecycle markers and exclusivity logic, regression
definitions, both preserved aggregates, all unchanged Candidate 36 static
fingerprints, selector and command inventories, governance, and unchanged
security, no-egress, coverage, omission, and authority boundaries.

Any P1, P2, or P3 finding rejects these exact bytes. Only a fresh independent
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` followed by new explicit user
acceptance of the exact reviewed commit and manifest may move the sole lifecycle
marker to the accepted-but-not-authorized state. Acceptance alone cannot
authorize execution. A later separate exact user decision and governance commit
would be required to move it to the one-execution-authorized state.

No test, gate, doctor, entry path, harness, coordinator, broker, child,
rehearsal, network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption is authorized or occurred.
