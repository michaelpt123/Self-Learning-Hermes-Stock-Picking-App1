> **Superseded by ADR 0011 (September 6, 2026).** This handoff is preserved verbatim as a historical orientation record. It never granted authority, and its Section 1 reading order, Section 13 state table, Section 14 prohibitions, and Section 15 options describe the state at the close of September 5, 2026. Current authorization is in `docs/CURRENT_PHASE.md`; the operating model is in `docs/OPERATING_MODEL.md`. Its Section 17 credential note remains a user action item; the value is not recorded anywhere and must not be searched for. Links are reproduced verbatim and resolve relative to the repository root, not to this directory.

# Market Rotation Intelligence Engine — Comprehensive Claude Code Handoff

**Handoff date:** September 5, 2026  
**Project:** Market Rotation Intelligence Engine (`MRIE`)  
**Exact authorized root:** `C:\Projects\Market Rotation Intelligence Engine`  
**Current branch:** `codex/mrie-phase-3-continuation`  
**Latest committed state before this handoff file:**
`5f511333a66650482fdd10fe4c316afb686dc687`  
**Git state before this handoff file was created:** clean  
**Expected Git state after creation:** only this handoff file is untracked unless
the user separately asks to preserve it in Git  
**Canonical phase:** Phase 3 — Minimal Market-Data Pipeline  
**Active implementation checkpoint:** none  
**Checkpoint 3B:** rejected, unaccepted, and without a replacement candidate

## 1. Controlling instruction to Claude Code

This handoff is a high-density orientation record. It is not operational
authority and does not supersede the repository's canonical governance. If any
statement here differs from a canonical project record, follow the canonical
record—especially `docs/CURRENT_PHASE.md`—and report the discrepancy.

Do not infer permission from historical broad statements such as “do whatever
you need,” from prior successful SSD provisioning, from an earlier one-shot
authorization, or from this handoff. One-shot attempts described below are
consumed and closed. Fresh work that is not already active in
`docs/CURRENT_PHASE.md` requires fresh explicit user authorization.

Before taking any project action, establish that the current working directory
resolves to the exact authorized root and read these files in this order:

1. `AGENTS.md`
2. `docs/PROJECT_MEMORY.md`
3. `docs/CURRENT_PHASE.md`
4. `docs/ARCHITECTURE_BLUEPRINT.md`
5. `docs/PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md`
6. `docs/ROADMAP.md`
7. `docs/timeline/PROJECT_TIMELINE.md`
8. `docs/manifests/phase3b_r4_root_residue_remediation_and_reaudit_authorization.md`
9. `docs/manifests/phase3b_r4_root_residue_remediation_and_reaudit_execution_freeze.md`
10. `docs/manifests/phase3b_r4_root_residue_remediation_and_reaudit_outcome.md`

Then perform only read-only, project-local Git checks to confirm the branch,
HEAD, and worktree. Do not inspect `M:`, host disks, storage providers,
processes, services, registry, Dropbox, protected/history/raw/private
artifacts, sibling projects, or the network merely to orient yourself.

Canonical file identities at the handoff snapshot are:

| Record | Bytes | Lines | SHA-256 |
| --- | ---: | ---: | --- |
| `AGENTS.md` | 52,001 | 256 | `ABDBB529E4650AE2ACC736D3BD55671C8A8F12D74552C59C5CB4572332A8EA71` |
| `docs/PROJECT_MEMORY.md` | 43,319 | 291 | `CF3204D7C8158DC6E632558B17854B94987A9B66F978961BF8600012945E300D` |
| `docs/CURRENT_PHASE.md` | 67,584 | 176 | `9D413F7C81A9C9B4F62D85C2BE249FB2781EA8723C58B039AEC5079CBE4F1637` |
| `docs/PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md` | 48,534 | 737 | `655F6BBB9C1B61A71E641937548672E8A583D08EE7E0AC8457DF71D6F1A76FF7` |
| `docs/timeline/PROJECT_TIMELINE.md` | 121,669 | 752 | `72C416E9210E88BE9981965E1A69D8F0359CB15533FFFF158DC76B73F73C7793` |
| latest R4R execution freeze | 7,613 | 164 | `0EA8D9636F46F81C1A9A63DE9A16041582FD0E5A284B343CDFEE186FA348725F` |
| latest R4R outcome | 4,031 | 88 | `B2560184BE7362F1682D7E73B8A427FC6B45B5367C617F5FD4E2696AB742D18F` |

