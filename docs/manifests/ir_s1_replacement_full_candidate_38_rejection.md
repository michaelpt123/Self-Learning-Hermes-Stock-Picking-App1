# IR-S1 Replacement Full Candidate 38 — Independent Review Rejection

**Review date:** `2026-09-28`
**Review completion timestamp:** `2026-09-28T13:04:00-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `cf49590a1e94694fdec07948730a177ad970845f`
**Reviewed parent:** `17c6c006e1a5353f43b2432cee1f92f221bb4b1d`
**Reviewed tree:** `60540e142e7f8dc477a1b73344532afcf9b7866a`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / TWO_P1 / ZERO_P2 / ZERO_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Execution status:** `NO TEST / NO PROJECT SCRIPT / NO GATE / NO DOCTOR / NO ENTRY PATH / NO CONTRACT HARNESS / NO COORDINATOR_OR_BROKER_REHEARSAL / NO SYNTHETIC EVIDENCE`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_TIER_1_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 211,450 | `8438506CB4238C621CA2E884C972819BC73941204FC613D3473E473B68529900` |
| `scripts/ir_r1_no_egress_broker.ps1` | 362,001 | `9C454877DB7FB2DE37039EE7AC4DFAC760B2A1634277592E83E2A6B661929DC6` |
| `tests/test_ir_s1_boundary_adversarial.py` | 205,579 | `870EA009CDCF8C70DD4F1BBA5F7AEC12948F58AEC8D0BAEF0EFFB8A28D149CD0` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 243,863 | `193F535EA78E50CFDB232E7C3547C2472CE3B43B1C08C44289735B30BA5DC7E0` |
| `src/mrie/doctor.py` | 43,586 | `C79C5E298DEE571F642966AD6076A242D786F59ACBFB699158FDACE0DE9106A1` |
| `tests/test_cli.py` | 12,896 | `A95783F69B296FC2FDE74F4496AD57C5D4284F3445B587F0370988CD23C6C41A` |
| `tests/test_doctor.py` | 51,800 | `6968B705CFB038623C859FAA2A8FF5E8FAC2702A644364EC2DE587D24A7DA092` |
| `tests/test_ir_s1_synthetic_gate.py` | 356,180 | `C12988A4A57E80F2BDD1659E892734FF97DEB146A029EAE8280B3A2CD606DF9F` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`0F37A27B92B5FBB6511D64D487AE4A6498FA0BF6E32269751ED814A931ADCB0D`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, hashes, and manifest identity reconciled exactly.

The verdict applies only to these exact bytes. Candidate 38 must not be edited,
substituted, accepted, tested, or executed.

## P1 — the frozen lifecycle-only transition leaves canonical governance contradictory

Candidate 38 claimed that only its exact lifecycle line carried current state
and that later acceptance and authorization commits could change only that
line. The same canonical `docs/CURRENT_PHASE.md` nevertheless retained two
additional present-tense claims that Candidate 38 was pending, not accepted,
not executable, and unauthorized.

Static in-memory substitution of only the lifecycle line with either the exact
accepted or separately-authorized anchor satisfied every predicate in
`_current_candidate_lifecycle_state()`. The doctor and initial security could
therefore report a valid accepted or authorized state while the canonical
phase document simultaneously denied that state. The transition regression
used a reduced synthetic document that omitted the two conflicting real lines.

This is a mandatory-entry false pass that could allow the one-shot offline
attempt to proceed under internally contradictory authority governance.

## P1 — the active-checkpoint guard is a bypassable phrase blacklist

The helper required the expected checkpoint substring and one active token but
rejected only two literal contradictory phrases. It did not require the entire
active-checkpoint line to equal one exact state-neutral anchor and did not count
differently worded active-checkpoint lines.

An exact separately-authorized lifecycle marker still returned authorized after
adding equivalent text such as `Candidate 38 remains pending and not
executable.`, a second differently worded active-checkpoint line, or a duplicate
pending/not-executable token. The negative regressions covered only the two
blacklisted forms.

This is independently material after the first finding is corrected: alternate
contradictory active-checkpoint wording would still pass the mandatory doctor
and delegated initial-security boundary.

## Reconciled positive static evidence

The following evidence does not offset the findings:

- commit, parent, tree, all nine identities, exact 1,175-byte manifest, clean
  worktree, lifecycle/control/helper/regression fingerprints, 68-selector
  inventory, and 38/76 command inventories reconciled;
- Candidate 33 v1 remained 49 roots / 294 files / 596,618 bytes / 64,877
  manifest bytes / SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`;
- Candidate 34 v2 remained 49 roots / 294 files / 622,248 bytes / 64,877
  manifest bytes / SHA-256
  `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`;
- Candidate 36's chronology amendment and the append-only timeline reconciled;
  and
- Python AST parsing, Windows PowerShell parser-only checks, locked Ruff
  lint/format checks, Git whitespace checks, and residue checks passed.

## Candidate 39 correction boundary

The user's subsequent exact instruction — "explicitly authorize recording this
rejection and a narrowly bounded Candidate 39 offline correction that makes all
non-lifecycle statements state-neutral, enforces an exact active-checkpoint
contract, and tests transitions against the complete canonical phase document."
— authorizes recording this rejection and only the bounded Tier 3 correction of
the two P1 findings above.

Candidate 39 may make every non-lifecycle current-candidate statement
state-neutral; replace the active-checkpoint substring/blacklist logic with one
exact whole-line contract; require the exact current-candidate, active,
historical correction-authority, and lifecycle structures; copy the complete
canonical phase document into transition regressions; prove all three governed
states against that document; add alternate-wording and duplicate-active-line
negative coverage; update status reporting and governance; repin affected
identities and fingerprints; create a new exact freeze; and create an evidence
commit.

Both preserved failure-evidence aggregates, all unrelated implementation
behavior, security/no-egress controls, coverage floors, no-omit policy, and
authority boundaries must remain unchanged.

This continuation creates no test, gate, doctor, entry-path, harness,
coordinator, broker, child, rehearsal, acceptance, execution, network/source,
protected-data, `M:`, dependency/environment, elevation/UAC, real host-security,
or Tier 1 authority.

## Review method and limitations

The review was strictly static and read-only. No pytest test, project script,
security or quality gate, doctor command, entry path, behavior harness,
coordinator, broker, fake backend, synthetic child, or rehearsal lifecycle ran.
No network/source access, live raw/private or `M:` access, dependency or
environment change, elevation/UAC, real firewall/filter/BFE/service/profile/
policy-store access, IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or
Tier 1 authority creation or consumption occurred.

Candidate 38 remains unexecuted, not accepted, rejected, and prohibited from
execution.
