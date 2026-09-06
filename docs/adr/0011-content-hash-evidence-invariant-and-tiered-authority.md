# ADR 0011 — Content-Hash Evidence Invariant, Historical Snapshot Admission, and Tiered Operational Authority

**Status:** Accepted by explicit user governance decision

**Date:** September 6, 2026

**Supersedes in part:** the continuous unique-link publication requirement of ADR 0010 for the authorized root; the "no remediation / no research" stop states recorded in `CURRENT_PHASE.md` through September 5, 2026

**Does not supersede:** `mrie.contracts.v1`, `mrie.quality.v1`, ADR 0008's required controls, or any permanent rule in `AGENTS.md` sections 1–12

## Context

On August 31, 2026 the fresh independent review of the Checkpoint 3B corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` recorded a P1: a same-volume hard link could be added to an already validated raw evidence file between final validation and the native `COMPLETE` snapshot commit, so the published link-count claim could be false at commit time. The review stated that "weakening the unique-link invariant ... would require a separate explicit governance decision" ([`../manifests/phase3b_fresh_review_rejection.md`](../manifests/phase3b_fresh_review_rejection.md), lines 32 and 50). This ADR is that decision.

Between August 31 and September 5, 2026 the project pursued filesystem-level enforcement instead: a VHDX prototype (ADR 0009, `PARTIAL / HOST_PROOF_INCOMPLETE`), the sealed-evidence production model and its synthetic gate (ADR 0010, `FAIL_CLOSED / MODE_RUN_BLOCKED_BEFORE_MUTATION`), a protected-namespace audit (`NOT_READY / BROAD_PRINCIPAL_DANGEROUS_ALLOW`), a whole-project relocation design, two elevated same-disk preflights (both `UAC_CANCELLED`), purchase and provisioning of a dedicated Samsung 990 PRO 1 TB NVMe SSD as `MRIE_SECURE` at `M:` with a non-authoritative candidate root, a post-provision readiness audit (`NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP` on a 56-byte `.dropbox.device` file), and a one-shot residue remediation whose launcher stopped before the controller could be attested (`CONTROLLER_RESULT_ABSENT / MRIE_CONTROLLER_START_NOT_ATTESTED`). Of 18 executed attempts, 9 ended in tooling defects or UAC failures and 7 of those consumed one-shot authority. Roughly 77 of the project's 112 commits and the large majority of lines added since August 31 belong to this track. No research code exists.

Two verified facts drove this decision:

1. **The threat model already trusts every principal present on this host.** ADR 0010 (lines 66–75) and the relocation design (lines 526–537) exclude Administrator, `SYSTEM`, kernel, the trusted Custodian/Sealer, and physical or offline access, and state that if the everyday interactive SID is the Custodian, every process under that SID is trusted. The untrusted "Reader" the design defends against is a set of disposable local accounts that a future Stage B would create; the user never authorized creating them. The as-provisioned `M:` state therefore protects against neither a hostile second account (none exists) nor same-SID processes (explicitly disclaimed). The user's declaration that the entire computer is dedicated to MRIE remains `USER_DECLARED`; third-party software (Dropbox) is present on the host.
2. **A hard-link alias cannot change bytes.** The accepted contracts require raw immutability as a property and hash validity before use (`contracts/v1/DATA_QUALITY_RULES.md` §9–10, `PHASE_3_SPECIFICATION.md` lines 220–224); no accepted contract mentions hard links or link counts. Every published raw artifact is content-addressed, written create-once, and re-verifiable byte-for-byte against its manifest (`src/mrie/sources/storage.py` `verify`, `src/mrie/sources/manifests.py` verification). Any later byte change through an alias is detected by hash. The historical publication nevertheless cannot be retroactively proven linearizable (`PHASE3B_FILESYSTEM_IMMUTABILITY_FEASIBILITY.md` line 94); that limitation is carried forward, not erased.

The review passes that informed this decision also found: no backup, Git remote, or bundle of the raw evidence, warehouse, or history exists; the full `scripts/check.ps1` / `scripts/security_check.ps1` gate has not run since September 1 and cannot currently pass (three tracked native DLLs are not UTF-8 and fail the tracked-file scanner; the security gate requires branch `main`); and the residue-remediation failure is unrecoverable from repository evidence because the launcher hashed and discarded the child's diagnostic output.

## Decisions

### 1. Evidence-integrity invariant for the authorized root

For `C:\Projects\Market Rotation Intelligence Engine`, raw-evidence immutability is defined as:

- content-addressed storage (SHA-256 identity paths) with create-once (`CREATE_NEW`) writes and no overwrite;
- retained-handle identity, size, and type checks during publication; and
- read-time re-verification of every payload and manifest against its recorded SHA-256 and byte count before use.

`nlink == 1` is retained unchanged as a **point-in-time fail-closed validation** at every existing enforcement point (`src/mrie/paths.py` lines 724–730 and 1235; `src/mrie/sources/storage.py` line 210; `src/mrie/warehouse.py` line 248; `src/mrie/sources/manifests.py` line 962) and is reported as a diagnostic. The requirement that it be **continuously** enforced from final validation through `COMPLETE` commit is withdrawn for the authorized root.

`mrie evidence verify` (Decision 6) is a new diagnostic path that does not call the fail-closed inventory or verification routines; those routines remain fail-closed. An observed `nlink != 1` is therefore reported as a `WARN` diagnostic by the verifier but still blocks silver publication and every governed read of the affected file until a separate governance record disposes of it.

The residual risk — that a process running under the same trusted SID adds a hard-link alias inside the validation-to-commit window — is accepted and labeled `BELIEVED` immaterial and `NOT_VERIFIED`. The historical Checkpoint 3B publication remains `PUBLICATION_NOT_PROVEN_LINEARIZABLE`.

The two comments at `src/mrie/paths.py` lines 697 and 905 that describe share mode `0` as excluding hard-link operations are incorrect per the August 31 probes and will be corrected as comment-only changes; runtime behavior is unchanged.

### 2. Admission of the historical Checkpoint 3B snapshot as research input

The `COMPLETE` snapshot `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` (snapshot-manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`; run `c3b-20260828-20260831t023624z-8bcd4e003943`; acquisition code identity `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`; 62-file, 918,622-byte raw inventory with aggregate SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`; 19 instruments × 400 XNYS sessions, `2025-01-27` through cutoff `2026-08-28`) is admitted as MRIE's governed research input with these labels carried on every derived record and report:

`UNSEALED_HISTORICAL_EVIDENCE`, `LATEST_REVISED_HISTORY`, `AVAILABILITY_INFERRED` (availability time equals the retrieval time; decision-eligible only from `2026-08-31T02:39:26Z`), `REVISION_UNKNOWN` (single vintage), `LICENSING_UNKNOWN`, `CAPITAL_GAINS_DATA_INSUFFICIENT`, and `PUBLICATION_NOT_PROVEN_LINEARIZABLE`.

Checkpoint 3B's implementation candidates remain rejected as code; no acceptance of `8bcd4e0…` or `8d77d89…` as a checkpoint deliverable is implied. Checkpoint 3B is closed as **"candidate rejected, evidence admitted."** MRIE code and tests are authorized (Tier 2) to read `data/raw/yahoo` for verification, normalization, and research. Raw bytes remain immutable; no rewrite, deletion, marker removal, or re-acquisition is authorized.

Consequences the user accepts: no `VERIFIED` point-in-time claim can be made from this snapshot; the first research artifacts are descriptive revised-history reconstructions labeled `INFERRED` at best; ADR 0008 control 9 (revision sensitivity) cannot be tested until a second governed vintage exists, so conclusions remain un-promoted until then.

### 3. Licensing reading for derived research

ADR 0008 line 21 records the user's acceptance of licensing uncertainty for "local raw retention, backups, and continued private research use." That acceptance is read to cover project-local silver/gold normalization, feature computation, and Markdown reports derived from the admitted snapshot, provided they are never redistributed outside the project and every derived row and report carries `LICENSING_UNKNOWN`. This is a project-risk acceptance, not a legal determination, and does not waive `contracts/v1/DATA_QUALITY_RULES.md` §4 rule 11 for any other source.

### 4. Storage and relocation track parked

- ADR 0010 is narrowed to an **optional future sealed-evidence layer**. It is no longer a prerequisite for Checkpoint 3B disposition, Checkpoint 3D, Phase 4, or Phase 5. Its mandatory property 1 (continuous unique link) applies only inside a sealed generation if one is ever built.
- The `M:` volume (`MRIE_SECURE`, volume GUID `{73d9852e-d279-4337-8375-6da66d762103}`, Samsung unique ID `eui.0025384561419547`) remains a `NONAUTHORITATIVE` candidate. Its last readiness disposition is `NOT_READY / UNAPPROVED_VOLUME_ROOT_ENTRY / EARLY_STOP`; the blocker's current presence has not been re-queried. `C:\Projects\Market Rotation Intelligence Engine` remains sole authority.
- Stage B distinct principals, VHDX host proof, R5–R11 (trusted runtime, migration, cutover, source disposition), and any residue-remediation rerun are **parked**, not closed. The frozen tooling is preserved at its recorded hashes and archived out of the maintained tree (Decision 8); no attempt is authorized.
- Re-entry condition: a new ADR after (a) the first Phase 5 report exists and (b) a second governed source vintage retrieval is separately authorized — the only data a sealed layer could ever protect by proof.

### 5. Tiered operational authority

The per-attempt one-shot / `AUTHORITY_CONSUMED` regime is replaced by the three-tier model defined in [`../OPERATING_MODEL.md`](../OPERATING_MODEL.md):

- **Tier 1 — irreversible or external:** network or source requests; purchases, accounts, credentials; ACL, owner, SACL, disk, partition, volume, VHDX, or elevation actions; any read, write, or query on `M:` or any path outside the authorized root (including copying evidence to the authorized external backup destination); deletion or rewrite of raw evidence; migration or cutover. Explicit per-action user authority; consumed only at the first external or irreversible contact; a fixture rehearsal of the same entry point is mandatory before any live authorization; an authorization plus outcome record per action.
- **Tier 2 — project-local and reversible:** reading any project-local file including `data/raw/yahoo` (`data/private` only under `docs/portfolio/README.md`, never from research code); writing under `data/silver`, `data/gold`, `data/manifests`, `reports`, `logs`, and in-root `backups` staging; disposable fixtures under `reports`; running tests and `scripts/check.ps1`. Standing authority under the active checkpoint, retry permitted, outcomes folded into the checkpoint completion record plus a timeline line when state materially changes.
- **Tier 3 — offline code, tests, and documentation** inside the active checkpoint: the normal `scripts/check.ps1` gate.

Tooling failure, preflight failure, or UAC cancellation before external or irreversible contact **never** consumes authority. Independent review is required at checkpoint acceptance and before any Tier 1 action. Tiers are defined by effect, not by tool; when unsure, treat an action as Tier 1.

### 6. Research Slice 1 — one sequenced authorization

The following is authorized as one sequenced checkpoint under Tier 2/3, each stage passing the full `scripts/check.ps1` gate (statement and branch coverage ≥ 90%, Ruff, strict mypy):

- **6a — Evidence verification:** `mrie evidence verify` re-hashes all 62 raw files, recomputes the aggregate digest per the documented rule, compares against `E7D60135…` and `4CD1702F…`, and reports any `nlink != 1` as a `WARN` diagnostic; a `raw.inventory` doctor check.
- **6b — Checkpoint 3D-minimal:** a public offline `parse_yahoo_chart_v8(payload, request) -> ParsedHistory` refactored from the existing validators; a silver layer emitting `mrie.observation.v1` long records to Parquet under `data/silver/<snapshot_id>/` with silver run, quality, and snapshot manifests bound to `parent_snapshot_id`; conservative availability rule `availability_time := retrieval_time` with `AVAILABILITY_INFERRED`; deterministic observation, revision, and source-record identities from content hash and governed fields; `transformation_version mrie.silver.yfinance.v1`; all admission labels carried forward. No Migration 2, no Checkpoint 3C, no network.
- **6c — Phase 4 price/volume-only baseline:** return, relative strength versus `SPY`, and volume participation per lookback with explicit formula, lookback, lag, missing-data rule, and version metadata; per-session ranks; leadership states with hysteresis and persistence; episodes and handoffs per Blueprint §11–14; breadth and flow sub-scores fixed `DATA_INSUFFICIENT` with tested abstention.
- **6d — Phase 5 Markdown transition report** with the mandatory header (market date, data cutoff `2026-08-28`, decision-eligible `2026-08-31T02:39:26Z`, data-health `WARN`, `LATEST_REVISED_HISTORY`, licensing `UNKNOWN`, revision sensitivity untested, "not a trade recommendation"), separated Demand Proxy tables, leadership table, transition ledger, explicit `DATA_INSUFFICIENT` breadth and flow sections, run manifest, and SHA-256.
- **6e — Closure:** completion record, one review bundle, one bounded independent review briefed on this ADR's changed acceptance criteria, explicit user acceptance, `CURRENT_PHASE.md` and timeline update.

Phase 4 parameters are **pre-registered before any research data is examined** (the Phase 4 row of `PROJECT_COMPLETION_PLAN.md`, the "Indicator definitions and thresholds" user gate) as policy `mrie.phase4_baseline.v1`: lookbacks 20, 60, and 120 sessions; decision time 21:00 America/New_York on session T using closes through T; relative strength = change in ln(sector adjusted close ÷ `SPY` adjusted close) over the lookback; volume participation = 20-session volume ÷ trailing 120-session median; leadership entry when composite rank ≤ 3 and exit when rank ≥ 6; 5-session persistence; co-leadership within 0.25 standard deviations of the leader; ties broken by universe order; warm-up states `NOT_EVALUATED`. Later changes create policy v2; v1 is not tuned after inspection of results.

### 7. Backup with recovery test

One hash-verified backup copy of `data/raw/yahoo`, `data/warehouse/mrie.duckdb`, the local review bundles, and a `git bundle --all` of the repository is authorized to a user-named destination (originally an external or second physical disk; amended below). The copy is written once into a dated directory, re-hashed to the recorded aggregate digest, and recovery-tested by cloning the bundle and re-verifying the copy (Blueprint §28). It is labeled `EVIDENCE_BACKUP_COPY / NONAUTHORITATIVE`; it is not a `SEALED_REPLICA` and does not advance the hard-link finding. Because it writes outside the authorized root, the backup is a **Tier 1** action: it requires its own authorization record naming the exact destination path, an executed fixture rehearsal of the copy/verify/recovery tool against a disposable in-root target, independent review before execution, and an outcome record. Cloud-synchronized folders are not the destination; `data/private` is excluded unless the user separately says otherwise.

**Amendment, September 6, 2026 (later the same day).** After this ADR was recorded, the user explicitly directed that the backup be placed on the `MRIE_SECURE` volume at `M:`. That instruction is a fresh, explicit `M:` authorization and changes the volume's recorded role: `M:` is now the designated backup medium while remaining a `NONAUTHORITATIVE` candidate root. The destination is `M:\Market Rotation Intelligence Engine\backups\<run-id>\`, beneath the protected candidate directory and never at the volume root. The Tier 1 requirements above apply unchanged: an authorization record naming that exact path, an executed fixture rehearsal against a disposable in-root target, independent review, one copy-once execution, and an outcome record. The same authorization covers the bounded read-only identity check needed before writing (volume file system, label, health, and unique ID; the partition and GPT disk GUIDs read through the Storage module; candidate directory presence; candidate marker size and hash) and nothing else on `M:`: no ACL, owner, or attribute change; no deletion; no action on the `.dropbox.device` residue; no migration or cutover; no change to the candidate marker. The copy remains `EVIDENCE_BACKUP_COPY / NONAUTHORITATIVE`, is not a `SEALED_REPLICA`, is excluded from runtime fallback and publication, and does not advance the hard-link finding or the parked relocation track.

### 8. Housekeeping authorized by this decision

- Fast-forward `main` to the current branch head so the security gate can run; continue work on `main`.
- Untrack the three compiled `scripts/phase3b_r4_*.dll` files (retain on disk with their `.cs` sources and recorded SHA-256/MVID identities); archive `scripts/phase3b_*`, `scripts/invoke_phase3b_*`, `scripts/prototypes/`, `tests/test_phase3b_*.py`, `tests/test_sealed_evidence_host_harness.py`, and the `phase3b_r4` test fixtures under `archive/phase3b_storage_tooling/`. Keep `src/mrie/sealed_evidence` together with its five package tests (`tests/test_sealed_evidence_{activation,cleanup,contracts,recovery,resolver}.py`) in place until the first full gate run measures their coverage effect; never split them. *Outcome:* the first full gate run on September 6, 2026 measured the package at 76–91% per module and the combined statement-plus-branch total at 89.39%, below the 90% gate; the package and its five tests were therefore archived together under `archive/phase3b_storage_tooling/`. The thresholds were not loosened and no `omit` entry was added. `tests/test_sealed_evidence_host_harness.py` is a standalone harness for the archived prototypes and moves with the tooling.
- Correct the two comments at `src/mrie/paths.py` lines 697 and 905.
- Restructure `AGENTS.md` section 13 into a short current-state block with the prior narrative preserved verbatim under `docs/history/`; rewrite the `CURRENT_PHASE.md` header to one present-tense state; update `PROJECT_MEMORY.md`; correct stale status lines in `README.md`, `CHANGELOG.md`, `ROADMAP.md`, `PROJECT_COMPLETION_PLAN.md`, `PHASE_3_SPECIFICATION.md`, `YFINANCE_SOURCE_MAPPING_V1.md`, and `PHASE3B_PROTECTED_ROOT_RELOCATION_DESIGN.md`; preserve the September 5 handoff under `docs/history/` with a superseded-by header; generalize the reply-format rule so it no longer names a specific vendor model.
- Record in the timeline, without its value, that a brokerage credential was exposed in prior tool output and that rotation outside the workflow is a user action (`USER_DECLARED`).

## Explicit non-authorization

This ADR does not authorize: any network, Yahoo, or other source request; a second vintage or incremental retrieval (a separate design checkpoint must first define the revision-identity and precedence rules and implement ADR 0008 controls 4 and 9); Checkpoint 3C breadth acquisition; the Rotation Score (Phase 6) or any later phase; scheduling or delivery; Migration 2 or DuckDB loading of silver; any read, write, or query on `M:`; elevation; ACL, owner, disk, partition, volume, or VHDX changes; process or service actions; deletion or rewrite of raw evidence; migration or cutover; brokerage connectivity; or reading `data/private` by research code.

## Consequences

- The project returns to its mission: the first relative-strength and leadership artifacts are computed from data that already exists, under the permanent point-in-time, flow-taxonomy, claim-label, and no-trading rules.
- Governance cost falls: local reversible work no longer generates a manifest triple per attempt, and tooling defects no longer burn authority.
- The dedicated SSD delivers no research value until re-entry; that cost is accepted rather than compounded.
- A future reviewer may re-raise the alias-window race. The answer is this record: the threat model, the detection-based invariant, the labels, and the re-entry path.

## Relationship to accepted records

- `mrie.contracts.v1` and `mrie.quality.v1` are unchanged; they contain no hard-link rule.
- ADR 0008's eleven controls remain in force; control 4 and control 9 are implemented when a second vintage is designed and retrieved.
- ADR 0010 is narrowed as stated in Decision 4; Blueprint v1.1 §8.1 and §24 are re-amended accordingly.
- The August 31 rejection verdict is not edited; a non-superseding note records this decision.
- `AGENTS.md` sections 1–12 are unchanged. Section 13 becomes a pointer; `CURRENT_PHASE.md` remains the controlling operational record; `OPERATING_MODEL.md` defines the tiers.

## Claim labels

User decisions recorded here are `USER_DECIDED` (September 6, 2026). The residual alias-window risk is `BELIEVED` immaterial and `NOT_VERIFIED`. The dedicated-computer statement is `USER_DECLARED`. The historical publication's linearizability is `NOT_VERIFIED` and cannot become `VERIFIED`.