These hashes identify the snapshot used for this handoff; they are not a
license to rewrite a canonical file merely because its hash later differs.

## 2. Project identity and mission

MRIE is an independent market-research and investment-intelligence platform.
Its central question is:

> Where is investment capital beginning to move before sector leadership
> becomes obvious?

The project must remain technically and operationally isolated from Scout,
Acquisition Intelligence Platform (`AIP`), real-estate projects, “us stock
data app,” other databases, and every other local project. Never read, search,
inspect, import, copy, execute, or reference by filesystem path anything
outside the exact MRIE root unless the user explicitly supplies an attachment
for the current task. Do not inspect `C:\Projects` or sibling folders.

MRIE is decision support, not a trading system. It must not connect to a
brokerage, place trades, or become autonomous trading software. A signal is a
research lead, not a buy/sell instruction.

The initial universe is the 11 major S&P 500 sector ETFs:

- `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`,
  and `XLC`.

The initial cross-asset universe is:

- `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`.

The initial research target is approximately six months of sector-rotation
history: leadership entry/exit, duration, contemporaneous capital movement,
price and relative performance, transition timing, and before/during/after
behavior. The long-term vision is a transparent 0–100 Rotation Score and
separately evaluated 5-, 10-, 20-, and 60-trading-day relative-outperformance
probabilities.

Long term, MRIE may contain three independently auditable engines:

1. **Capital Engine:** where money is moving;
2. **Company Engine:** which companies inside emerging sectors show improving
   fundamentals and other separately governed evidence; and
3. **Management Engine:** which management teams execute exceptionally.

Agreement among engines may strengthen a research lead, but never becomes an
execution instruction.

## 3. Permanent research and data-governance rules

### Flow evidence must remain separated

- **Observed Flow:** directly reported creations, redemptions, subscriptions,
  withdrawals, obligations, or other direct capital-flow observations.
- **Estimated Flow:** documented calculations intended to estimate capital
  movement, such as asset change adjusted for market performance.
- **Demand Proxy:** price, relative strength, volume, breadth, options, or
  similar market behavior that can suggest demand without directly measuring
  dollar flow.

Never label price action or volume as institutional flow without direct
evidence. Never claim that dollars leaving one sector are literally the same
dollars entering another without supporting evidence.

### Point-in-time integrity is mandatory

Every observation and feature must preserve event time, availability time,
retrieval time, source, units, transformation version, and run identity as
appropriate. Use release vintages where revisions matter. Never introduce
look-ahead, target leakage, survivorship bias, or revision leakage. Raw source
evidence is immutable; corrections belong in versioned derived layers.

Rolling features may use only information available at or before their feature
timestamp, while targets begin strictly after it. Model fitting, scaling,
feature selection, and threshold selection must use training data only.
Walk-forward chronological testing is required; random time-series splits are
not acceptable for performance claims.

### Explainability

Facts, derived measures, model estimates, and analyst interpretations must be
distinguishable and traceable. MRIE uses the claim labels `VERIFIED`,
`BELIEVED`, `INFERRED`, `NOT_VERIFIED`, and `DATA_INSUFFICIENT`.

### Machine learning and language models

Begin with deterministic indicators and auditable statistical baselines.
Interpretable models may be evaluated later only after the baselines are
stable. Language models are intended chiefly to extract structured,
timestamped, testable variables from financial text—not to guess prices.
Language-derived features must preserve source identity, prompt, model/version,
schema, timestamps, uncertainty, and point-in-time availability, with human
review for consequential conclusions.

### Political and government-data boundary

