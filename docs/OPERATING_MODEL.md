# MRIE Operating Model — Tiered Operational Authority

**Adopted:** September 6, 2026 by ADR 0011
**Scope:** how authority is granted, consumed, recorded, and reviewed for every MRIE action
**Precedence:** `AGENTS.md` sections 1–12 (permanent rules) govern everything; this document governs *how* authority is granted, consumed, and recorded; `docs/CURRENT_PHASE.md` governs *what* is currently granted (the active checkpoint and any Tier 1 grants). Accepted manifests and the append-only timeline remain the evidentiary record.

## Why

Between August 31 and September 5, 2026, 7 of 18 executed attempts consumed single-use authority on the tooling's own defects or on UAC cancellations, and each required a fresh authorization, execution-freeze, and outcome manifest. That ceremony was never a permanent rule; it lived in status prose. This document replaces it with a rule that scales with risk, not with attempt count.

## Tiers are defined by effect, not by tool

| Tier | What it covers | Authority | Retry | Record |
| --- | --- | --- | --- | --- |
| **1 — Irreversible or external** | Network or source requests; purchases, accounts, credentials; ACL, owner, SACL, disk, partition, volume, drive-letter, VHDX, mount, or elevation actions; any read, write, or query on `M:` or any path outside the authorized root (including copying evidence to an external backup destination); deletion, rewrite, or marker removal of raw evidence; migration, cutover, or quarantine of the root; process, service, registry, startup, or scheduled-task changes. Brokerage connectivity is never authorizable. | Explicit per-action user authority naming the exact scope. Consumed only at the **first external or irreversible contact**. A fixture rehearsal of the same entry point must have completed before the live authorization is requested. | No automatic retry after contact. Failure **before** contact (tooling defect, preflight stop, UAC cancel, timeout) does not consume authority; the corrected tool may be rerun under the same authorization after the fix is reviewed. | One authorization record and one outcome record per action, plus a timeline entry. Independent review before execution. |
| **2 — Project-local and reversible** | Reading any project-local file including `data/raw/yahoo` (`data/private` only under `docs/portfolio/README.md`, never from research code); writing under `data/silver`, `data/gold`, `data/manifests`, `reports`, `logs`, and in-root `backups` staging; disposable fixtures under `reports`; running tests, `mrie doctor`, and `scripts/check.ps1`; read-only Git commands. | Standing authority granted by the active checkpoint in `CURRENT_PHASE.md`. | Retry freely after correction. | Outcomes fold into the checkpoint completion record; one timeline line when state materially changes (for example a new silver snapshot published). |
| **3 — Offline code, tests, docs** | Source, tests, configuration, and documentation changes inside the active checkpoint's scope. | Standing authority granted by the active checkpoint. | Normal engineering iteration. | Git history and the `scripts/check.ps1` gate. Commits when the user has asked for them. |

When the tier of an action is unclear, treat it as Tier 1 and ask.

## Rules

1. **Consumption rule.** Only a Tier 1 action consumes authority, and only when it first touches the external system or performs the irreversible step. Nothing that stops before that point consumes anything.
2. **Rehearsal rule.** No Tier 1 authorization may be requested for a tool whose same entry point has not completed an executed end-to-end run against a disposable fixture with captured output. Static parsing, `Validate` modes that exit before the live path, and substring tests do not satisfy this rule.
3. **Diagnostics rule.** A Tier 1 tool must preserve enough of its own output (bounded child stdout/stderr or a structured error object) that a failure can be diagnosed from the repository without a re-run.
4. **Record rule.** Manifests are written at checkpoint acceptance and for Tier 1 actions. Tier 2 and Tier 3 work is recorded by Git, the completion record, and the timeline; per-attempt freeze manifests are not created for them.
5. **Review rule.** Independent review is required at checkpoint acceptance and before any Tier 1 execution. Corrections inside a checkpoint do not each require a fresh review.
6. **Instruction-size rule.** `AGENTS.md` holds permanent rules only; `CURRENT_PHASE.md` holds the current state and active grants; history lives in `docs/timeline/PROJECT_TIMELINE.md` and `docs/history/`. Status narrative is not appended to `AGENTS.md`.
7. **Reply rule.** Every user-facing reply begins with an America/New_York date/time and a model/effort recommendation calibrated to the tier of the next action: standard effort for Tier 2/3 documentation and status work; high effort for Tier 2/3 implementation and design; the highest available capability and effort for any Tier 1 execution or final exact-byte review.
8. **Context-bound continuation rule.** A user reply whose operative instruction is `continue`—including an unambiguous polite variant—counts as explicit permission only when the immediately preceding assistant message presented exactly one bounded next action and stated its tier, exact scope, controlling identities or target where applicable, material effects, and exclusions. Permission applies only to that exact action. It is not standing, reusable, retroactive, or authority for unnamed later steps, retries, or materially different work; a request to continue until a future condition does not change that limitation. Candidate acceptance and candidate execution are separate actions: `continue` authorizing acceptance never authorizes execution, which requires a later separately presented exact action and a new user reply. For Tier 1, the presented action must identify the exact per-action scope, external or irreversible contact, prerequisites, and consumption semantics required by this operating model; `continue` never bypasses review, rehearsal, recording, effort-level, or post-consumption retry safeguards. Any ambiguity, competing actions, identity drift, or user qualification requires clarification before acting.

## Permanent boundaries that no tier relaxes

The isolation root; no brokerage, orders, or trades; point-in-time integrity; immutable raw bytes; the Observed Flow / Estimated Flow / Demand Proxy separation; research claim labels; machine-learning governance; and the political and government-data exclusions in `AGENTS.md`.

## How to cite this model

An action statement should name its tier and, for Tier 1, the exact authorization record. Example: "Tier 2 — reading `data/raw/yahoo` under Research Slice 1 (ADR 0011 Decision 2)."
