# IR-S1 Replacement Full Candidate 46 — Independent Review Rejection

**Review record date:** `2026-10-02`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `1f7ba56299f2b98013f632457d9660785d4777cc`
**Reviewed parent:** `746ec10fc228cd2216af31db9aa4fe7de2fdf3df`
**Reviewed tree:** `837d20283e14f7368f11619b86e0a979b797651d`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ONE_P1 / ZERO_P2 / ONE_P3`
**Candidate status:** `REJECTED / NOT_ACCEPTED / UNEXECUTED / MUST_NOT_BE_EXECUTED / CORRECTION_REQUIRED`
**Authority status:** `NO_ACCEPTANCE / NO_EXECUTION_AUTHORITY / NO_TIER_1_AUTHORITY / NO_AUTHORITY_CONSUMED`

## Exact rejected candidate identities

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/invoke_ir_r1_offline_verification.ps1` | 212,054 | `9D3019E146F379DFE83B49FCDC79DF6BE923B7D0B8AF86C34BCF9851FD6D3F53` |
| `scripts/ir_r1_no_egress_broker.ps1` | 363,099 | `4870329F94487F464D9E5D9A217978152E3111D6868E01DFA4E3201F40477415` |
| `tests/test_ir_s1_boundary_adversarial.py` | 211,730 | `E3DC9796F0414D2F9F5A6C8B6F65E18BA1364548277042EA06A6A9FA896742F4` |
| `scripts/check.ps1` | 25,307 | `16ADEF472E5D1E676018C6487E76C43B8D1032CB7466F9A9080C8C69946CDDE2` |
| `scripts/security_check.ps1` | 247,019 | `FFE5B840A3FE4DF7AC2A953A8F8C42827E4DFF5831318F3B9ED12CC8918318F3` |
| `src/mrie/doctor.py` | 52,281 | `2184F1E5D391D63F7B285B70D045FFE9CA8E7CAC031EB0F2C43042369A214FE0` |
| `tests/test_cli.py` | 12,896 | `077EC9AEFD43FB076AF9B1681ACD416219F3013B62038CBA1A3B5AC9FBD110B7` |
| `tests/test_doctor.py` | 52,528 | `6F6F2C8CD8D2B49C67556709C9A60698AEDE46155AC2F4EA3CC04A4B4C6A4BDF` |
| `tests/test_ir_s1_synthetic_gate.py` | 361,625 | `F08CA5E98EBD701692B989F934EF882F9336521D8DA892675F1741284E5999EC` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`A1BD5DBC48E5208DCAD50E1A6D81F3B93F0660D0D2A669447ED1673B030A61D5`.
The rejection applies to exactly these bytes and Git identity. Candidate 46
must not be executed.

## P1 — mandatory exact source fingerprint is stale

The exact extracted `scripts/security_check.ps1::Test-IrS1EntryContracts`
source is 27,746 UTF-8 bytes at SHA-256
`D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`.
Candidate 46's freeze and mandatory static helper
`_candidate27_security_contract_surface_is_exact()` instead pinned Candidate
45's obsolete digest
`E5C081838FF88AD5B2358C8322DBF263861EC5D2B2200D19A3E25F81D9E8C23A`.
The mandatory selector
`test_ir_s1_candidate23_security_contract_is_behaviorally_bound` asserts that
helper and is selected by the focused gate, so Candidate 46's mandatory static
gate could not pass. The false freeze claim and the failing regression have one
root cause and are counted as one P1.

## P3 — duplicated continuity-list number

`docs/PROJECT_MEMORY.md` assigned item number `30.` to both Candidate 46's
preservation record and the vendor/subscription reminder. This did not affect
candidate behavior or safety, but it degraded the canonical continuity index.

## Reconciled positive static evidence

The review reconciled all nine ordinary Git blobs to worktree bytes; the exact
Git commit, parent, and tree; the 1,175-byte manifest; the complete raw and
normalized `CURRENT_PHASE.md` identities; all seven governed lifecycle
substitutions; lifecycle, semantic, and source fingerprints; the 68-selector
15/53 split; 38/76 command inventories; the 90% branch/statement no-omit
policy; Git whitespace; timeline append-only status; runtime-residue absence;
clean checkout; and all three preserved failure aggregates.

Candidate 46's ordinary create-once path correctly writes and durably flushes
an exclusive same-directory `.pending` object, closes the writer, publishes by
a no-replace `MOVEFILE_WRITE_THROUGH` move, and only then retains the strict
final read identity. The final name is not visible while bytes are being
written. The staged-path maximum remains 236 characters under the 240-character
ceiling, and `SharedWriterExpected` plus all 23 explicit uses remain removed.

An initial concern about exceptional `.pending` residue was withdrawn during
root reconciliation. Success ordering is correct; exceptional residue fails
closed; and a concurrent same-account namespace attacker is outside the stated
trust boundary. Those facts do not correct the stale mandatory fingerprint.

No Candidate 46 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, or candidate behavior ran during review. Candidate 46 produced no
runtime approval or `PASS_SYNTHETIC` evidence.

## Candidate 47 correction boundary

On October 2, 2026, immediately after the exact rejection and bounded next
action were stated, the user stated exactly: `continue`. Under the user's
standing context-bound instruction, that authorizes only recording this
rejection; replacing the stale mandatory fingerprint with the actual exact
source digest; correcting the duplicate project-memory number; rotating the
governed current lifecycle to Candidate 47; repinning identities,
fingerprints, normalized phase template, and compact manifest; preserving
Candidate 46's implementation and all three failure aggregates;
static/parse-only verification; Candidate 47 exact freeze; governance and
timeline recording; and the evidence commit.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 47 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
