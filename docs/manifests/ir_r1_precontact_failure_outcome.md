# IR-R1 Live Retrieval — Pre-Contact Failure Outcome

**Outcome date:** September 8, 2026

**Checkpoint:** `IR-R1 — Governed Incremental Refresh Live Retrieval`

**Disposition:** `NOT_EXECUTED / PRECONTACT_SOURCE_RUNTIME_VALIDATION_DEFECT / NO_CONTACT / AUTHORITY_NOT_CONSUMED`

**Rejected implementation:** `d96a427758a5f847d2b1ca1810d2e7779116d98b`

**Approval/governance commit:** `614bcc8e930ea29047c1ebd68d5be693a1e29623`

**Authorization-record commit:** `60a674d46f756ce4556737a8aeb99db7ee44ece4`
**Rejected execution-scope SHA-256:** `24F787B59A780990650E57B800B1356188183B7445E3E8CB1B4B2D79832617F9`

## Executive result

The user explicitly authorized the exact reviewed 19-symbol Yahoo retrieval through cutoff `2026-09-04`, run ID `ir-r1-vintage-20260904`, and destination `data/raw/yahoo`. The exact authority and runtime records were created, verified, and committed. Two launcher invocations then stopped before the MRIE retrieval execution path and before any possible Yahoo contact.

The first invocation stopped at the predependency source-tree guard because 52 old, generated, Git-ignored CPython bytecode files existed under six `src/mrie/**/__pycache__` directories. The immutable IR-R1 attempt-ledger namespace did not exist, so authority remained unconsumed. Two independent read-only reviews approved removing only those generated files and their empty directories. The cleanup completed with zero tracked-file change, zero remaining bytecode shadow, unchanged frozen hashes, a clean worktree, and continued absence of the IR-R1 attempt ledger.

The permitted pre-contact retry passed the initial runtime attestation, then stopped at the second source-runtime validation. A real-runtime reproduction identified a deterministic launcher defect: the fully attested DuckDB 1.5.5 native extension creates `_duckdb._sqltypes` and `_duckdb._func` directly during native initialization. Both child module objects share the exact retained `_duckdb.cp312-win_amd64.pyd` origin but, by design, have no `ModuleSpec`, loader, package, or independent module attestation. The frozen validator rejected them unconditionally. This was a reviewed-code/test-coverage defect, not runtime drift.

The unchanged frozen launcher must not be invoked again. A correction changes the launcher hash, command identity, implementation surface, implementation commit, and execution-scope hash. The user's exact grant names the rejected implementation and scope, so it cannot authorize corrected bytes. A corrected replacement requires a complete offline gate, a new exact freeze, fresh independent exact-byte review, and fresh explicit user authorization before any live execution.

## Exact preserved record set

The four canonical JSON records were moved byte-for-byte into [`archive/ir_r1_precontact_d96a427/`](archive/ir_r1_precontact_d96a427/) so the rejected attempt remains immutable while the canonical paths are vacated for a later replacement proposal.

| Preserved record | Bytes | SHA-256 |
| --- | ---: | --- |
| `ir_r1_live_retrieval_freeze.json` | 17,871 | `3E31EE62032DF8DC7547E25862E993A88876BC0E4BD37673D702B6DC204D892D` |
| `ir_r1_independent_review.json` | 607 | `1F83DBF6A0B4AA9A04CA91C347ED1AF0C18CEF32B2E586AEF662BCF0953DD513` |
| `ir_r1_user_authorization.json` | 392 | `C4541AF0EA9EC691B54C5E7160E72CC6DFBAE31A63772D5B105DB124E438D673` |
| `ir_r1_runtime_authority.json` | 8,080 | `9A03A5DBF49EED873413298532006D9980B338FB09BB6C847E12086981D8A925` |

Other frozen identities remained unchanged through both stops:

- launcher: 143,202 bytes; SHA-256 `A98611161E3D5A7EEA250E8FAEB8C2241DBABC50567364C1FB619A70DBE58DDE`;
- implementation surface: 301 files; SHA-256 `CC880740E7BDF6A9DF9C84F1A023C2FB6A97AF82FB69792A8941E079A023CD77`;
- exact command: 3,743 UTF-8 characters; SHA-256 `B48ECB92140EAE833BBAB9E0765450AC00227EBD823E6366B8DD9A95749CCAD1`;
- dependency runtime: 13,809 files; inventory SHA-256 `3B362CFE474F305FE9D481E229FE1225BCF80F4D6704E4F581A333F5E882EAF0`;
- Python executable SHA-256 `0B471133E110CFB53A061CAD528CE8E517D7B9AC41A0A396C39AD795A487FC14`;
- Python runtime identity SHA-256 `872B798BB7A5F8658BFD4D0BF2ED882D60C97C520941C8259B4F2E8031299456`; and
- frozen `docs/CURRENT_PHASE.md`: 78,080 bytes; SHA-256 `919A749FD1545D2E32F8F60E606C61505D9F70807620663E5B32AE942D745BD8`.

## Invocation chronology

### Invocation 1 — source-tree bytecode shadow

- wrapper reserved: `2026-09-08T20:38:46.5125772Z`;
- launcher reserved: `2026-09-08T20:38:46.8244279Z`;
- launcher terminal: `2026-09-08T20:39:11.9724632Z`;
- terminal stage: `PREDEPENDENCY_GOVERNANCE`;
- terminal reason: `PREDEPENDENCY_GOVERNANCE_CONTROLLED_EXIT`;
- child exit: `1`;
- execution-entered marker: absent; and
- attempt-ledger namespace: absent.