Congressional/political-person trading data, political-family tracking,
personality-centered “political trade” modules, and third-party political
trade feeds are excluded. Lobbying is excluded from production scoring unless
a future separately preregistered experiment earns admission. SEC Forms 3/4/5
may only become a later, carefully classified Company Engine input. Official
federal contract awards may only become a later optional Company Engine input.
Economically relevant policy events may be analyzed neutrally by economic
effect, never as personality-based scoring.

## 4. Governing architecture and approved technology

Architecture Blueprint v1.1 is canonical and supersedes v1.0, including its
old phase numbering. `docs/CURRENT_PHASE.md` narrows what may actually be done;
architecture approval alone never authorizes implementation.

The approved foundation includes Python 3.12, a dedicated project-local
`.venv`, `pyproject.toml`, an exact pinned lockfile, DuckDB at
`data\warehouse\mrie.duckdb`, immutable partitioned Parquet raw/bronze,
silver/normalized, and gold/feature layers, pandas, NumPy, PyArrow, Pydantic
Settings with `MRIE_` prefixes, PyYAML, Typer, Rich, pytest, pytest-cov,
selected Hypothesis tests, Ruff, mypy, structured logging, and versioned
database migrations. Only an explicitly active checkpoint may use its allowed
subset.

## 5. Phase history through the current state

### Phase 1 — Reproducible Engineering Foundation

Complete, accepted, and closed.

### Phase 2 — Data Requirements and Source Evaluation

Complete, accepted, and closed. Checkpoints 2A–2D are accepted. The accepted
2D completion-candidate commit is
`4819c78e0edbaaa4e80943e48f8856270d908cfc`.

Phase 2 established:

- end-of-day analysis;
- eventual daily EOD plus weekly-summary delivery;
- a Demand Proxy-first baseline;
- explainable research leads;
- source-neutral contracts;
- a 400-session core-history requirement;
- separate gates for breadth and Estimated Flow; and
- Phase 3 checkpoints 3A–3D.

Yahoo/yfinance is the provisional core EOD price/volume source under ADR 0008,
with unresolved licensing and revised-history limitations explicitly accepted
by the user. Alpha Vantage failed the accepted source gate under its standard
terms. EODHD and Massive/ETF Global vendor replies were still pending in the
canonical record. Vendor follow-up is limited to preserving and evaluating
replies; it is not permission to create accounts, trials, purchases, or make
new source requests.

### Phase 3A — Governed synthetic source foundation

The first 3A candidate and first correction were rejected. The final accepted
second corrective implementation is
`b0a387e4d73de62280d21da4a9eb7fe4b359de87`, supported by final-evidence
commit `64cb63b97ab66b082fae749dae3e8c3238ca75d2`. It was independently approved
and explicitly accepted on August 30, 2026.

It provides the Yahoo/yfinance mapping, network-disabled configuration,
typed/synthetic-only client and parser boundaries, retries, pagination,
manifests, immutable-write machinery, exact `yfinance==1.7.0` and transitive
dependency lock, project-local installation, and adversarial synthetic tests.

### Phase 3B — One historical acquisition, then rejection

The user authorized one governed Yahoo/yfinance initial backfill. The one
command completed for the frozen 19 instruments and exactly 400 sessions
through cutoff `2026-08-28`. The acquired history is labeled
`LATEST_REVISED_HISTORY`; quality state is `WARN`. Every MRIE-received version
must remain immutable.

That access is consumed. No additional Yahoo request, rerun, overlap request,
alternate-provider request, login, automatic retrieval, expanded universe, or
network activity is authorized.

Implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` and evidence commit
`5f5d60c679547fb1f6b4874344ff25caaac5210d` were rejected for a P1 race in
publishing a `COMPLETE` snapshot. Corrective implementation
`8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` and evidence commit
`e43167770224b08466c8d32fe522bb4bd4be071e` were rejected for two P1 and
three P3 findings.

The historical raw evidence remains immutable and access-restricted. Do not
read it, its marker, or private artifacts without fresh explicit authority.
The completed acquisition does not make the rejected candidate acceptable.

## 6. Why Phase 3B became a security/storage problem

The key unresolved P1 is raw-evidence immutability under Windows namespace and
hard-link behavior. A same-volume hard link can provide another pathname to
the same file, so pathname protection alone is insufficient. A separate NTFS
volume supplies an important cross-volume hard-link boundary, but end-to-end
proof also requires a protected ancestor chain, controlled parent ACLs,
surviving-handle analysis, safe role separation, activation/recovery semantics,
and a trusted runtime.

A disposable synthetic fixed-VHDX/NTFS prototype at harness commit
`2365eda2528b53655a7151d6c5bd1aa51545c6cb` ended
`PARTIAL / HOST_PROOF_INCOMPLETE`. An offline reliability/governance pass
reached tested identity `b2b40d9d49d312263bfbe7b8e7b54ff8f41cc990`; ADR 0010 selected a
generation-scoped fixed-VHDX/inner-NTFS architecture, protected activation
event `L`, separated authority, and visible recovery states. A later synthetic
gate ended `FAIL_CLOSED / MODE_RUN_BLOCKED_BEFORE_MUTATION` because a retained
directory handle did not prevent same-account namespace rename through a
Reader-controlled ancestor.

The Stage A protected-namespace audit at corrected implementation
`164a4831a306ef874873baa806bf471a10f39182` ended
`NOT_READY / BROAD_PRINCIPAL_DANGEROUS_ALLOW`: the paths and ACL shapes were
otherwise valid, but broad-principal dangerous mutation authority existed at
`C:\`, `C:\Projects`, and the MRIE root. This drove the protected-root
relocation design.

`docs/PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md` concluded
`CONDITIONALLY_FEASIBLE`. A physically separate internal SSD dedicated to MRIE
was selected as the governing production direction. A same-disk partition was
only `CONDITIONALLY_FEASIBLE_STEADY_STATE`, with
`DATA_INSUFFICIENT_FOR_SHRINK_READINESS`. Two elevated read-only same-disk
preflight attempts were cancelled by Windows/UAC before any child/query:

- `ed5d5af6ced54450af7e69b529959504`; and
- `11c41546728a42e5943169585340559f`.

Both are permanently closed at
`NOT_EXECUTED / UAC_CANCELLED / NO_QUERY / AUTHORITY_CONSUMED`. They did not
authorize later disk work. The later physical-SSD task was separately bounded.

## 7. The dedicated Samsung SSD and what is actually provisioned

The user installed a Samsung 990 PRO 1 TB NVMe SSD in a Dell OptiPlex 5090
Tower. A separately authorized read-only readiness audit uniquely reconciled:

- model: Samsung SSD 990 PRO 1 TB;
- serial: `0025_3845_6141_9547.`;
- unique ID: `eui.0025384561419547`;
- firmware: `8B2QJXD7`;
- exact size: `1,000,204,886,016` bytes;
- GPT disk GUID: `{95efed31-6b17-4f6c-b270-d16290a97db1}`;
- MSR partition GUID: `{f26c9e13-2b4b-4ec3-ab8f-d57eb0ae658c}`;
- Basic Data partition GUID:
  `{73d9852e-d279-4337-8375-6da66d762103}`; and
- permanent volume path:
  `\\?\Volume{73d9852e-d279-4337-8375-6da66d762103}\`.

The exact Samsung was provisioned as GPT, with Windows' standard MSR and one
maximum-size Basic Data partition, NTFS with 4 KiB allocation units, volume
label `MRIE_SECURE`, and drive letter `M:`. Disk 0/`C:` remained the distinct
Windows SATA boot/system disk; a PNY USB device was also a distinct forbidden
target.

The first replacement provisioning run initialized GPT and stopped safely on
the automatically created MSR. A separately authorized continuation completed
the data partition, format, volume-root security, and `M:` assignment, then
stopped because Windows PowerShell's provider rejected child creation through
the valid volume-GUID path.

A separately frozen current-token filesystem-only finish then created:

- `M:\Market Rotation Intelligence Engine`; and
- its no-replace `NONAUTHORITATIVE_CANDIDATE.json` marker.

That finish completed and verified under attempt
`052edb2935aa4ee690a8c28cc1c42bfa`. Its immutable 13,908-byte runtime result
has SHA-256
`008C1A73C2A8043477DDDA7620300DC8999D1C87EB7E422EAA5106BBF36E77DA`;
the 1,133-byte marker has SHA-256
`A460052B34FB257E42327E5788FA9888BB9F47E14ED81BECED117157236A2E18`.

The candidate directory is non-authoritative. No project content was copied
or migrated. `C:\Projects\Market Rotation Intelligence Engine` remains the
sole authoritative root.

## 8. R4 readiness audit and the 56-byte blocker

The user authorized R4, a current-token, non-mutating post-provision readiness
audit. R4 stopped at its first dispositive dedicated-use check.

One preserved non-recursive immediate-child observation through the declared
permanent volume path found:

- the expected `Market Rotation Intelligence Engine` candidate directory;
- normal `System Volume Information`; and
- an unapproved 56-byte regular, non-reparse file named `.dropbox.device` at
  the volume root.

The file's contents were never read. The filename alone was not accepted as
creator proof. Later R4 gates—native identity, aliases, full security state,
candidate marker, and scoped referencing state—were deliberately not run after
the dispositive failure.

The preserved 875-byte JSON observation has SHA-256
`07A4261296700AA4FB9C949D84AEBF8B62B771BB1EFA855F65328289181023D7`.
R4 closed at:

`NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP`

## 9. The reviewed one-shot remediation design

The user later authorized one narrowly scoped remediation attempt:

- identify the source of exactly `M:\.dropbox.device` using metadata only;
- prevent recurrence without reading the blocker, Dropbox configuration,
  databases, executable bytes, command lines, or user content;
- delete only that exact identity-bound 56-byte file;
- verify absence and security postconditions; and
- run one fresh read-only R4 only if remediation fully passed.

The design included a disposable project-local NTFS fixture, never on `M:`, to
prove that the selected handle-bound DACL operation did not rewrite protected
or unprotected child DACLs and to prove specified second-handle sharing
conflicts. The fixture could create only its exact directories and zero-byte
`barrier_target.bin`, with identity-checked leaf-first non-recursive cleanup.

The only permitted host security mutation was one handle-bound, DACL-only
descriptor application to the exact candidate volume-root object. Intended
root-only rights were:

- `SYSTEM`: FullControl;
- `BUILTIN\Administrators`: FullControl; and
- frozen Custodian: mask `0x001200A9` (read/list/traverse, without ordinary
  top-level create rights).

Owner, group, SACL, candidate child DACL/control, and all other child DACLs had
to remain unchanged. Exact process/service/effective-token/scoped-handle scans
for narrowly selected Dropbox/dbx identities had to reconcile before and after
the DACL change and before deletion. Any matching, changed, unknown, or
uninspectable mutation-capable state stopped the attempt.

The attempt was one-shot and pre-consumed before its first fixture or live
query. Its exact attempt ID was:

`942560f44ffa4187ba8d5feff5fef278`

Its exact bound result path was:

`reports\phase3b_r4_root_residue_remediation_942560f44ffa4187ba8d5feff5fef278_runtime_result.json`

## 10. Frozen tooling and verification

The reviewed one-shot implementation was committed as:

`7515dad9fca1dbdbbeb02bfb9f6b58a0bd37f120`

The execution freeze was committed as:

`759550c58bc57426cb4796a9cd1d1c99937148f0`

Important exact identities include:

| Component | Bytes | SHA-256 |
| --- | ---: | --- |
| controller PowerShell | 168,509 | `180661C09EFFED390872C4C79FC3DC014363D3C29A40E285A2373FBFA10C85DE` |
| controller native DLL | 51,200 | `50F9F812431AA3397339C4F0043C14A7102FEF9FED8FA48AD9439E796666A862` |
| launcher PowerShell | 125,406 | `0F272AF6BD84CA370877059940597AAAB58A38B1A53DC07AFF6D53653E6B8FAC` |
| bootstrap native DLL | 17,408 | `81AE717C7A95D0ABACDB925CA0604211F3559FA44C036BBA5160F3037D0C7520` |
| outer Stage 2 | 29,655 | `A35A6F88B146AD94ECF60767371A7C68B73B338A6340F9530EBB4617C911112E` |
| outer invocation descriptor | 18,733 | `A3D4A2D743140CE4E80C4209B0CD4C562F5C314A4CCD36C9B150BD2A5FA956A7` |
| conditional fresh-R4 audit | 144,460 | `DE187D9DE76C064AC938EF768D1FF00E1E3DB824E700FC8AB1B15E05BE7F6C04` |
| R4 storage helper | 26,236 | `0F84CC7DA0BF610B861FD44E96ACC62725872411837DF0205FD00E16FE6014FF` |
| R4 native DLL | 43,520 | `5B6058BA903BE220445C68B39C4063D30D982AE66A836A4162D34201A211AEFE` |

The full file sizes, source hashes, assembly names, MVIDs, exact Stage-1/Stage-2
payload identities, command-line size/hash, and execution-chain contract are in
the execution-freeze manifest. Do not reconstruct them from this summary when
the canonical freeze provides the exact values.

Verification before the run included:

- 91 focused tests passing;
- Ruff formatting/lint passing;
- PowerShell parsing passing;
- controller `Validate` and `SelfTest` passing;
- exact DLL full-name/MVID checks passing;
- exact outer-invocation reconstruction and non-mutating validation passing;
- fixture/result absence and cleanup checks passing; and
- three independent final reviews with no P1, P2, or P3 findings in the frozen
  controller/R4 and launcher/bootstrap boundaries.

No live `M:`/storage or source-process/service query, fixture operation, DACL
change, or deletion had occurred when the freeze was committed.

## 11. Exact result of the one-shot invocation

The frozen invocation ran once under the current non-elevated token. The outer
launcher rebound and matched the committed controller identity and started a
sanitized child, but the required startup attestation was invalid. The child
exited with code `3`. The launcher refused to treat the controller as started
or executed.

Final disposition:

`CLOSED / CONTROLLER_RESULT_ABSENT / MRIE_CONTROLLER_START_NOT_ATTESTED / AUTHORITY_CONSUMED`

Key launcher facts:

- `mode=Run`;
- `status=CONTROLLER_RESULT_ABSENT`;
- `failure_code=MRIE_CONTROLLER_START_NOT_ATTESTED`;
- expected and observed controller hash/size matched;
- `startup_attestation_valid=false`;
- `executed_in_memory=false`;
- child `started=true`, `exit_code=3`;
- child stdout: 3,404 bytes, SHA-256
  `5CDDC818544B51221A433E63CCD8DEDCC30459E84687539419258F8A402E6B38`;
- child stderr: 793 bytes, SHA-256
  `F3A4858DF1CE081EF5AD7BF3AD686DDC1CA4EB39497D27D4828BD0A0D56167AF`;
- the exact bound result was absent before and after the child;
- result-read count was zero;
- the child did not reopen the controller path; and
- no timeout/process control, network, elevation, migration, or cutover
  occurred.

The outer host visibly emitted two `System.Threading.Tasks.VoidTaskResult`
lines before the launcher JSON. They were not an authenticated controller
attestation or result. This is potentially relevant to a future offline
diagnosis, but no root cause has been established. Do not convert that clue
into a claim without proving the exact dataflow in the committed launcher and
tests.

Because authenticated controller execution never began and no controller
result existed:

- no disposable fixture operation ran;
- no live Samsung/`M:` target query ran;
- no source process/service query ran;
- no DACL change was attempted;
- `.dropbox.device` was not deleted;
- no post-remediation verification ran; and
- no fresh R4 ran.

The SSD did not “fail.” The safety wrapper stopped before allowing the
remediation controller to touch or inspect it. The last evidence-backed
candidate-readiness state remains the earlier R4 result:

`NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP`

The blocker was not deleted by this attempt. Its current live presence was not
re-queried after the failed startup, so preserve the distinction between the
last observation and a new current-state claim.

The exact outcome record is committed at:

`5f511333a66650482fdd10fe4c316afb686dc687`

## 12. Recent Git history that matters most

Newest first:

- `5f511333a66650482fdd10fe4c316afb686dc687` — preserve one-shot residue
  remediation outcome;
- `759550c58bc57426cb4796a9cd1d1c99937148f0` — arm one-shot remediation
  freeze;
- `7515dad9fca1dbdbbeb02bfb9f6b58a0bd37f120` — preserve reviewed one-shot
  tooling;
- `d529df58e8612c358b27291b5bdda2dc0af69e7c` — finalize remediation
  governance;
- `c1c5c9d03117877b81e2b2164a1a55e965dca88f` — close remediation race
  gates;
- `c674122c013b6685a39792a2b70c6b3a2e08668b` — authorize exact root-residue
  remediation;
- `bc777c549166a6749c94707f89b918724c5d1c7d` — record R4 early-stop
  outcome;
- `c7d1b63e05066ce1992d311caf3f1e74d7b10d21` — authorize R4 readiness
  audit;
- `e67ff20f7c409a1020afbc23e645e913da7678ba` — record completed SSD
  candidate root;
- `2817c7f9e4a47010c5beb67c5ff866f7613c2847` — arm candidate-root finish;
- `23fdbbe20875d72b4b5878b0b7e4ac366d4ba62b` — authorize candidate-root
  finish; and
- `bce5eac187944ac48e44d20fe3a6e58cd87404dd` — freeze candidate-root
  finish.

The older handoff commit
`6e2f40f49976add473df36cfd64a750ad571fb70` exists in history but is not the
current state. Do not reset or anchor work to it.

## 13. Current operational truth

| Question | Current answer |
| --- | --- |
| What phase is canonical? | Phase 3 — Minimal Market-Data Pipeline |
| Is an implementation checkpoint active? | No |
| Is Checkpoint 3B accepted? | No; rejected and unaccepted |
| Does a replacement candidate exist? | No |
| Is the historical Yahoo backfill repeatable under current authority? | No; its one access is consumed |
| Is the separate SSD provisioned? | Yes, as a non-authoritative protected candidate destination |
| Is the candidate authoritative? | No |
| Was project content migrated or cut over? | No |
| What is the last R4 disposition? | `NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP` |
| Was `.dropbox.device` deleted? | No deletion was attempted by the consumed remediation run |
| Did fresh R4 run? | No |
| Can the consumed attempt be replayed? | No |
| Is further live inspection authorized? | No |
| Is a corrected launcher run authorized? | No |
| Is R5 authorized? | No |
| Are migration, cutover, Stage B, or later checkpoints authorized? | No |
| Does this handoff grant authority? | No |

## 14. Current prohibited actions

Unless `docs/CURRENT_PHASE.md` is changed by a fresh explicit user decision,
do not:

- retry or replay attempt `942560f44ffa4187ba8d5feff5fef278`;
- invoke a corrected, alternate, or reconstructed launcher;
- query or enumerate `M:` or its permanent volume path;
- inspect host disks, partitions, storage providers, BitLocker, health,
  reliability, or volume metadata;
- inspect or control Dropbox/dbx processes, services, configuration, registry,
  startup, databases, binaries, command lines, or user content;
- read `.dropbox.device` contents;
- delete any file;
- change any ACL, owner, group, SACL, security descriptor, drive letter,
  partition, format, label, or storage configuration;
- read historical raw evidence, markers, or private artifacts;
- use the network or contact a market-data source;
- access another local project;
- migrate, copy, cut over, quarantine, or dispose of the current root;
- begin R5, Stage B, Checkpoint 3C/3D, or a later phase;
- create or claim a Checkpoint 3B replacement candidate; or
- connect to a brokerage or execute a trade.

Routine read-only inspection of canonical project-local documentation and Git
metadata is appropriate for orientation. Source-code diagnosis, edits, tests,
new evidence files, commits, or any host observation must still be checked
against current authority and the user's latest explicit request.

## 15. Safest future decision options

No option below is active merely because it is described here.

### Option A — Stop and preserve state

This is currently the safest and cheapest choice. The repository contains the
reviewed tooling, immutable freeze, and exact closed outcome. Nothing on the
SSD was changed by the failed attempt.

### Option B — Fresh project-local read-only failure analysis

If the user explicitly authorizes it, inspect only committed project-local
launcher/bootstrap/controller sources, tests, freeze, and outcome. The goal
would be to explain exactly why startup attestation failed and why the outer
host emitted `System.Threading.Tasks.VoidTaskResult`. Do not query `M:`,
processes, services, disks, or network during this analysis. Do not edit or
construct a rerunnable payload unless that is separately requested.

Recommended model/effort: GPT-5.6 Sol, High.

### Option C — Design and review corrected tooling, without execution

This would require a fresh user authorization defining exact project-local
scope. It should preserve the closed attempt and result namespace, assign a
new attempt ID and result path, add a regression that reproduces the precise
startup-attestation failure, and obtain fresh independent review. Design
approval would still not authorize a live run.

Recommended model/effort: GPT-5.6 Sol, High or Ultra depending on whether
security-critical launcher bytes are being frozen.

### Option D — A new live security-critical attempt

This is not authorized. If the user later chooses it, require a separately
reviewed exact-byte implementation, clean gate, immutable execution freeze,
new one-shot attempt ID, exact target/result bindings, pre-consumption before
any fixture or live query, and fresh explicit execution authority. Never reuse
the consumed attempt or infer authority from earlier broad statements.

Recommended model/effort: GPT-5.6 Sol, Ultra.

## 16. User communication and cost preferences

The user prefers every reply to begin with an America/New_York timestamp and a
model/reasoning recommendation. Use concise, non-technical explanations first,
then exact technical evidence only where it materially helps.

At this handoff, the user reported only 7% weekly usage remaining until
September 9, 2026. Conserve usage: do not repeat settled history unnecessarily,
do not launch speculative multi-agent reviews, and do not run broad test suites
or verbose inspections unless they are required and authorized. For simple
status, documentation, or Git-only work, use a lower-cost effort. For
project-local read-only design/governance analysis, recommend GPT-5.6 Sol High.
Use Ultra for any newly authorized security-critical execution, disk/security
mutation, migration, or final exact-byte review.

The user is frustrated by repeated fail-closed attempts and high reasoning
cost. Be direct: the latest failure was in the execution wrapper's startup
attestation, not evidence that the new Samsung SSD is defective.

## 17. Sensitive credential note

A brokerage credential was exposed in prior tool output. No known project
artifact retained its value. Do not search for, repeat, log, or preserve it.
The user should rotate it outside this workflow. This incident does not
authorize brokerage access or any credential inspection.

## 18. First response Claude should give the user

After reading and verifying the canonical records, explain concisely:

1. MRIE is still in Phase 3 and Checkpoint 3B remains rejected;
2. the separate Samsung SSD is provisioned only as a non-authoritative
   candidate destination;
3. R4 last stopped on an unapproved 56-byte root file;
4. the reviewed one-shot remediation never reached controller execution, so it
   changed nothing and did not rerun R4;
5. that attempt is permanently consumed and cannot be retried; and
6. the safest next choice is either to preserve state or explicitly authorize
   a project-local read-only diagnosis of the startup-attestation failure.

Do not ask the user to re-explain the hardware, the R4 blocker, or the failed
attempt. Do not claim the blocker is currently present based on a fresh query;
say it was last observed by R4 and was not deleted by the failed run.

## 19. Final continuity statement

MRIE's immediate technical problem is not market modeling and not SSD hardware
compatibility. It is completing a provably safe protected-namespace and trusted
runtime path that can close the historical raw-evidence hard-link P1 without
weakening traceability or risking the wrong storage object. The dedicated SSD
and non-authoritative candidate root are provisioned, but post-provision R4 did
not pass. The sole authorized remediation attempt then failed closed before
controller execution. Therefore the correct current state is preservation,
not retry, migration, cutover, or Checkpoint 3B acceptance.
