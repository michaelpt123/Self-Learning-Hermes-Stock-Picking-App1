# IR-S1 Replacement Full Candidate 42 — Independent Review Rejection

**Review date:** `2026-09-29`
**Review outcome recorded:** `2026-09-29T15:24:55-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `9ca589f8c36e71c6903e88ee19c71147d7e254dc`
**Reviewed parent:** `3a349331574a164434132e19466df8e4242f8235`
**Reviewed tree:** `75a808db6394c4149b45ed2fe89ac6a143889e5c`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ZERO_P3`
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
| `src/mrie/doctor.py` | 46,320 | `57E83538923FEE596AEC60DB59F4E161A37A2D6C4503EFEAD8DB5EDD7701A4C8` |
| `tests/test_cli.py` | 12,896 | `DAE21F31D519F8B05933CB37163F99BD82A6F55DFB9C2CDF78DD845E983A2E43` |
| `tests/test_doctor.py` | 51,055 | `C9DFFF927F10A40E08634495A188F2F3A7CEEBC70194E5DB17EFFD52B7913BEF` |
| `tests/test_ir_s1_synthetic_gate.py` | 354,205 | `81307A1D699F6B97A3F1E8797228E6601D3FEE23E4FFDA94B6F6F00FB525D07D` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`F617E89C21AEC1105BB1F4B835847825E97E42D13A62AB5D392AAA4D4268A354`.
All nine ordinary `100644` Git blobs equaled the reviewed worktree bytes, and
the checkout was clean after review.

The verdict applies only to these exact bytes. Candidate 42 must not be edited,
substituted, accepted, tested, or executed.

## P1 — lifecycle-only transitions freeze a stale dynamic status date

Candidate 42's lifecycle-normalized whole-document template froze this
non-lifecycle line:

`**Status date:** September 29, 2026`

Only the sole Candidate 42 lifecycle line was permitted to change. A later
accepted or separately authorized transition therefore retained the September
29 status date and passed `_current_candidate_lifecycle_state()` even after
that date became stale. Truthfully advancing only the status date to September
30 caused the same helper, and therefore mandatory initial security, to fail.

The isolated counterfactual produced these exact results:

- accepted lifecycle with the unchanged September 29 status date:
  `INDEPENDENTLY_APPROVED_AND_ACCEPTED`;
- accepted lifecycle with the truthful September 30 status date: `None`; and
- lifecycle-normalized document with the truthful September 30 date: 174,123
  bytes at SHA-256
  `3051EC3DA153823EA6961CADA2F4E04ACFFEA997405F1EF864377C9C7CA73AB0`.

The production doctor and initial-security boundary could thus pass an
internally stale canonical authority document while rejecting the truthful
later-date document. This is one P1 mandatory-entry false-pass and
false-failure class. Candidate 42 is rejected, unexecuted, not accepted, and
prohibited from execution.

## Reconciled positive static evidence

The following evidence does not offset the finding:

- exact commit, parent, tree, all nine identities, ordinary Git modes,
  worktree bytes, and the 1,175-byte ordered manifest reconciled;
- pending `CURRENT_PHASE.md` remained 174,169 bytes at SHA-256
  `58BF0CC7E5B7BDFED2473DDB556BB4CDCAE0F8DABE2A22A51AA573B05F6F236F`;
- its lifecycle-normalized template remained 174,123 bytes at SHA-256
  `49946B18AFA9F333230B3C61F911C3FF47F8170F79400FBD095CCE9E207CAB9D`;
- all seven lifecycle substitutions, the declared lifecycle and semantic
  fingerprints, the three production-function fingerprint, and the twelve
  focused regression chunks reconciled;
- all declared negative whole-document mutations failed closed;
- Python AST parsing, Windows PowerShell parser-only checks, locked Ruff
  lint/format checks, the 68-selector inventory with 15 synthetic and 53
  adversarial selectors, the 38/76 coordinator and broker command inventories,
  branch-enabled 90% coverage floors, and the no-omit policy reconciled;
- Candidate 33 v1 remained 49 roots / 294 files / 596,618 bytes / 64,877
  manifest bytes / SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`;
- Candidate 34 v2 remained 49 roots / 294 files / 622,248 bytes / 64,877
  manifest bytes / SHA-256
  `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`;
  and
- Git whitespace, timeline append-only history, runtime-residue absence, and
  the clean checkout reconciled.

No Candidate 42 behavior was executed.

## Candidate 43 correction boundary

After the exact Candidate 42 review verdict and the next bounded correction
were stated, the user said exactly: `please continue`. Under the user's
context-bound `continue` convention, this authorizes only the bounded Tier 3
Candidate 43 correction to:

1. record this Candidate 42 rejection;
2. replace the dynamic `Status date` with a fixed Candidate-42-relative
   freeze-preparation historical fact;
3. reject revival of a later dynamic status date in every lifecycle state;
4. repin the affected template, contract, source, regression, file, and
   ordered-manifest identities; and
5. create a new exact static freeze and evidence commit.

Both preserved failure-evidence aggregates, all unrelated implementation
behavior, security/no-egress controls, coverage floors, no-omit policy, and
authority boundaries must remain unchanged.

This continuation creates no pytest test, gate, doctor, entry-path, harness,
coordinator, broker, child, rehearsal, acceptance, execution, network/source,
protected-data, `M:`, dependency/environment, elevation/UAC, real
host-security, IR-R1, Checkpoint 3C, IR-A1, Phase 6–11, or Tier 1 authority.

## Review method and limitations

The review was strictly static and read-only. No test, project script, gate,
doctor command, entry path, behavior harness, coordinator, broker, fake
backend, synthetic child, or rehearsal lifecycle ran. No network/source
access, live raw/private or `M:` access, dependency or environment change,
elevation/UAC, real firewall/filter/BFE/service/profile/policy-store access,
later-checkpoint action, or Tier 1 action occurred.

The review therefore establishes only the exact static rejection above. It
does not establish runtime behavior, accept a replacement, authorize any
execution, or create or consume Tier 1 authority.
