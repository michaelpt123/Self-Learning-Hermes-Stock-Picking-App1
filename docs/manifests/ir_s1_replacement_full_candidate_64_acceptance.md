# IR-S1 Replacement Full Candidate 64 — User Acceptance Without Execution Authority

**User decision date:** `2026-10-10`
**Governance recording timestamp:** `2026-10-10T10:51:48-04:00`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Accepted candidate:** `IR-S1 Replacement Full Candidate 64 — Unexecuted Static Freeze`
**Accepted candidate commit:** `1d822329429b8df3382d1376955b32b8a3d42e6a`
**Accepted candidate parent:** `ab962efbe6f206299cc062f0decc8bb02ff805ab`
**Accepted candidate tree:** `42d685203c8eae34b97c51991ad65d1ac3ba8ad1`
**Accepted ordered manifest:** 1,175 bytes / SHA-256 `0ED63735E5F68BDF0E3E5EB60E6EF114FFE0CBA1F25D8A4AB9D44B1B6987CBE7`
**Accepted normalized phase template:** 225,740 bytes / SHA-256 `9C426B1C320D1A319901EEF1FEFC78972BD86D2718E6EBD837D93294F48C01EE`
**Fresh review completed:** `2026-10-10`, before the user decision below
**Static review verdict:** `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`
**Decision status:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / ZERO_P1 / ZERO_P2 / ZERO_P3 / UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`
**Authority status:** `NO_OFFLINE_EXECUTION_AUTHORITY_GRANTED / NO_AUTHORITY_CONSUMED`

## Fresh independent exact-byte review

Three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte review tracks
plus root reconciliation returned:

`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`

The review verified the exact commit, sole parent, tree, all nine ordinary
`100644` Git blobs against worktree bytes, the exact ordered compact manifest,
and the clean checkout identified above. It also reconciled:

- the exact 225,786-byte pending canonical phase document at SHA-256
  `083DAF127DA4E196C5384766B9E3F8074B443BE5A4706A99FD66F7AF6FB394D0`,
  the exact 225,740-byte lifecycle-normalized template, and all seven complete-
  document lifecycle substitutions;
- the exact lifecycle, semantic, source, registry, helper, record-contract,
  embedded-source, and retained-C# fingerprints, including the 1,514-byte
  lifecycle map, 35,593-byte semantic contract, 185,336-byte security helper,
  unchanged 8,389-byte runtime prefix, and 158,706-byte deadline source;
- Candidate 63's two corrections: all ten active expanded-contract digest pins
  use the canonical sorted-key SHA-256
  `2814BCDD2ADACD519EE0A1BC002D329CC697AFF51A116EF2AB4CF885A1ECE5C6`,
  and the sole runtime-path raw-literal closer removes the four unintended
  spaces so the expected and production slices match at 1,387 bytes and SHA-
  256 `D64B6075D9FA6F7A50713B5562474CD32058301E3BCB8C96D20970E8FA67A71E`;
- Candidate 46's same-directory exclusive `.pending` creation, complete write,
  durable flush, writer close, no-replace `MOVEFILE_WRITE_THROUGH` publication,
  strict final read retention, and complete production removal of
  `SharedWriterExpected`;
- the exact 228-character final-evidence bound, 236-character maximum staged
  path, and hard 240-character ceiling;
- the exact 68-selector inventory, 37 coordinator commands, 81 broker commands,
  branch-enabled 90% coverage floor, and no-omit policy;
- all eleven disjoint preserved failed-attempt evidence aggregates totaling 490
  roots, 8,211 files, and 29,017,107 bytes, including Candidate 62's exact 29
  terminal / 19 failure / zero incomplete split; and
- Python and PowerShell static/parser evidence, Git whitespace, append-only
  timeline history, declared residue, the no-egress/no-execution boundary, and
  the clean checkout.

No Candidate 64 behavior was executed during review. No pytest test, project
script, security or quality gate, Doctor command, entry path, behavior harness,
coordinator, broker, fake backend, synthetic child, rehearsal lifecycle,
embedded C# compiler, network/source access, protected-data access, `M:` access,
dependency or environment change, elevation, real host-security surface, or
Tier 1 action ran.

## User decision

After receiving the exact approval verdict, commit and manifest identities, and
the statement that acceptance would not authorize execution, the user stated
exactly:

> Please change my rule then and accept continue as explicit permission moving forward. Not sure what changed but we were doing it like this for the past several chats...I explicitly accept Candidate 64 commit 1d822329429b8df3382d1376955b32b8a3d42e6a and manifest SHA-256 0ED63735E5F68BDF0E3E5EB60E6EF114FFE0CBA1F25D8A4AB9D44B1B6987CBE7

This explicitly accepts only exact Candidate 64 commit
`1d822329429b8df3382d1376955b32b8a3d42e6a` and the exact 1,175-byte ordered
manifest identified above. It does not authorize Candidate 64 execution. A
separate exact execution action must be presented, a new user decision must
authorize it, and a distinct execution-authorization record must be committed
before the exact offline command may start.

The same user message directs MRIE to treat an unambiguous `continue` as explicit
permission moving forward. Rule 8 of `docs/OPERATING_MODEL.md` records that
convention prospectively and contextually: it applies only to the one exact
bounded action immediately presented, creates no standing or reusable authority,
and preserves the separation between candidate acceptance and execution. This
message is not reinterpreted as execution permission.

The accepted candidate bytes may not be edited or substituted. Any candidate-
byte change invalidates this acceptance target and requires a new freeze, fresh
independent exact-byte static review, and new explicit acceptance.

## Exact accepted identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 242,614 | `5F1A2C6BE24A7BC22A6B264C41FA72F5B2A1D61B15C0EF8A2C11DAA39CBEB594` |
| `scripts/ir_r1_no_egress_broker.ps1` | 432,463 | `747B00AA9EFABEAC14D699B36B0298A418F738947629FFA67EC950666B0BEF65` |
| `tests/test_ir_s1_boundary_adversarial.py` | 408,251 | `63593590F5276A88A924D55DA20F86A849F25B4C2AB392B5C4F863EE870834DB` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 498,293 | `F8977774C9820B9313AB49A189DBCB0B0DAAD62BDFC173953F8A404222710E49` |
| `src/mrie/doctor.py` | 82,614 | `F273721EDB8282D11C94DA8A16A7C39B67E7FC21353BDF76D4D50D23D222878B` |
| `tests/test_cli.py` | 12,896 | `77523D752D9969143B314BA62E5D08CE96EC5ED174C0D2D85D81ABE0713C17E6` |
| `tests/test_doctor.py` | 58,718 | `D3746533020C8DCB0853D71CC156AB2A3A3ABF7A3E7C8A13BAF8C71043CC76D4` |
| `tests/test_ir_s1_synthetic_gate.py` | 642,912 | `A57F6B1883760508C0F7887C85E1ED2376B30C029F6663D913FF8B06F7F67668` |

The exact identities and ordered digest were revalidated against the clean
accepted candidate commit during the completed independent review. This
governance record modifies none of the nine accepted candidate files. The sole
governed lifecycle substitution in `docs/CURRENT_PHASE.md` normalizes exactly to
the accepted phase template. The accepted canonical phase document is exactly
225,810 bytes at SHA-256
`EEFDF57A31914F581E4144A3664EA2DE522094319574196D1561E97C58071352`.

## Controlling no-execution boundary

At this acceptance milestone Candidate 64 remains `UNEXECUTED /
EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY`. The distinct execution
authorization must be recorded and committed before the command may start.
Acceptance alone does not run or prove Candidate 64.

Candidate 63 remains `REJECTED / NOT_ACCEPTED / UNEXECUTED /
MUST_NOT_BE_EXECUTED`. Candidate 62 remains `EXECUTION_FAILED /
NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN`; Candidate 64
acceptance does not revive or reuse either predecessor's authority.

## Explicit exclusions

This acceptance grants no Tier 1, live, external, or real-host-security
authority. It does not authorize network/source contact; DNS, socket, HTTP, or
connectivity probing; Yahoo or another provider; a second vintage; live
raw/private access; `M:`; dependency or environment changes; elevation or UAC;
real NetSecurity, firewall, filter, BFE, service, profile, or policy-store
access; ACL, owner, registry, scheduled-task, persistent process-security, or
other host mutation; IR-R1 authority/freeze artifacts; Checkpoint 3C; `IR-A1`;
Phase 6 or later; brokerage connectivity; recommendations; orders; or trades.

Candidate 64 acceptance does not create runtime approval, `PASS_SYNTHETIC`
evidence, a real-host proof, or IR-S1 closure. No Tier 1 authority was created
or consumed.
