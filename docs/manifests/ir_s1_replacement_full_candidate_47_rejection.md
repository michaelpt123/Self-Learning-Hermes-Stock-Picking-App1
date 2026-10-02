# IR-S1 Replacement Full Candidate 47 — Independent Review Rejection

**Review record date:** `2026-10-02`
**Checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`
**Reviewed commit:** `be6ad13575cfeb4ae580d9347aeb855bd4fffed6`
**Reviewed parent:** `1f7ba56299f2b98013f632457d9660785d4777cc`
**Reviewed tree:** `bc8f07736a40c2311f2ee6ae6b0c3c8c037edb20`
**Review type:** fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation
**Verdict:** `REJECT / ZERO_P1 / ZERO_P2 / ONE_P3`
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
| `src/mrie/doctor.py` | 54,186 | `46B1FF3ED3470AD8D6373F9D2C4C28E73738920A4C709E1816C03C8848201F42` |
| `tests/test_cli.py` | 12,896 | `2F553A5D30D2FBBB188A3721133B94D7BE02B59F656924F599982CF7BC527AE4` |
| `tests/test_doctor.py` | 52,752 | `C8E4E4159990A49EBB5429843DC37A0515913EAD869ED55A51E3DA2B92033CA1` |
| `tests/test_ir_s1_synthetic_gate.py` | 361,845 | `BDFF8B011123EEEF3A5352C42DE7EBC0FF0B2619871A91EEDE436EB7670F49FF` |

The ordered compact JSON manifest of those nine entries in displayed order,
with keys `path`, `bytes`, and `sha256`, uppercase digests, and no insignificant
whitespace, is exactly 1,175 UTF-8 bytes at SHA-256
`C73D461E5694A62780E7338185EC70557B929618EC50DA6DAACB463467706FFC`.
The rejection applies to exactly these bytes and Git identity. Candidate 47
must not be executed.

## P3 — project-memory freshness date is stale

`docs/PROJECT_MEMORY.md` line 3 said `Last updated: October 1, 2026` while the
same maintained operational handoff recorded Candidate 46's October 2
rejection and Candidate 47's October 2 freeze. The freshness heading was
therefore internally stale by one day.

This is the same class of defect recorded for Candidate 32: it does not alter
candidate behavior or authority, but it degrades the required new-task
continuity metadata. Candidate 47's freeze states that any P1, P2, or P3
finding rejects the exact bytes, so this single P3 is dispositive.

## Reconciled positive static evidence

The review reconciled the exact commit, parent, and tree; all nine ordinary Git
blobs against worktree bytes; the 1,175-byte compact manifest; the complete raw
and normalized `CURRENT_PHASE.md` identities; all seven governed lifecycle
substitutions; lifecycle, semantic, and source fingerprints; the 68-selector
15/53 split; 38/76 command inventories; the 90% branch/statement no-omit
policy; Git whitespace; timeline append-only status; runtime-residue absence;
clean checkout; and all three preserved failure aggregates.

Candidate 47 preserved the correct ordinary create-once publication sequence:
exclusive same-directory `.pending` creation, complete write, durable flush,
staging identity validation, writer close, no-replace `MOVEFILE_WRITE_THROUGH`
publication, and only then strict final-read identity retention. The
`SharedWriterExpected` capability and all 23 explicit uses remain absent, the
maximum staged path remains 236 characters under the 240-character ceiling,
and the exact 27,746-byte `Test-IrS1EntryContracts` source is correctly pinned
at SHA-256
`D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`.

No Candidate 47 test, doctor, project script, gate, entry path, contract
harness, coordinator, broker, fake backend, child, rehearsal, embedded C#
compiler, or candidate behavior ran during review. Candidate 47 produced no
runtime approval or `PASS_SYNTHETIC` evidence.

## Why Candidate 45 failed

Candidate 45 exposed each create-once final pathname before the bytes were
completely written, durably flushed, and closed, while peer readers explicitly
permitted the live writer. A trusted interleaving could therefore observe an
empty, prefix-only, or pre-flush object and falsely fail the mandatory entry.
Candidate 47 preserves Candidate 46's staged atomic-publication correction to
that defect; its rejection is solely the continuity-metadata P3 above.

## Candidate 48 correction boundary

On October 2, 2026, immediately after the exact rejection and bounded next
action were stated, the user stated exactly: `continue`. Under the user's
standing context-bound instruction, that authorizes only recording this
rejection; correcting the stale `PROJECT_MEMORY.md` freshness date; rotating
the governed current lifecycle to Candidate 48; repinning identities,
fingerprints, the normalized phase template, and compact manifest; preserving
Candidate 47's atomic-publication implementation, corrected security-function
fingerprint, and all three failure aggregates; static/parse-only verification;
Candidate 48 exact freeze; governance and timeline recording; and the evidence
commit.

It creates no acceptance, test, gate, doctor, candidate execution, compiler,
network/source, protected-data, `M:`, dependency/environment, elevation, real
host-security, later-checkpoint, or Tier 1 authority.

## Review method and limitations

The disposition is based exclusively on static, read-only, exact-byte review.
No behavior was executed and no external or irreversible authority was used.
Candidate 48 requires its own fresh independent exact-byte review before any
acceptance decision may be considered.
