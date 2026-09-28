# IR-S1 Replacement Full Candidate 37 — Independent Review Rejection

**Review date:** `2026-09-28`
**Review completion timestamp:** `2026-09-28T11:22:32-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `17c6c006e1a5353f43b2432cee1f92f221bb4b1d`
**Reviewed parent:** `8197a468e0cdf1e38f29693b2138c4d0e8fcf48a`
**Reviewed tree:** `0484f51b33a8bd240ed04b98b8570feb2e9c242d`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / TWO_P1 / ZERO_P2 / ONE_P3`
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
| `src/mrie/doctor.py` | 42,370 | `459113B29279B20000601692348235A1432C1341FB120F37B65A44C2BA55AAEB` |
| `tests/test_cli.py` | 12,624 | `C04026A500F1C4508FC9D1C9AB6B6971AFF1C9837D7F0A3F7F64AE1952CAEA5D` |
| `tests/test_doctor.py` | 48,869 | `88A3FB8703D9B699F5C534F909DE81D1D941245E760EC2362F096A0C088EFDE2` |
| `tests/test_ir_s1_synthetic_gate.py` | 355,755 | `4B7FA8B4CF2AD55A0B5D232988372FB5B1D25FFBBD82F8928D78FBAC75E5D04E` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`44D96941B41B6CB77D0FBD2354FD9B9262F606B01E4C074CA5697A379CD88F38`.
The reviewed commit, parent, tree, nine ordinary `100644` Git blobs, worktree
files, byte counts, hashes, and manifest identity reconciled exactly.

The verdict applies only to these exact bytes. Candidate 37 must not be edited,
substituted, accepted, tested, or executed.

## P1 — the required authorization transition fails the mandatory gates

Candidate 37 made the doctor lifecycle-aware, but mandatory regressions that
read the committed `docs/CURRENT_PHASE.md` still required the temporary
`PENDING_FRESH_INDEPENDENT_REVIEW` state. The focused selector
`test_ir_s1_gate_preserves_security_and_current_checkpoint_checks` asserted
pending unconditionally, and `scripts/check.ps1` requires that selector to pass.
The CLI human/JSON tests and committed-phase doctor regression made the same
assumption and would fail later in the full test suite.

A correctly governed execution must first replace the pending marker with the
separately-authorized marker. The frozen candidate therefore guaranteed its own
mandatory-gate failure after the exact transition it was intended to support.

## P1 — contradictory or extended lifecycle governance could pass

`_current_candidate_lifecycle_state()` counted each full marker as a substring
anywhere in the document and counted the Candidate 37 lifecycle label, but did
not require one exact standalone authoritative line. It also did not reconcile
the detected state with the separate current-candidate and active-checkpoint
headers. Replacing only the lifecycle marker with the authorized form while
leaving those headers pending/not-executable/no-authorized-candidate caused
`phase.current` to pass. Appending contradictory text to a known marker also
remained accepted.

This is a mandatory-entry false pass: internally contradictory authority
governance could be reported as valid and allow initial security to continue.

## P3 — Candidate 36 outcome chronology is internally impossible

The Candidate 36 outcome incorporated by Candidate 37 claimed an outcome
recording timestamp of `2026-09-28T07:47:00-04:00`. Its first containing commit,
`8197a468e0cdf1e38f29693b2138c4d0e8fcf48a`, has both author and committer
timestamp `2026-09-28T07:43:13-04:00`, 3 minutes 47 seconds earlier. This is an
inherited governance-evidence defect rather than a runtime or manifest-identity
defect, but Candidate 37's freeze explicitly incorporated that outcome and
required governance verification.

## Reconciled positive static evidence

The following evidence does not offset the findings:

- the nine candidate identities, exact 1,175-byte manifest, clean committed
  worktree, three lifecycle fingerprints, 68-selector inventory, 38/76 command
  inventories, and Candidate 36's unchanged static fingerprints reconciled;
- Candidate 33 v1 remained 49 roots / 294 files / 596,618 bytes / 64,877
  manifest bytes / SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`;
- Candidate 34 v2 remained 49 roots / 294 files / 622,248 bytes / 64,877
  manifest bytes / SHA-256
  `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`;
  and
- Python AST parsing, Windows PowerShell parser-only checks, locked Ruff
  lint/format checks, Git whitespace checks, and residue checks passed.

## Candidate 38 correction boundary

The user's subsequent exact instruction — "explicitly authorize recording this
rejection and a narrowly bounded Candidate 38 offline correction for all three
findings" — authorizes recording this rejection and only the bounded Tier 3
correction of the three findings above.

Candidate 38 may make the sole exact lifecycle line authoritative; remove
duplicated dynamic Candidate 38 status from the controlling headers; require an
exact whole-line marker and consistent state-neutral control anchors; make the
mandatory focused, CLI, and doctor regressions accept and report whichever one
of the three governed lifecycle states is committed; add regressions for
trailing marker text and contradictory control headers; transparently amend
the Candidate 36 outcome chronology without obscuring the originally claimed
time; repin affected identities and fingerprints; update governance; create a
new exact freeze; and create an evidence commit.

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

Candidate 37 remains unexecuted, not accepted, and prohibited from execution.