The reviewed cleanup removed exactly 52 ignored `*.cpython-312.pyc` files from six exact, non-reparse `__pycache__` directories. No `.pyc` was tracked. Each file was deleted individually by literal path; only the six then-empty cache directories were removed non-recursively. Post-cleanup verification found zero bytecode files, zero cache directories, no tracked change, and no contact ledger.

### Invocation 2 — native dependency pseudo-module incompatibility

- wrapper reserved: `2026-09-08T20:50:25.3072353Z`;
- launcher reserved: `2026-09-08T20:50:25.5609596Z`;
- initial runtime-attested marker: `2026-09-08T20:50:52.7015289Z`;
- launcher terminal: `2026-09-08T20:50:54.1108985Z`;
- terminal stage: `SOURCE_RUNTIME_VALIDATION`;
- terminal reason: `SOURCE_RUNTIME_VALIDATION_CONTROLLED_EXIT`;
- `RUNTIME_AUTHORITY`, `SETTINGS`, `SOURCE_PERMIT`, and `EXECUTION_ENTERED`: not reached;
- child exit: `1`; and
- attempt-ledger namespace: absent.

The exact DuckDB native origin is `.venv/Lib/site-packages/_duckdb.cp312-win_amd64.pyd`, 37,374,464 bytes, SHA-256 `9715210762BB4F61B699B0D3D181862934CE3946F6A38E797C83B21AA1A78BBF`. The attested `_duckdb` parent loads through `_VerifiedDependencyLoader`. During its verified native execution it creates two distinct direct child module objects:

| `sys.modules` key | Parent attribute identity | `__file__` | `__spec__` | `__loader__` | `__package__` |
| --- | --- | --- | --- | --- | --- | --- |
| `_duckdb._sqltypes` | exact | exact parent `.pyd` | `None` | `None` | `None` |
| `_duckdb._func` | exact | exact parent `.pyd` | `None` | `None` | `None` |

The prior synthetic loader test used only a pure-Python dependency and did not exercise native-extension-created child modules.

## Authoritative contact and consumption reconciliation

The only authoritative contact evidence is the immutable adapter-attempt/egress ledger. The exact required path `data/raw/yahoo/attempt-ledgers/ir-r1-vintage-20260904` was absent after each invocation and remains absent. Therefore:

| Measure | Count/state |
| --- | ---: |
| adapter reservations | 0 |
| adapter outcomes | 0 |
| HTTP egress reservations | 0 |
| `NO_CONTACT` dispositions | 0 |
| `CONTACTED` dispositions | 0 |
| `CONTACT_POSSIBLE` dispositions | 0 |
| attempt-ledger summary | absent |
| authority | `AUTHORIZED_BUT_UNCONSUMED_THEN_SCOPE_REJECTED` |

The wrapper/controller/launcher diagnostics corroborate stage order but are not contact evidence. All 17 diagnostic JSON files are preserved byte-for-byte under [`archive/ir_r1_precontact_d96a427/runtime-diagnostics/`](archive/ir_r1_precontact_d96a427/runtime-diagnostics/).

## Independent review dispositions

- First-stop authority audit: `ZERO_P1 / ONE_P2 / ONE_P3`; the P2 was the missed real source-tree bytecode precondition and the P3 was the generic, nondeterministic offending-path diagnostic. The scoped generated-cache cleanup and pre-contact retry were approved.
- First-stop cleanup review: `APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3` for the exact 52-file, six-directory cleanup procedure.
- Second-stop final review: `REJECT CURRENT FROZEN LAUNCHER / ONE_P1 / ONE_P2 / ZERO_P3`. P1 is the deterministic native pseudo-module incompatibility. P2 is the insufficient bounded failure detail in the runtime diagnostic journal.
- Separate forensic review independently reproduced the same two offenders, zero-contact disposition, unconsumed authority, and need for a changed scope plus fresh authorization.

## Required correction gate

The replacement must:

1. record native-extension-created direct child modules by object identity during exact retained parent-loader execution;
2. admit only a newly created, identifier-safe direct child whose key/name, parent attribute, exact retained binary origin, empty spec/loader/package metadata, parent identity, and parent attestation all continue to reconcile;
3. reject preseeded, replaced, deleted, renamed, wrong-origin, nested, or unattested-parent pseudo-modules;
4. preserve the full normal dependency-loader rule for every ordinary module;
5. record bounded, project-relative offending module/path detail without relying on child stderr;
6. exercise the real installed DuckDB runtime and adversarial synthetic cases offline;
7. pass the complete project gate and same-entry-point no-contact rehearsal; and
8. produce a new exact freeze, implementation commit/surface, command/scope identity, review bundle, and fresh independent approval before another user authorization is requested.

## Continuing boundary

No Yahoo/source contact, second vintage, new raw response, request/source/quality/snapshot manifest, or live inventory was created. No raw or private payload content was read during diagnosis. No dependency, host, storage, security, `M:`, migration, IR-A1, Checkpoint 3C, Phase 6+, brokerage, recommendation, order, or trade action occurred. The old `2026-09-04` scope becomes stale after September 8, 2026 under its frozen freshness rule. The archived authorization is unconsumed but retired and supplies no authority for changed bytes or a third invocation of the rejected command.
