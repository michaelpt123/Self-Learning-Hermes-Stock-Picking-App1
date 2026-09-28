# IR-S1 Replacement Full Candidate 40 — Independent Review Rejection

**Review date:** `2026-09-28`
**Review handoff recorded:** `2026-09-28T18:14:53-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `c3149a636dd2b6655eb6eba52b628e7c323bce6c`
**Reviewed parent:** `6333a80024e1619378215258c2cc99aba9b3300b`
**Reviewed tree:** `d6e34db935afeb2905f682513707eda924ed1140`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review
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
| `src/mrie/doctor.py` | 45,247 | `AA2E85B71B44C31A7B38D84EFBEF469B129A15357CADAB51B83261A96AD76BC4` |
| `tests/test_cli.py` | 12,896 | `ECD7333A368C94BA226849C87931F319E9B43B19B6D5E0608BD7B4C4121A1452` |
| `tests/test_doctor.py` | 50,587 | `4E2E20F695035A47D92DB882A09575165215C3F9E32979D7E124833F32636AB1` |
| `tests/test_ir_s1_synthetic_gate.py` | 357,097 | `CC67B73281E5047873D8F805F372997F8049FCDD38259FFDE9AF285073F660B6` |

The ordered compact JSON manifest is exactly 1,175 UTF-8 bytes at SHA-256
`E0DD71F2E947F0DB2266248DA5FCE34C8A190ED174FDED6109A708886655EA7B`.
All nine ordinary `100644` Git blobs equaled the reviewed worktree bytes, and
the checkout was clean after review.

The verdict applies only to these exact bytes. Candidate 40 must not be edited,
substituted, accepted, tested, or executed.

## P1 — lifecycle-only transitions freeze stale canonical review facts

Candidate 40 bound the complete normalized `CURRENT_PHASE.md` template but
included two labels whose meaning changes when the candidate is reviewed:

- `Latest reviewed candidate` still named Candidate 36; and
- `Latest static-review outcome` still named Candidate 39's rejection.

Replacing only Candidate 40's lifecycle line with its accepted or
separately-authorized state preserved the normalized-template digest while
those two canonical facts necessarily became stale. The production doctor and
initial-security boundary could therefore pass an internally inconsistent
authority document.

This is the same mandatory-entry false-pass class as Candidate 38's first P1.

## Reconciled positive static evidence

The following evidence does not offset the finding:

- exact commit, parent, tree, all nine identities, ordinary Git modes, worktree
  bytes, and the exact 1,175-byte ordered manifest reconciled;
- pending `CURRENT_PHASE.md` remained 170,121 bytes at SHA-256
  `0F5C343E6D54826EF9141AB1FF5B635335AA43ED61F346C98D0D17C09B679B0C`;
- its lifecycle-normalized template remained 170,075 bytes at SHA-256
  `4E61502685D98562741EC510D4A3C366C2C1FE2171B6EFF0345E46A6FE1F929F`;
- all three exact lifecycle substitutions passed isolated static modeling and
  22 adversarial mutations failed closed;
- declared lifecycle, control, helper, and regression fingerprints matched;
- Python AST parsing, Windows PowerShell parser-only checks, locked Ruff
  lint/format checks, 68-selector inventory with 15 synthetic and 53
  adversarial selectors, 38/76 coordinator and broker command inventories,
  branch-enabled 90% coverage floors, and no-omit policy reconciled;
- Candidate 33 v1 remained 49 roots / 294 files / 596,618 bytes / 64,877
  manifest bytes / SHA-256
  `767686FD8A0254536F7083E593A05BA170E3C573C69DADAFA24DA1110C304E77`;
- Candidate 34 v2 remained 49 roots / 294 files / 622,248 bytes / 64,877
  manifest bytes / SHA-256
  `D8B794455411901D7E294F4C842A512D2C25D93362BE512064CC3A4CB5F6C1B8`;
  and
- Git whitespace, timeline append-only, and runtime-residue checks passed.

No candidate behavior was executed.

## Candidate 41 correction boundary

After the continuity handoff stated this exact rejection and proposed the
narrow correction, the user stated exactly: `ok let's continue`. In that
direct context, this authorizes only the bounded Tier 3 Candidate 41 correction
to:

1. record this Candidate 40 rejection;
2. replace the two dynamic `Latest` labels with fixed Candidate-40-relative
   historical facts;
3. add complete-document accepted and authorized semantic assertions to the
   production helper and focused static regression contract;
4. repin the affected template, source, regression, file, and ordered-manifest
   identities; and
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
IR-R1 action, Checkpoint 3C, IR-A1, Phase 6–11 action, or Tier 1 authority
creation or consumption occurred.

Candidate 40 remains unexecuted, not accepted, rejected, and prohibited from
execution.
