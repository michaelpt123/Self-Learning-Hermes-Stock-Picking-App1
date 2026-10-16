"""Read-only MRIE engineering-foundation diagnostics."""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from enum import StrEnum
from pathlib import Path, PureWindowsPath
from typing import Final

from mrie import __version__
from mrie.errors import (
    DoctorError,
    GovernedFileError,
    MrieError,
    PathContainmentError,
    ProjectRootError,
)
from mrie.gold.manifests import GOLD_MANIFEST_NAME, load_gold_manifest
from mrie.paths import (
    AUTHORIZED_ROOT,
    GOVERNED_MARKERS,
    GovernedDirectoryEntry,
    hold_governed_directory_inventory,
    inspect_existing_components,
    is_path_within,
    is_reparse_stat,
    resolve_project_path,
    resolve_project_path_lexically,
    safe_read_bytes,
    safe_read_text,
    validate_project_root,
)
from mrie.settings import Settings, load_settings
from mrie.silver.manifests import (
    MANIFEST_DIRECTORY_NAME,
    SNAPSHOT_MANIFEST_NAME,
    load_silver_snapshot_manifest,
)
from mrie.sources.adapter import installed_yfinance_version
from mrie.sources.mapping import YFinanceMapping, load_yfinance_mapping
from mrie.sources.verification import verify_current_raw_inventory
from mrie.warehouse import WarehouseStatus, read_database_status

CURRENT_CHECKPOINT: Final[str] = (
    "IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof"
)
CURRENT_PHASE_SUBSTRING: Final[str] = (
    "**Active checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic Proof`"
)
CURRENT_CANDIDATE_STATUS: Final[str] = (
    "IR-S1 Replacement Full Candidate 78 — OFFLINE / GOVERNED_LIFECYCLE / "
    "CURRENT_PHASE_CONTROLLED / NO_TIER_1_AUTHORITY"
)

CURRENT_CANDIDATE_CONTROL_ANCHOR: Final[str] = (
    "**Current correction candidate:** Candidate 78 is governed exclusively by the sole "
    "lifecycle marker below. Candidate 75, Candidate 73, Candidate 72, Candidate 71, Candidate 63, "
    "Candidate 61, Candidate 58, Candidate 54, Candidate 52, Candidate 51, and Candidate 50 are "
    "rejected and must never be executed. Candidate 77, Candidate 76, Candidate 74, Candidate 70, "
    "Candidate 69, Candidate 68, Candidate 67, Candidate 66, Candidate 65, Candidate 64, Candidate "
    "62, Candidate 60, Candidate 59, Candidate 57, Candidate 56, Candidate 55, and Candidate 53 "
    "are retired from execution and must not be rerun. No Tier 1 authority exists."
)

CURRENT_CANDIDATE_ACTIVE_TOKEN: Final[str] = "CANDIDATE_78_GOVERNED_LIFECYCLE"

CURRENT_CANDIDATE_ACTIVE_ANCHOR: Final[str] = (
    "**Active checkpoint:** `IR-S1 — Safe Rehearsal Boundary Offline Design and Synthetic "
    "Proof` — `ACTIVE / CANDIDATE_78_GOVERNED_LIFECYCLE`. Historical candidate dispositions "
    "are preserved in the checkpoint record below. Candidate 78's current review, acceptance, "
    "authorization, execution, and post-execution-review state is carried only by the sole "
    "lifecycle line below. This checkpoint creates no live-egress, real-firewall, elevation, "
    "host-security, or Tier 1 authority."
)

CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR: Final[str] = (
    "**Candidate 78 bounded offline correction authorization:** On October 16, 2026, after Candidate 77's immutable failed-execution outcome was committed at exact clean `main` commit `8984245b6e47c431634faf5881617ea97487c4db`, parent `09f434167a95b7c832dba77374408b23972921d3`, and tree `05ca90824daccae96d3996b7644d59f7550267d4`, the assistant presented one exact reversible Tier 2/3 Candidate 78 transport-diagnostic correction, focused-selector verification, freeze, one evidence commit, and fresh-review action, and the user stated exactly: \"continue\". Under Operating Model Rule 8, this authorizes only preserving Candidate 77's permanent retirement and immutable outcome; hardening `Invoke-PythonInvocationEnvelope` with 65,536-byte confirmed writes, best-effort stdin closure, transport-failure-only bounded child wait/kill/reap and output drain, and a deterministic Base64-safe JSON diagnostic while preserving the ordinary `ExitCode / StandardOutput / StandardError` contract; extending only the existing `test_ir_s1_security_transports_quoted_multiline_python_via_stdin` selector with production-scale and early-child-close coverage without adding or renaming a top-level test; invoking only that selector plus root-confined static Git, hash, and whitespace verification; rotating and repinning the governed lifecycle; freezing Candidate 78; recording governance and append-only timeline evidence; creating exactly one project-local evidence commit; and obtaining three fresh independent read-only exact-byte reviews plus root reconciliation before stopping at the verdict. The established nine-file candidate bundle remains in force; semantic production/test writes are limited to `scripts/security_check.ps1` and `tests/test_ir_s1_synthetic_gate.py`, with induced lifecycle/identity writes limited to `src/mrie/doctor.py`, `tests/test_cli.py`, and `tests/test_doctor.py`. Governance writes are limited to `docs/CURRENT_PHASE.md`, `docs/PROJECT_MEMORY.md`, `docs/manifests/ir_s1_replacement_full_candidate_78_static_freeze.md`, and append-only `docs/timeline/PROJECT_TIMELINE.md`. It creates no Candidate 77 retry, Candidate 78 acceptance or execution, full gate, Doctor, `scripts/check.ps1` execution, coordinator, broker, rehearsal, network/source access, protected data, `M:` access, outside-root query, dependency/environment change, elevation, host-security operation, irreversible action, later checkpoint, Tier 1 authority, or successor-candidate authority."
)

CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR: Final[str] = (
    "**Candidate 77 bounded offline correction authorization:** On October 15, 2026, after Candidate 76's terminal outcome was committed at exact clean `main` commit `c93043c12a2e254d3c68bf3f7511fbc897eaf262`, parent `41bb41f0a185562c06f27ada9d2f894e80ff36c3`, and tree `e1f6b50c0e61bb99eca89d0846f0caeffbef09f6`, the assistant presented one exact reversible Tier 3 Candidate 77 correction, freeze, single evidence commit, and fresh-review action, and the user stated exactly: \"continue\". Under Operating Model Rule 8, this authorizes only preserving Candidate 76's permanent retirement and immutable 25,053-byte outcome record at SHA-256 `C5A2BA3DDB4B30579DCF3C40851D8242733F731C37D9580EF23C66EA82593A30`; admitting and read-only verifying its exact twentieth aggregate and the combined 922-root / 20,363-file / 72,865,298-byte totals in every established preservation representation; moving the terminal-to-cleanup receipt correlation until after complete cleanup-ready load and validation; strengthening the existing selected structural oracle with a counterfactual old-order rejection without adding or renaming a top-level test; preserving 16 synthetic plus 53 adversarial selectors, 69 total, and the 37/81 command inventories; rotating the governed lifecycle to Candidate 77; repinning all induced identities; performing parser, AST, byte, diff, whitespace, cache-disabled Ruff, and read-only evidence-manifest verification only; freezing Candidate 77; recording governance and append-only timeline evidence; creating exactly one project-local evidence commit; and obtaining three fresh independent read-only exact-byte reviews plus root reconciliation before stopping at the verdict. Production and test writes are limited to `scripts/security_check.ps1`, `src/mrie/doctor.py`, `tests/test_cli.py`, `tests/test_doctor.py`, `tests/test_ir_s1_boundary_adversarial.py`, and `tests/test_ir_s1_synthetic_gate.py`; governance writes are limited to `docs/CURRENT_PHASE.md`, `docs/PROJECT_MEMORY.md`, `docs/manifests/ir_s1_replacement_full_candidate_77_static_freeze.md`, and append-only `docs/timeline/PROJECT_TIMELINE.md`. It creates no Candidate 76 or Candidate 77 execution, acceptance, retry, diagnostic invocation, test, gate, Doctor, project script, compiler or embedded-C# compilation, entry path, harness, coordinator, broker, child, rehearsal, review-result commit, Candidate 78, network/source, `data`, live raw/private or `M:` access, outside-root access, dependency/environment change, elevation, host-security/process inspection, irreversible action, later-checkpoint, or Tier 1 authority."
)

CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR: Final[str] = (
    "**Latest offline freeze:** Candidate 78 preserves Candidate 77's functional cleanup-order correction and all twenty exact evidence aggregates while correcting only the confirmed Python-invocation diagnostic-loss path and its existing selected regression. The helper now transfers stdin in confirmed 65,536-byte chunks; distinguishes write, flush, and close failures; always attempts stdin closure; bounds transport-failure-only child wait, kill, reap, and asynchronous output drainage; preserves child exit and Base64-safe stdout/stderr evidence when available; and emits schema `mrie.security_python_transport_failure.v1` without changing the ordinary success/nonzero-child return contract. The existing selected transport test adds a payload larger than Candidate 77's approximately 1.616 MB invocation and deliberate early-reader closure without adding or renaming a top-level test. The authorized focused selector was attempted through the project-local virtual-environment launcher but pytest did not start: the Node fallback observed launcher exit 103 with `No Python at` the configured base-interpreter path, and the ordinary sandbox runner separately failed before command start with `CreateProcessAsUserW error 5`. These runner observations are recorded as verification limitations and are not represented as Candidate 78 runtime proof. The exact inventory remains 16 synthetic plus 53 adversarial selectors, 69 total; the 37/81 command inventories, coordinator, broker, entry path, publication path, schemas, timing, coverage policy, twenty aggregates at 922 roots / 20,363 files / 72,865,298 bytes, and every unrelated invariant remain unchanged. All exact Candidate 78 identities and static verification evidence are preserved in [`manifests/ir_s1_replacement_full_candidate_78_static_freeze.md`](manifests/ir_s1_replacement_full_candidate_78_static_freeze.md). Candidate 78 is frozen in the evidence commit carrying this handoff and is pending three fresh independent read-only exact-byte review tracks plus root reconciliation. No additional Candidate 78 evidence commit is a remaining action. Even unanimous approval creates no acceptance or execution authority. Current state is governed exclusively by the sole lifecycle line above."
)

CURRENT_CANDIDATE_77_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 77 execution outcome:** Candidate 77 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its sole exact command ran once from authorization commit `09f434167a95b7c832dba77374408b23972921d3` and exited 1 without a signal after 94.046 seconds during the first pre-rehearsal security pass. Standard output was empty; exact 517-byte standard error at SHA-256 `066D13D6812104E58C8FF0E0843B9BD82E114D1929276B805304910DCFAA782D` records `Invoke-PythonInvocationEnvelope` failing during stdin `Write(3)` with `IOException / The pipe has been ended`. The retained attempt did not preserve the child exit code or stderr, so its controlling result remains `RUNTIME_FAILURE_OBSERVED / ROOT_CAUSE_NOT_VERIFIED / NO_CONFIRMED_P1_P2_P3_ASSIGNMENT / DOWNSTREAM_DATA_INSUFFICIENT`. Post-attempt reconciliation found clean Git, all nine candidate files and all twenty aggregates exact, no candidate state root or relevant residue, and no Tier 1 authority created or consumed. The immutable 16,844-byte outcome record has SHA-256 `DF6EEF226D507F5E0781A74C8F95286797E8F90364B53054927B12306C7836CC` and was committed at `8984245b6e47c431634faf5881617ea97487c4db`. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_77_execution_outcome.md`](manifests/ir_s1_replacement_full_candidate_77_execution_outcome.md). Candidate 77 must never be rerun, worked around, substituted, or invoked diagnostically."
)

CURRENT_CANDIDATE_76_OUTCOME_ANCHOR: Final[str] = (
    """**Candidate 76 execution outcome:** Candidate 76 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its sole exact command ran once from authorization commit `41bb41f0a185562c06f27ada9d2f894e80ff36c3` and exited 1 after 1,758.7 seconds. Initial security and dependencies passed; all 69 focused selectors passed in 1,298.80 seconds; mandatory post-focused security then failed because `scripts/security_check.ps1` dereferenced `$brokerCleanupReady` before assignment. The result is `ONE_CONFIRMED_P1 / ZERO_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`; every downstream stage is `NOT_STARTED / DATA_INSUFFICIENT`. The attempt created the exact twentieth aggregate at 48 roots / 1,361 files / 4,909,897 bytes with 301,341-byte manifest SHA-256 `6072E8874AD1D5948984EA205304EEF61936136431CBA739DC48CB214DE7E95B`, 40 terminals, eight expected containment failures, zero incomplete roots, 36 output manifests, and four intentional parent-loss omissions. All twenty aggregates total 922 roots / 20,363 files / 72,865,298 bytes. The immutable 25,053-byte outcome record has SHA-256 `C5A2BA3DDB4B30579DCF3C40851D8242733F731C37D9580EF23C66EA82593A30` and was committed at `c93043c12a2e254d3c68bf3f7511fbc897eaf262`. Scenario-local cleanup evidence reports zero active governed-job processes; no live host-process query ran, so host-wide state remains `DATA_INSUFFICIENT`. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_76_execution_outcome.md`](manifests/ir_s1_replacement_full_candidate_76_execution_outcome.md). Candidate 76 must never be rerun, worked around, substituted, or invoked diagnostically."""
)

CURRENT_CANDIDATE_75_REJECTION_ANCHOR: Final[str] = (
    """**Candidate 75 independent review outcome:** Candidate 75 received `REJECT / ZERO_P1 / ONE_P2 / ZERO_P3` from three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static tracks plus root reconciliation of exact commit `e105d23e61d26fa8d5368a47ea82a88d95b99955`, parent `76e0fc5d63c2ce2c401ee49dd68b4ce176b9f36c`, tree `c73df641b63175653120df4488869f2a6fc51e93`, and exact 1,176-byte ordered-manifest SHA-256 `B83C85CF9FC158B9FF3E3C66BBCBEB7652FED47EF92230DD61F2AEE0EEF4DA89`. The sole P2 is a deterministic mandatory focused-gate oracle contradiction: `test_candidate_74_governance_corrections_are_durable` asserts that the exact 303-byte Candidate 74 durable-handoff sentence is absent from `docs/PROJECT_MEMORY.md`, while the exact memory preserves that sentence once as historical contract text. The selector is included exactly once in the 16-function tuple and 69-selector inventory, so Candidate 75 would safe-fail the focused gate. All other phase, identity, lifecycle, semantic, source, registry, aggregate, publication, path, command-inventory, coverage, history, residue, and clean-checkout claims reconciled. No test, gate, Doctor, project script, candidate behavior, compiler, network, protected data, or Tier 1 action ran. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_75_rejection.md`](manifests/ir_s1_replacement_full_candidate_75_rejection.md). Candidate 75 is rejected, unexecuted, not accepted, and prohibited from execution."""
)

CURRENT_CANDIDATE_74_OUTCOME_ANCHOR: Final[str] = (
    """**Candidate 74 execution outcome:** Candidate 74 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit `4bab2a709733964373ac6a1818cdfceee1fa6980`, acceptance commit `c05e672f5784f85335ffa7df55696423d0968122`, and authorization commit `7c7dc19481372e15d40dfa0d4c68bf6c3cbe7e95`, then exited 1 after runner-observed wall time of 1,571.4 seconds. Initial security and the dependency check passed; the exact 68-selector focused gate returned 67 passed and 1 failed in 1,244.30 seconds, then `scripts/check.ps1` stopped at line 161. The result reconciles to `ZERO_CONFIRMED_P1 / ONE_CONFIRMED_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`: the new top-level `test_candidate_74_governance_corrections_are_durable` function was omitted from the frozen exact synthetic-function tuple and selector list, so the self-inventory test failed closed. The attempt created a distinct exact 48-root / 1,361-file / 4,908,608-byte aggregate whose 301,341-byte recursive compact manifest has SHA-256 `8E62E70AB01E17A83738A65D45FE195EC4F6D57E57425FAF3A2A579DAA25D443`; exactly 40 roots contain valid narrow terminals, eight contain durable expected failure records, zero are incomplete, 36 have output manifests, and four intentional parent-loss roots do not. All nineteen aggregates total 874 roots / 19,002 files / 67,955,401 bytes. The immutable 23,952-byte outcome record has SHA-256 `977A8581C8E5D13F9A6990EB6AA13D4E973621855FA4F9F6FC7B638243DD328B` and was committed at `76e0fc5d63c2ce2c401ee49dd68b4ce176b9f36c`. Scenario-local cleanup reconciles to zero active governed-job processes; no separate final host-wide process query ran, so the host-wide count remains `DATA_INSUFFICIENT`. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_74_execution_outcome.md`](manifests/ir_s1_replacement_full_candidate_74_execution_outcome.md). Candidate 74's one-attempt authority is exercised and closed; Candidate 74 must not be rerun, worked around, substituted, or invoked diagnostically."""
)

CURRENT_CANDIDATE_73_REJECTION_ANCHOR: Final[str] = (
    """**Candidate 73 independent review outcome:** Candidate 73 received `REJECT / ZERO_P1 / ZERO_P2 / THREE_P3` from three fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static tracks plus root reconciliation of exact commit `8edb3ef87006b8acc789c163814b3b576df04b57`, parent `8f33400641b691c6d0fcc04efdf459c765cc8a29`, tree `8e5af0475856a6363b0e39ef59a5023dbb41f15b`, and exact 1,176-byte ordered-manifest SHA-256 `A817BFE452FE7FBEA30FC20501BE3D021915D5CBBCA88765A4CBABD340C2A48B`. The three P3 classes are the stale 428-file Ruff count, the claimed exact project-memory handoff sentence that occurs zero times, and Rule 57's inaccurate “corrected chronology” description for Candidate 72. Candidate 73's phase contract, lifecycle and semantic maps, source and registry fingerprints, all eighteen aggregates, and every runtime and unrelated static invariant otherwise reconciled. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_73_rejection.md`](manifests/ir_s1_replacement_full_candidate_73_rejection.md). Candidate 73 is rejected, unexecuted, not accepted, and prohibited from execution."""
)

CURRENT_CANDIDATE_72_REJECTION_ANCHOR: Final[str] = (
    """**Candidate 72 independent review outcome:** Candidate 72 received `REJECT / ZERO_P1 / ZERO_P2 / ONE_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation of exact commit `8f33400641b691c6d0fcc04efdf459c765cc8a29`, parent `fc9a174ad50c38fdd45142f407f3117093ba1b55`, tree `d4d1aacc685657b338c77e9d8425e667096adbe3`, and exact 1,176-byte ordered-manifest SHA-256 `CD1F90D824FC8F8404A1F2F7EA6AA25B720A13399A82D65C670A9D4D33FB1161`. The sole P3 is the stale project-memory next-action sentence that described Candidate 72's already-existing evidence commit as future work. Candidate 72's Ruff corrections, normalized phase contract, lifecycle and semantic maps, source and registry fingerprints, all eighteen aggregates, and every unrelated runtime and static invariant otherwise reconciled. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_72_rejection.md`](manifests/ir_s1_replacement_full_candidate_72_rejection.md). Candidate 72 is rejected, unexecuted, not accepted, and prohibited from execution."""
)

CURRENT_CANDIDATE_71_REJECTION_ANCHOR: Final[str] = (
    """**Candidate 71 independent review outcome:** Candidate 71 received `REJECT / ZERO_P1 / TWO_P2 / ONE_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static review using three independent tracks plus root reconciliation of exact commit `fc9a174ad50c38fdd45142f407f3117093ba1b55`, parent `e84cfb48b41785d53146e95f1692cd28e99a613a`, tree `613800f36d40530f4ad3a5b1fb276282bc42ded5`, and exact 1,175-byte ordered-manifest SHA-256 `8602A44105D927FCF9C6FC2DB65D2FC8DC41B6007D06922C97367C8FC6698463`. One P2 is the two `SIM300` assertion forms that deterministically stop mandatory `ruff check .`; the other P2 is the four-file formatter drift that deterministically stops mandatory `ruff format --check .`. The P3 is the stale project-memory sentence that still described Candidate 71's already-completed freeze and review as the next action. Candidate 71's five-token `$contractMatches` production correction, Candidate 70 aggregate admission, 12/11/9 schema oracles, and all unrelated runtime invariants otherwise reconciled. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_71_rejection.md`](manifests/ir_s1_replacement_full_candidate_71_rejection.md). Candidate 71 is rejected, unexecuted, not accepted, and prohibited from execution."""
)

CURRENT_CANDIDATE_70_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 70 execution outcome:** Candidate 70 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`44ce617541b44f236fc9afb5348170d961de4aa0`, acceptance commit "
    "`9c16e538ca1eeb5df63f646a49a5d65dff477d16`, and authorization commit "
    "`f2fd3c08f07143a5d8b1cc70c094d5eac52fa5fc`, then exited 1 after approximately 1,514.5 "
    "seconds. Initial security and the dependency check passed; the exact 68-selector focused gate "
    "returned 68 passed in 1,254.43 seconds. Mandatory post-focused security then failed in "
    "`Test-IrS1CleanState` with `AddHashTableToNonHashTable`. The result reconciles to "
    "`ONE_CONFIRMED_P1 / ZERO_P2 / ZERO_P3_OBSERVED / DOWNSTREAM_DATA_INSUFFICIENT`. PowerShell's "
    "case-insensitive `$matches` accumulator collided with automatic `$Matches`: successful "
    "`-cmatch` replaced the intended array with a hashtable before `$matches += $contract`. Every "
    "downstream complete-gate stage is `NOT_STARTED / DATA_INSUFFICIENT`. The attempt created a "
    "distinct exact 48-root / 1,361-file / 4,909,780-byte aggregate whose 301,341-byte recursive "
    "compact manifest has SHA-256 "
    "`B62B5DE5F47CF17566982DD061247AE45BAC1BCFDDB504CD4417C894F8225EA8`; exactly 40 roots "
    "contain valid narrow terminals, eight contain durable expected failure records, zero are "
    "incomplete, 36 have output manifests, and four intentional parent-loss roots do not. All "
    "eighteen aggregates total 826 roots / 17,641 files / 63,046,793 bytes. All 48 scenario-local "
    "cleanup attestations report zero active processes; no separate final host-wide process query "
    "ran, so the host-wide count remains `DATA_INSUFFICIENT`. The immutable 22,556-byte outcome "
    "record has SHA-256 `0FF353DB06FEDC0E5C69717EAA4566E6651323C0CA805957B9FD35CAFFAA4682` and "
    "was committed at `e84cfb48b41785d53146e95f1692cd28e99a613a`. The recorded acceptance-audit "
    "incident remains unauthorized; its unknown outside-root path and deletion state remain "
    "`DATA_INSUFFICIENT`, and no discovery, query, verification, cleanup, or other outside-root "
    "follow-up is authorized. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_70_"
    "execution_outcome.md`](manifests/ir_s1_replacement_full_candidate_70_execution_outcome.md). "
    "Candidate 70's one-attempt authority is exercised and closed; Candidate 70 must not be rerun, "
    "worked around, substituted, or invoked diagnostically."
)

CURRENT_CANDIDATE_69_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 69 execution outcome:** Candidate 69 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`e5c7c4544838e359bc11c3ce4c992b69f86df9d5` from authorization commit "
    "`caa32223e19a66f49438ae6008f0990b7f9f4ccb` and exited 1 after 1,403.7 seconds. Initial "
    "security and the dependency check passed; the exact 68-selector focused gate returned 67 "
    "passed and 1 failed in 1,301.47 seconds, then `scripts/check.ps1` stopped at line 161. The "
    "result reconciles to `ZERO_CONFIRMED_P1 / ONE_CONFIRMED_P2 / ZERO_P3_OBSERVED / "
    "DOWNSTREAM_DATA_INSUFFICIENT`. The one exact whole-source schema-count-oracle P2 has three "
    "manifestations under the unchanged explicit per-candidate structure: quoted failure schema v3 "
    "was source 10 versus frozen oracle 9 and was runtime-observed; quoted broker diagnostic schema "
    "v2 was source 9 versus frozen oracle 8 and was statically established but downstream-"
    "unobserved; and quoted rehearsal terminal schema v8 was source 7 versus frozen oracle 6 and "
    "was statically established but downstream-unobserved. The attempt created a distinct exact "
    "48-root / 1,361-file / 4,909,751-byte aggregate whose 301,341-byte recursive compact manifest "
    "has SHA-256 `F80613D273358CBCB00393033A8525B47A6D4048002EA0684FD995B88491DDCC`; "
    "exactly 40 roots contain valid narrow terminals, eight contain durable expected failure "
    "records, zero are incomplete, 36 have output manifests, and four intentional parent-loss "
    "roots do not. All seventeen aggregates total 778 roots / 16,280 files / 58,137,013 bytes. All "
    "48 scenario-local cleanup attestations report zero active processes; no separate final host-"
    "wide process query ran, so the host-wide count remains `DATA_INSUFFICIENT`. The immutable "
    "21,104-byte outcome record has SHA-256 "
    "`E6B7F63D96C23A59F404D0CF7F75F0EA6CE41B926D88FAF42256E391BB87D138` and was committed at "
    "`8fa4dca5811c799c47e7fb6fd939c70fc39ea7d1`; its 4,866-byte forward-boundary correction "
    "addendum has SHA-256 `3B54AE324F83A4A47C4B593C60E3AD5C6522FDF32D32849620B2FF7F35EFD823` "
    "and was committed at `449f089e213af48c6309306d589bababd81cbb69`. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_69_execution_outcome.md`](manifests/ir_s1_"
    "replacement_full_candidate_69_execution_outcome.md) and [`manifests/ir_s1_replacement_full_"
    "candidate_69_execution_outcome_correction.md`](manifests/ir_s1_replacement_full_candidate_69_"
    "execution_outcome_correction.md). Candidate 69's one-attempt authority is exercised and "
    "closed; Candidate 69 must not be rerun, worked around, substituted, or invoked diagnostically."
)

CURRENT_CANDIDATE_68_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 68 execution outcome:** Candidate 68 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`7c797d0bb98a0d4287a14a9ab19764be40702b9f` from authorization commit "
    "`caa0efe97b81d84391bcbe291dce80e29a49c6ff` and exited 1 after 1,404.1 seconds. Initial "
    "security and the dependency check passed; the exact 68-selector focused gate returned 66 "
    "passed and 2 failed in 1,222.70 seconds, then `scripts/check.ps1` stopped at line 161. The "
    "result reconciles to `ZERO_CONFIRMED_P1 / TWO_CONFIRMED_P2 / ZERO_P3_OBSERVED / "
    "DOWNSTREAM_DATA_INSUFFICIENT`. The attempt created a distinct exact 48-root / 1,360-file / "
    "4,908,070-byte aggregate whose 301,105-byte recursive compact manifest has SHA-256 "
    "`71F7EEED716BDE4BEAA76E39F2273947C1F446354CCB300896429B574AEDA9E8`; exactly 40 roots "
    "contain valid narrow terminals, eight contain durable expected failure records, zero are "
    "incomplete, 36 have output manifests, and four intentional parent-loss roots do not. All "
    "sixteen aggregates total 730 roots / 14,919 files / 53,227,262 bytes. All 48 scenario-local "
    "cleanup attestations and the scoped final host-process audit report zero surviving Candidate "
    "68 processes. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_68_execution_"
    "outcome.md`](manifests/ir_s1_replacement_full_candidate_68_execution_outcome.md). Candidate "
    "68's one-attempt authority is exercised and closed; Candidate 68 must not be rerun, worked "
    "around, substituted, or invoked diagnostically."
)

CURRENT_CANDIDATE_67_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 67 execution outcome:** Candidate 67 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`dea0c2c3888a1807a93171c03b10ab03a4ad631d` from authorization commit "
    "`4db71367c912ae4f051f9f96ad519df147f8f942`. The terminal phase document is exactly 234,940 "
    "bytes at SHA-256 `56755D6B134F27030934F49E2A69E0DBAC7D8E88FCD8B69C1D04DBF25B640D23`. "
    "Initial security "
    "and the dependency check passed; the exact 68-selector focused gate returned 65 passed and 3 "
    "failed. The result reconciles to `ZERO_CONFIRMED_P1 / THREE_CONFIRMED_P2 / ZERO_P3_OBSERVED / "
    "DOWNSTREAM_DATA_INSUFFICIENT`. The attempt created a distinct exact 48-root / 1,361-file / "
    "4,909,771-byte aggregate whose 301,341-byte recursive compact manifest has SHA-256 "
    "`6AC307AFD6D5E4FEB4F8AC7F4ED37B1576CC573C5718A1A23FDAFDD623F97755`; exactly 40 roots "
    "contain valid narrow terminals, eight contain durable failure records, zero are incomplete, "
    "36 "
    "have output manifests, and four intentional parent-loss roots do not. All fifteen aggregates "
    "total 682 roots / 13,559 files / 48,319,192 bytes. The exact inner cause remains "
    "`DATA_INSUFFICIENT` for the behavioral-binding and parent-death failures, and the final host-"
    "wide Candidate 67 process count is `UNKNOWN`; all 48 scenario-local cleanup attestations "
    "report zero "
    "active processes. Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_67_"
    "execution_outcome.md`](manifests/ir_s1_replacement_full_candidate_67_execution_outcome.md). "
    "Candidate 67's one-attempt authority is exercised and closed; Candidate 67 must not be rerun, "
    "worked around, substituted, or invoked diagnostically."
)

CURRENT_CANDIDATE_66_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 66 execution outcome:** Candidate 66 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`c69020a8aacbf7dd341b9962765c85841ab417d2` from authorization commit "
    "`a32a88c4382701ef346bc3f59c0146ef0c65a00f` and exited 1 after 1,257.7 seconds. Initial "
    "security and the dependency check passed; the exact 68-selector focused gate returned 65 "
    "passed and 3 failed in 1,176.83 seconds, then `scripts/check.ps1` stopped at line 161. The "
    "three failed selectors reconcile exactly to one P1 and two P2 classes: first-command monitor-"
    "overrun validation hard-coded both gate counters to one despite a valid zero precommit state; "
    "a behavioral mutation inserted an assignment before a PowerShell `param` block and changed the "
    "exact command inventory from 81 to 82; and the parent-death structural oracle required both a "
    "158-entry exact surface and a 157-entry cardinality. The attempt created a distinct exact 48-"
    "root / 1,358-file / 4,885,180-byte aggregate whose 300,643-byte recursive compact manifest has "
    "SHA-256 `5CB63A1968AF956E801E4DA7BDB93EE016FAF8B77CE25223D12AD598B39C97DB`; exactly 39 roots contain "
    "valid narrow terminals, nine contain durable failure records, zero are incomplete, 35 have "
    "output manifests, and four intentional parent-loss roots do not. All fourteen aggregates total "
    "634 roots / 12,198 files / 43,409,421 bytes. Exact evidence is in [`manifests/ir_s1_"
    "replacement_full_candidate_66_execution_outcome.md`](manifests/ir_s1_replacement_full_"
    "candidate_66_execution_outcome.md). Candidate 66's one-attempt authority is exercised and "
    "closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_65_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 65 execution outcome:** Candidate 65 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`52c761a5ab67256c1a3a9882ced3e49cd155f059` from authorization commit "
    "`0c9ca6cc728ca4b045f03d0404f4666d4c7c81ec` and exited 1 after 1,218.2 seconds. Initial "
    "security and the dependency check passed; the exact 68-selector focused gate returned 61 "
    "passed and 7 failed in 1,051.07 seconds, then `scripts/check.ps1` stopped at line 161. The "
    "reconciled result is two confirmed P1 classes, two confirmed P2 classes, zero observed P3 "
    "findings, and downstream `DATA_INSUFFICIENT`. The attempt created a distinct exact 48-root / "
    "1,345-file / 4,826,860-byte aggregate whose 297,613-byte recursive compact manifest has SHA-"
    "256 `CB999660100026E5702B72B289CA728E831A10B8D47B6D48D0FDAB9417AF6F9D`; exactly 36 roots "
    "contain valid narrow terminals, 12 contain durable failure records, zero are incomplete, 32 "
    "have output manifests, and four intentional parent-loss roots do not. All thirteen aggregates "
    "total 586 roots / 10,840 files / 38,524,241 bytes. Exact evidence is in [`manifests/ir_s1_"
    "replacement_full_candidate_65_execution_outcome.md`](manifests/ir_s1_replacement_full_"
    "candidate_65_execution_outcome.md). Candidate 65's one-attempt authority is exercised and "
    "closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_64_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 64 execution outcome:** Candidate 64 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`1d822329429b8df3382d1376955b32b8a3d42e6a` from authorization commit "
    "`b807d5068f930472e1d3be931867ca37b8879c43` and exited 1 after 951.8 seconds. Initial security "
    "and the dependency check passed; the exact 68-selector focused gate returned 54 passed and 14 "
    "failed in 789.46 seconds, then `scripts/check.ps1` stopped at line 161. The reconciled result "
    "is two confirmed P1 classes, three confirmed P2 classes, one separately unresolved mandatory "
    "blocker, zero observed P3 findings, and downstream `DATA_INSUFFICIENT`. The attempt created a "
    "distinct exact 48-root / 1,284-file / 4,680,274-byte aggregate whose 284,549-byte recursive "
    "compact manifest has SHA-256 "
    "`F74FB67E039B928B57FAE62EABC06F8FC403138CB770B3B20208228C4130DD0F`; exactly 30 roots contain "
    "valid narrow terminals, 18 contain durable failure records, zero are incomplete, 26 have "
    "output manifests, and four intentional parent-loss roots do not. All twelve aggregates total "
    "538 roots / 9,495 files / 33,697,381 bytes. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_64_execution_outcome.md`](manifests/"
    "ir_s1_replacement_full_candidate_64_execution_outcome.md). Candidate 64's one-attempt "
    "authority is exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_63_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 63 independent review outcome:** Candidate 63 received `REJECT / ONE_P1 / "
    "ONE_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static "
    "review using three independent tracks plus root reconciliation of exact commit "
    "`ab962efbe6f206299cc062f0decc8bb02ff805ab`, parent "
    "`f5ecf2b236bdb40d23cc18b6ca584ad15cb2c9d9`, tree "
    "`8376c2a108639418547d5d66d1104fc92dd853a1`, and exact 1,175-byte ordered-manifest SHA-256 "
    "`FCE5E0E7127B4943608F2109349A2008B2DB5514B3D6C1F901D12263CA849EF0`. The P1 was an insertion-"
    "order expanded-record manifest digest frozen around a canonical sorted-key serializer, which "
    "deterministically blocked both production preflights and the mandatory exact-contract "
    "regression. The P2 was four unintended spaces inside the decomposed runtime-path oracle's raw "
    "expected literal, which deterministically failed `guard.extracted_text` despite the production "
    "prefix remaining exact. All other reviewed lifecycle, runtime-correction, atomic-publication, "
    "source, selector, command, preserved-evidence, and static invariants reconciled. Exact evidence "
    "is in [`manifests/ir_s1_replacement_full_candidate_63_rejection.md`](manifests/"
    "ir_s1_replacement_full_candidate_63_rejection.md). Candidate 63 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)

CURRENT_CANDIDATE_62_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 62 execution outcome:** Candidate 62 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`c2de958e3f70a97dcf4722534a19daf82c9928b7` from authorization commit "
    "`afd9c0abbb94c41128ad6c1f5747ec79b3f2c96f` and exited 1 after 983.4 seconds. Initial security "
    "and the dependency check passed; the exact 68-selector focused gate returned 41 passed and "
    "27 failed in 830.00 seconds, then `scripts/check.ps1` stopped at line 161. The 27 failed "
    "selectors reconcile exactly to five P1 and four P2 classes: completed-child versus monitor-"
    "overrun precedence, stale output-only terminal binding, four premature deadline fixtures, an "
    "over-budget capacity fixture, loss of the invariant-specific unexpected-evidence diagnostic, "
    "a deadline-cadence oracle that rejected a valid uncommitted tail, two stale static predicates, "
    "and a behavioral mutation-harness range error. The attempt created a distinct exact 48-root / "
    "1,318-file / 5,353,375-byte aggregate whose 293,138-byte recursive compact manifest has SHA-"
    "256 `1DFB0E5191B70F2F05ACBD47C97DC0759A5C230DDF1055140654B4C5182A98FA`. Exactly 29 roots contain "
    "valid narrow `PASS_SYNTHETIC` terminals, 19 contain durable `FAIL_SYNTHETIC` records, and zero "
    "are incomplete; all eleven aggregates total 490 roots / 8,211 files / 29,017,107 bytes. Exact "
    "evidence is in [`manifests/ir_s1_replacement_full_candidate_62_execution_outcome.md`]"
    "(manifests/ir_s1_replacement_full_candidate_62_execution_outcome.md). Candidate 62's one-"
    "attempt authority is exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_61_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 61 independent review outcome:** Candidate 61 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`1035c06c51992e3884112e780cc269459291c87c`, parent "
    "`a42606431a1e95b68d9569009db87a99adc3a410`, tree "
    "`0eff7d73d164692f69143de4c6a37fa7f951d3a0`, and exact 1,175-byte ordered-manifest SHA-256 "
    "`9295714901782DFB213F22B23529E50826607AE981C1680F36B8E501DEC3C2DF`. The P1 was Candidate "
    "60's omission from the production direct-file aggregate enumeration branch: its exact "
    "49-root / 1,233-file aggregate fell through to a six-file legacy layout, so mandatory "
    "security could not validate the admitted evidence. All other reviewed lifecycle, runtime-"
    "correction, atomic-publication, source/AST, selector, command, preserved-evidence, and static "
    "invariants reconciled. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_61_rejection.md`](manifests/"
    "ir_s1_replacement_full_candidate_61_rejection.md). Candidate 61 is rejected, unexecuted, "
    "not accepted, and prohibited from execution."
)

CURRENT_CANDIDATE_60_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 60 execution outcome:** Candidate 60 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once against accepted candidate commit "
    "`066c817329185e71a88130891d12111928c2f92c` from authorization commit "
    "`7f42b7dd4af7735864dadc22c960c188294f656b` and exited 1 after 782.5 seconds. Initial security "
    "and the dependency check passed; the exact 68-selector focused gate returned 34 passed and "
    "34 failed in 646.42 seconds. The attempt created a distinct 49-root / 1,233-file / "
    "4,436,611-byte aggregate whose exact 273,022-byte recursive compact manifest has SHA-256 "
    "`21B910FDC05FDD5611D139AEEB861D3978500461FF058B9A2B4B1098FB0F9A2D`. Exactly 32 roots contain "
    "`mrie.ir_s1_boundary_tool_failure.v2` failure records, 15 narrow scenarios reached valid "
    "`PASS_SYNTHETIC` terminals, and two exact roots remained incomplete; no ordinary success "
    "scenario completed a rehearsal-output manifest. The failures reconcile exactly to four P1 "
    "classes: the frozen 50-millisecond first monitoring cadence was infeasible and the minimum-"
    "sample guard ran before exact forced-overrun disposition; the behavioral-binding harness "
    "translated copied LF source to CRLF; the coordinator called undefined `Get-FileSha256` for "
    "retained predecessor records; and the equal 5,000-millisecond broker reconciliation and "
    "coordinator exit waits preempted durable nonconvergence failure publication. Exact evidence "
    "is in [`manifests/ir_s1_replacement_full_candidate_60_execution_outcome.md`](manifests/"
    "ir_s1_replacement_full_candidate_60_execution_outcome.md). Candidate 60's one-attempt "
    "authority is exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_59_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 59 execution outcome:** Candidate 59 is `EXECUTION_FAILED / NOT_RUNTIME_APPROVED "
    "/ RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
    "NO_TIER_1_AUTHORITY`. Its sole exact command ran once from authorization commit "
    "`788d8b72129cf41b7f854b762b522d050855aacb` and exited 1 after 788.3 seconds. Initial "
    "security and the dependency check passed; the exact 68-selector focused gate returned 26 "
    "passed and 42 failed in 661.22 seconds. The attempt created a distinct 49-root / 1,185-file "
    "/ 4,242,876-byte aggregate whose exact 262,030-byte recursive compact manifest has SHA-256 "
    "`6D59103C8624724B9A57BE9A94C9715685CDF01DE4C7430E5FC09DB63F751C0D`. Exactly 45 roots contain "
    "`mrie.ir_s1_boundary_tool_failure.v2` failure records and four narrow scenarios reached "
    "valid `PASS_SYNTHETIC` terminals, but no ordinary success scenario completed a rehearsal-"
    "output manifest. The failures reconcile exactly to five P1 classes: post-resume process-"
    "tree cardinality was incorrectly frozen at one; retained process-image revalidation was "
    "not exit-aware; the ordered-dictionary mutation clone nulled fields; the strict-UTF8 source "
    "inventory omitted three legitimate contexts; and the retained-inventory negative "
    "counterfactual missed multiline fresh enumeration. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_59_execution_outcome.md`](manifests/ir_s1_repla"
    "cement_full_candidate_59_execution_outcome.md). Candidate 59's one-attempt authority is "
    "exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_58_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 58 independent review outcome:** Candidate 58 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static "
    "review using three independent tracks plus root reconciliation of exact commit "
    "`e03b047c8a92f34464975fde48899a072403b87d`, parent "
    "`0d53f685689b3157f0518f521e9f4d4f238ba821`, tree "
    "`dd971c81390db2eed86491277a7ec0db191efa12`, and exact 1,175-byte ordered-manifest SHA-256 "
    "`59CA1A6A6291FDD41D3CB535FD38DDD75BE8C5E2684CAF37099DBB5BADE65AA8`. The P1 was a stale "
    "mandatory preserved-state routing mirror: `_candidate27_security_contract_surface_is_exact()` "
    "omitted the exact Candidate 57 branch already present in `scripts/security_check.ps1`, so the "
    "helper deterministically returned false and its mandatory focused selector could not pass. All "
    "other reviewed implementation, lifecycle, diagnostic, atomic-publication, preserved-evidence, "
    "and static invariants reconciled. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_58_rejection.md`](manifests/ir_s1_repla"
    "cement_full_candidate_58_rejection.md). Candidate 58 is rejected, unexecuted, not accepted, "
    "and prohibited from execution."
)

CURRENT_CANDIDATE_57_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 57 execution outcome:** Candidate 57 is `EXECUTION_FAILED / "
    "NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / "
    "ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its sole exact command ran once "
    "from authorization commit `b7b651ea2004ae6388e3f56f92e87a974cefe73c` and exited 1 after "
    "816.6 seconds. Initial security and the dependency check passed; the exact 68-selector "
    "focused gate returned 27 passed and 41 failed in 686.80 seconds. The attempt created a "
    "distinct 49-root / 1,165-file / 4,200,161-byte aggregate whose exact 257,582-byte recursive "
    "compact manifest has SHA-256 "
    "`D1D29BC748653266264D4FF22DBCD6C4B909CC18C46F41E4BABD99825BBC0312`. Exactly 45 roots "
    "contain failure records and four narrow scenarios reached valid `PASS_SYNTHETIC` terminals, "
    "but no ordinary success scenario completed a rehearsal-output manifest. The failures "
    "reconcile exactly to two P1 classes: a shared post-lease broker/runtime failure whose decisive "
    "inner diagnostic was discarded, and a nonunique security behavioral-binding mutation target. "
    "Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_57_execution_outcome.md`](manifests/ir_s1_repla"
    "cement_full_candidate_57_execution_outcome.md). Candidate 57's one-attempt authority is "
    "exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_56_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 56 execution outcome:** Candidate 56 is `EXECUTION_FAILED / "
    "NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / "
    "ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its sole exact command ran once "
    "from authorization-label correction commit `33f4357bde35b0b4c929da6c4839a9e0602e8720` and "
    "exited 1 after 692 seconds. Initial security and the dependency check passed; the exact "
    "68-selector focused gate returned 22 passed and 46 failed in 576.61 seconds. The attempt "
    "created a distinct 49-root / 909-file / 3,528,563-byte aggregate whose exact 200,080-byte "
    "recursive compact manifest has SHA-256 "
    "`7E9898D97116E4E110B2D74C8799518C5A07B501E09740FF8247F4D79D6F6F4F`. The failures reconcile "
    "exactly to four P1 classes: one nonunique structural mutation target, 41 malformed numbered "
    "filename-template substitutions, two Windows PowerShell PSCustomObject property-count "
    "failures, and two stale parent-death termination expectations. Four narrow scenarios reached "
    "valid `PASS_SYNTHETIC` terminals, but no ordinary success scenario completed a rehearsal-"
    "output manifest. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_56_execution_outcome.md`](manifests/ir_s1_repla"
    "cement_full_candidate_56_execution_outcome.md). Candidate 56's one-attempt authority is "
    "exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_55_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 55 execution outcome:** Candidate 55's sole exact command ran once from "
    "authorization commit `9970cc7a0039a7712f9e1562269f1bf2c0890fde` and exited 1 after "
    "607.8 seconds. Initial security and `pip check` passed; the exact 68-selector focused gate "
    "returned 21 passed and 47 failed in 494.35 seconds. The attempt created a distinct 49-root / "
    "727-file / 2,686,709-byte aggregate whose exact 159,457-byte recursive compact manifest has "
    "SHA-256 `63CDB8D4166C3AFEB6C8F2ADB308A017BC88789F9BF183C66780A92FD4062736`. All failures "
    "reconcile to three P1 defects: an ambiguous two-occurrence static `_replace_once` target; "
    "canonical serialization that collapsed the BFE service's required empty dependency array "
    "to null; and two test-side schema-inventory digests that used insertion-order JSON instead "
    "of the canonical serializer. Two scenarios reached valid narrow `PASS_SYNTHETIC` terminals, "
    "but their assertions failed on that digest mismatch; no ordinary success scenario reached "
    "terminal proof. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_55_execution_outcome.md`](manifests/ir_s1_re"
    "placement_full_candidate_55_execution_outcome.md). Candidate 55's one-attempt authority is "
    "exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_54_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 54 independent review outcome:** Candidate 54 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ONE_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`8629e3c15f1eeaa32d47ee409ffc1268866990ce`, parent "
    "`a42aa5ee4188ee2f124592bc5dabbd6a5f898636`, tree "
    "`afc27361ff1b5fe8a3c8f6e2aadb264188a04e99`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `A8CB0EE2393426D01D037CC76DCC422CD10EFCDD56946A80A1439B7BBFE654B1`. The P1 was a "
    "preserved-evidence pre-read race: after the one retained boundary-tree inventory, "
    "production could read a newly inserted reparse-point `candidate-identities.json` and "
    "selected `failure.json` before recursive reparse rejection, permitting an out-of-root read "
    "and breaking fixture parity. The P3 was an incomplete `phase.current` failure explanation "
    "that omitted the mandatory Candidate 53 execution-outcome anchor even though the predicate "
    "correctly required it. All other implementation, security, lifecycle, atomic-publication, "
    "preserved-evidence, and static-regression invariants reconciled. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_54_rejection.md`](manifests/ir_s1_replacement_"
    "full_candidate_54_rejection.md). Candidate 54 is rejected, unexecuted, not accepted, and "
    "prohibited from execution."
)

CURRENT_CANDIDATE_53_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 53 execution outcome:** Candidate 53 is `EXECUTION_FAILED / "
    "NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / "
    "ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its sole exact command ran once "
    "from authorization commit `c27a9671aa84167c13a567a78821f3c4ee32ce5d` and exited 1 after "
    "525.7 seconds. Initial security and the dependency check passed; the exact 68-selector "
    "focused gate returned 22 passed and 46 failed in 405.37 seconds. The attempt created a "
    "distinct 49-root / 585-file / 1,675,458-byte failure aggregate whose exact 127,850-byte "
    "recursive compact manifest has SHA-256 "
    "`66674DA1D7FCE607B23CF09BC13854D4D730B17016AAFA61B4EECF4EAAE4F0EB`. All 47 roots that "
    "reached the broker contain `broker-started.json`, but none reached mutation intent, "
    "readiness, or terminal publication. Read-only source reconciliation established the "
    "common P1: `Assert-ExactProperties` read `PSObject.Properties.Name` for in-memory "
    "ordered dictionaries instead of their governed keys, so the first valid fake backend was "
    "rejected before readiness. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_53_execution_outcome.md`](manifests/ir_s1_r"
    "eplacement_full_candidate_53_execution_outcome.md). Candidate 53's one-attempt authority "
    "is exercised and closed; no Tier 1 authority was created or consumed."
)

CURRENT_CANDIDATE_52_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 52 independent review outcome:** Candidate 52 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`6d15fb5b54bb378dd1d616bf34f988b2e0dcd846`, parent "
    "`5227605033c9ad4eb75e9d22a2ce77af2774ce1d`, tree "
    "`d689f1347c486b695fcfe5c1eff2687e75b99296`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `914096E36A5E1E205195C2C772F9038E9CBA1E0623D0200461EC638C300DE63F`. "
    "The P1 was a stale mandatory clean-state ceiling: the entry contracts allow final "
    "evidence paths through 228 characters and staged paths through 236 under the hard "
    "240-character ceiling, but `Test-IrS1CleanState` rejected final evidence paths longer "
    "than 221. Mandatory selectors deterministically retain 223- and 222-character batch paths "
    "before the post-focused clean-state security rerun, so the gate could not advance. All "
    "other implementation, security, lifecycle, atomic-publication, preserved-evidence, and "
    "static-regression invariants reconciled. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_52_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_52_rejection.md). Candidate 52 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_51_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 51 independent review outcome:** Candidate 51 received `REJECT / ZERO_P1 / "
    "ZERO_P2 / ONE_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte static "
    "review using three independent tracks plus root reconciliation of exact commit "
    "`5227605033c9ad4eb75e9d22a2ce77af2774ce1d`, parent "
    "`119a21e051e6aea20733ed4355fb13c2fe685fbc`, tree "
    "`a97958f70ad614695927b8a8ccd1cff427de4384`, and exact 1,175-byte ordered-manifest SHA-256 "
    "`5161D6F896746914A8ECBC6646E46F14A53E900DC42E965E4A32E5E1B672F60A`. The P3 was a "
    "chronology error in `PROJECT_MEMORY.md`: its next-task handoff said Candidate 49's shorter "
    "valid-entry identifiers failed Candidate 50's exact-236 check, even though Candidate 49 was "
    "the executed candidate and Candidate 50 was never executed. The same document's later "
    "summary and the canonical Candidate 51 records attributed the check correctly. All "
    "implementation, security, lifecycle, atomic-publication, preserved-evidence, and static-"
    "regression invariants otherwise reconciled. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_51_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_51_rejection.md). Candidate 51 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_50_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 50 independent review outcome:** Candidate 50 received `REJECT / FIVE_P1 / "
    "ZERO_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`119a21e051e6aea20733ed4355fb13c2fe685fbc`, parent "
    "`8b1b91dbf88d4395edb817f1a8ff9a6979c744ee`, tree "
    "`9f86a5a2143cd270056eaaaa85e78443ee4f9611`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `3855F95AEB5327AE54D96B07AC3E03F4350AC9F9CEC136AD175CC63DA6C676FF`. "
    "The five P1 findings were a stale mandatory `Test-IrS1EntryContracts` fingerprint; an "
    "actual-path capacity check that required every staged path to equal the 236-character "
    "canonical maximum; a case-sensitive broker comparison of equivalent Windows runtime paths; "
    "an ineffective property sort over ordered-dictionary governing records that published a "
    "noncanonical role order; and a temporally impossible session-fixture cascade diagnosis that "
    "left the real mandatory blockers unchanged. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_50_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_50_rejection.md). Candidate 50 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_49_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 49 execution outcome:** Candidate 49 is `EXECUTION_FAILED / NOT_RUNTIME_"
    "APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED "
    "/ NO_TIER_1_AUTHORITY`. Its sole exact command ran once from authorization commit "
    "`f0e9735bc3d9715dff4def01777210517e4330cb` and exited 1 after 347.7 seconds. Initial "
    "security and `pip check` passed; the exact 68-selector focused gate returned 20 passed and "
    "48 failed in 236.07 seconds. Static reconciliation established that 47 valid-entry selectors "
    "were rejected before state-root creation because their actual staged paths did not equal the "
    "236-character canonical maximum. Only the maximum-length case created a root; its broker "
    "then faced a case-sensitive Windows runtime-path guard and a verified noncanonical governing-"
    "role order before `broker-started.json`. The 48 results are not 48 independent defects, and "
    "the later session fixture could not have caused failures earlier in the same process. The "
    "root records pre-readiness `COORDINATOR_FAIL_CLOSED`. Candidate 49's preserved aggregate "
    "is one root, 10 files, 33,608 bytes, with a 2,357-byte ordered-manifest SHA-256 "
    "`D13B7EADD5B3F8713C08EE148030A26078B6CCB78C30B855BBA190B224A215C0`. Exact evidence is "
    "in [`manifests/ir_s1_replacement_full_candidate_49_execution_outcome.md`](manifests/ir_s1_"
    "replacement_full_candidate_49_execution_outcome.md). No Tier 1 authority was created or "
    "consumed."
)
CURRENT_CANDIDATE_48_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 48 execution outcome:** Candidate 48 is `EXECUTION_FAILED / "
    "NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / "
    "ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`. Its sole exact command ran once "
    "from authorization commit `5f88f5428e23d517cb823d029fd36ca2d54c58f2` and exited 1 "
    "after 96.1 seconds during initial security. `Get-IrS1PreservedFailureStates` lost its "
    "generic-list identity through PowerShell success-output enumeration, so `.ToArray()` was "
    "invoked on `System.String`. `pip check`, the 68-selector focused gate, coordinator, broker, "
    "and rehearsal never started. All 147 preserved failure-evidence roots remained exact. Exact "
    "evidence is in [`manifests/ir_s1_replacement_full_candidate_48_execution_outcome.md`]"
    "(manifests/ir_s1_replacement_full_candidate_48_execution_outcome.md). No Tier 1 authority "
    "was created or consumed."
)
CURRENT_CANDIDATE_47_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 47 independent review outcome:** Candidate 47 received `REJECT / ZERO_P1 / "
    "ZERO_P2 / ONE_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`be6ad13575cfeb4ae580d9347aeb855bd4fffed6`, parent "
    "`1f7ba56299f2b98013f632457d9660785d4777cc`, tree "
    "`bc8f07736a40c2311f2ee6ae6b0c3c8c037edb20`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `C73D461E5694A62780E7338185EC70557B929618EC50DA6DAACB463467706FFC`. "
    "The P3 was stale continuity metadata: `PROJECT_MEMORY.md` said `Last updated: October 1, "
    "2026` while recording Candidate 46 and Candidate 47 events from October 2. Candidate 32 "
    "established the same defect as P3, and Candidate 47's freeze required any P1, P2, or P3 "
    "to reject the exact bytes. Atomic staged publication, strict final retention, shared-writer "
    "removal, corrected security-function fingerprint, and all other reviewed static invariants "
    "reconciled. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_47_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_47_rejection.md). Candidate 47 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_46_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 46 independent review outcome:** Candidate 46 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ONE_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`1f7ba56299f2b98013f632457d9660785d4777cc`, parent "
    "`746ec10fc228cd2216af31db9aa4fe7de2fdf3df`, tree "
    "`837d20283e14f7368f11619b86e0a979b797651d`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `A1BD5DBC48E5208DCAD50E1A6D81F3B93F0660D0D2A669447ED1673B030A61D5`. "
    "The P1 was a stale mandatory exact source fingerprint: `Test-IrS1EntryContracts` is "
    "27,746 UTF-8 bytes at SHA-256 "
    "`D378C97ADEF661159086B88E6E470933339207B005205A090CB4D0E25D20DD23`, while Candidate "
    "46's freeze and mandatory static helper still pinned Candidate 45's "
    "`E5C081838FF88AD5B2358C8322DBF263861EC5D2B2200D19A3E25F81D9E8C23A`; mandatory "
    "selector `test_ir_s1_candidate23_security_contract_is_behaviorally_bound` therefore "
    "could not pass. The P3 was duplicated item number `30.` in `PROJECT_MEMORY.md`. Atomic "
    "staged publication, strict final retention, shared-writer removal, and all other reviewed "
    "static invariants reconciled. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_46_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_46_rejection.md). Candidate 46 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_45_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 45 independent review outcome:** Candidate 45 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`746ec10fc228cd2216af31db9aa4fe7de2fdf3df`, parent "
    "`ce8c3faf869d155f8de717e4d00a9ade4c2cfbb8`, tree "
    "`4c11e696346f099ac3e73c689241e8e82c12bcf4`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `DB6424AE449ADCE317466EA1FA6D484C9F2D270993FE966D01520D4187F6A0F8`. "
    "Its create-once publishers made final pathnames visible before their bytes were completely "
    "written, durably flushed, and closed, while peer reads explicitly permitted the live "
    "writer; a trusted scheduler interleaving could therefore expose zero-length, prefix-only, "
    "or pre-flush bytes and falsely fail the mandatory entry. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_45_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_45_rejection.md). Candidate 45 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_44_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 44 independent review outcome:** Candidate 44 received `REJECT / FIVE_P1 / "
    "ONE_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "static review using three independent tracks plus root reconciliation of exact commit "
    "`ce8c3faf869d155f8de717e4d00a9ade4c2cfbb8`, parent "
    "`e5e5b9189db842bd1aab1f6cf0f2d5287da990d9`, tree "
    "`54c0e9124608eda11fae4f14838fc3457c438863`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `854A55528BDB823FD7C67D88E28BA9C79B9C28170D88A69E189B24637F2A6707`. "
    "The five P1 findings were stale byte counts in the mandatory frozen-core identities; "
    "incomplete retained-registry capability shapes; undefined `expectSharedWriter` references "
    "that prevented both embedded C# helpers from compiling; failure to admit Candidate 43's "
    "exact 49-root aggregate into mandatory clean-state security; and path-derived boundary-"
    "wide `ShareWrite` that weakened the nonpublisher retained-path TOCTOU boundary. The P2 "
    "was the contradictory stale next-task handoff in `PROJECT_MEMORY.md`. Exact evidence is "
    "in [`manifests/ir_s1_replacement_full_candidate_44_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_44_rejection.md). Candidate 44 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_43_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 43 execution outcome:** Candidate 43 is `EXECUTION_FAILED / NOT_RUNTIME_"
    "APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED "
    "/ NO_TIER_1_AUTHORITY`. Its sole exact command ran once from authorization commit "
    "`94c946c5c48bc4d74831c8f660ec1df8b69c684d` and exited 1 after 437.6 seconds. Initial "
    "security and `pip check` passed; the exact 68-selector focused gate returned 19 passed and "
    "49 failed in 305.71 seconds. One selector used an invalid source-order assertion, while "
    "the other 48 stopped before fake-broker readiness because the retained state-evidence "
    "handles did not permit the other process's existing writer access. Candidate 43's "
    "distinct preserved aggregate is 49 roots, 491 files, 1,640,880 bytes, with a 107,813-byte "
    "ordered-manifest SHA-256 `0B7FD662E77581B6A11034CD10B30D5961909711514F741870EE11830EA0C2CA`. "
    "Exact evidence is in [`manifests/ir_s1_replacement_full_candidate_43_execution_outcome.md`]"
    "(manifests/ir_s1_replacement_full_candidate_43_execution_outcome.md). No Tier 1 authority "
    "was created or consumed."
)
CURRENT_CANDIDATE_42_REJECTION_ANCHOR: Final[str] = (
    "**Candidate 42 independent review outcome:** Candidate 42 received `REJECT / ONE_P1 / "
    "ZERO_P2 / ZERO_P3` from a fresh independent GPT-5.6 Sol / Ultra read-only exact-byte "
    "review of exact commit `9ca589f8c36e71c6903e88ee19c71147d7e254dc`, parent "
    "`3a349331574a164434132e19466df8e4242f8235`, tree "
    "`75a808db6394c4149b45ed2fe89ac6a143889e5c`, and exact 1,175-byte ordered-manifest "
    "SHA-256 `F617E89C21AEC1105BB1F4B835847825E97E42D13A62AB5D392AAA4D4268A354`. "
    "Its lifecycle-normalized whole-document template froze the dynamic `Status date: "
    "September 29, 2026` while allowing only the lifecycle line to change. A later accepted or "
    "authorized state could therefore pass initial security with stale canonical metadata, "
    "while truthfully advancing the date caused `phase.current` to fail. Exact evidence is in "
    "[`manifests/ir_s1_replacement_full_candidate_42_rejection.md`](manifests/ir_s1_"
    "replacement_full_candidate_42_rejection.md). Candidate 42 is rejected, unexecuted, not "
    "accepted, and prohibited from execution."
)
CURRENT_CANDIDATE_42_FREEZE_DATE_ANCHOR: Final[str] = (
    "**Candidate 42 freeze-preparation date:** September 29, 2026. This is a fixed historical "
    "fact and does not claim the date of any later lifecycle transition."
)
CURRENT_CANDIDATE_41_OUTCOME_ANCHOR: Final[str] = (
    "**Candidate 41 execution outcome:** Candidate 41 is `EXECUTION_FAILED / NOT_RUNTIME_"
    "APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED "
    "/ NO_TIER_1_AUTHORITY`. Its sole exact command ran once from authorization commit "
    "`a4cb0584ef29a65d49335b0360b4dc05d847ae41` and exited 1 after 126.5 seconds during "
    "initial security. The offline doctor returned 31 pass, one fail, and four info checks; "
    "only `phase.current` failed because the separate historical-anchor tuple required four "
    "exact sentences absent from the canonical phase document. `pip check`, the 68-selector "
    "focused gate, coordinator, broker, and rehearsal never started. Both preserved failure-"
    "evidence aggregates and all nine exact identities remained unchanged. Exact evidence is "
    "in [`manifests/ir_s1_replacement_full_candidate_41_execution_outcome.md`](manifests/ir_s1_"
    "replacement_full_candidate_41_execution_outcome.md). No Tier 1 authority was created or "
    "consumed."
)
CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS: Final[tuple[str, ...]] = (
    "**Latest reviewed candidate:**",
    "**Latest static-review outcome:**",
    "**Latest execution outcome:**",
    "**Status date:**",
)
CURRENT_CANDIDATE_LIFECYCLE_PLACEHOLDER: Final[str] = (
    "**Candidate 78 lifecycle:** `<GOVERNED_CANDIDATE_78_LIFECYCLE_PLACEHOLDER>`."
)
CURRENT_PHASE_TEMPLATE_BYTES: Final[int] = 262_170
CURRENT_PHASE_TEMPLATE_SHA256: Final[str] = (
    "F84E4E38B09FABB2171DA81AE027F70FE345ABF3547AB5BA21CD9F554E71C153"
)
CURRENT_CANDIDATE_LIFECYCLE_ANCHORS: Final[tuple[tuple[str, str], ...]] = (
    (
        "PENDING_FRESH_INDEPENDENT_REVIEW",
        "**Candidate 78 lifecycle:** `PENDING_FRESH_INDEPENDENT_REVIEW / UNEXECUTED / "
        "NOT_ACCEPTED / NOT_EXECUTABLE / STATIC_ONLY / NO_TIER_1_AUTHORITY`.",
    ),
    (
        "INDEPENDENTLY_APPROVED_AND_ACCEPTED",
        "**Candidate 78 lifecycle:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / "
        "UNEXECUTED / EXECUTION_NOT_AUTHORIZED / NOT_EXECUTABLE / STATIC_ONLY / "
        "NO_TIER_1_AUTHORITY`.",
    ),
    (
        "SEPARATELY_AUTHORIZED_FOR_ONE_EXACT_EXECUTION",
        "**Candidate 78 lifecycle:** `INDEPENDENTLY_APPROVED / EXPLICITLY_ACCEPTED / "
        "SEPARATELY_AUTHORIZED / ONE_EXACT_BOUNDED_OFFLINE_EXECUTION / UNEXECUTED / "
        "EXECUTABLE_ONCE / NO_TIER_1_AUTHORITY`.",
    ),
    (
        "EXECUTION_SUCCEEDED_PENDING_FRESH_INDEPENDENT_REVIEW",
        "**Candidate 78 lifecycle:** `EXECUTION_SUCCEEDED / RUNTIME_PROOF_PENDING_FRESH_"
        "INDEPENDENT_REVIEW / ONE_ATTEMPT_EXERCISED_AND_CLOSED / NOT_EXECUTABLE / "
        "NO_TIER_1_AUTHORITY`.",
    ),
    (
        "EXECUTION_FAILED_RETIRED",
        "**Candidate 78 lifecycle:** `EXECUTION_FAILED / NOT_RUNTIME_APPROVED / "
        "RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / ONE_ATTEMPT_EXERCISED_AND_CLOSED / "
        "NO_TIER_1_AUTHORITY`.",
    ),
    (
        "EXECUTION_SUCCEEDED_REVIEW_REJECTED",
        "**Candidate 78 lifecycle:** `EXECUTION_SUCCEEDED / RUNTIME_PROOF_REJECTED / "
        "NOT_RUNTIME_APPROVED / RETIRED_FROM_EXECUTION / MUST_NOT_BE_RERUN / "
        "ONE_ATTEMPT_EXERCISED_AND_CLOSED / NO_TIER_1_AUTHORITY`.",
    ),
    (
        "EXECUTION_SUCCEEDED_REVIEW_ACCEPTED",
        "**Candidate 78 lifecycle:** `EXECUTION_SUCCEEDED / RUNTIME_PROOF_INDEPENDENTLY_"
        "APPROVED / EXPLICITLY_ACCEPTED / OFFLINE_PROOF_COMPLETE / "
        "ONE_ATTEMPT_EXERCISED_AND_CLOSED / NOT_EXECUTABLE / NO_TIER_1_AUTHORITY`.",
    ),
)
DEFAULT_SILVER_PATH: Final[Path] = Path("data/silver")
DEFAULT_GOLD_PATH: Final[Path] = Path("data/gold")
DATA_SUFFIXES: Final[set[str]] = {".duckdb", ".parquet", ".arrow", ".feather"}
SKIPPED_DIRECTORIES: Final[set[str]] = {
    ".git",
    ".venv",
    ".venv.phase1d-previous",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".hypothesis",
}
GOVERNED_DOCTOR_FILES: Final[tuple[str, ...]] = (
    "AGENTS.md",
    "pyproject.toml",
    "docs/ARCHITECTURE_BLUEPRINT.md",
    "requirements.lock",
    "docs/manifests/phase3b_dependency_lock.md",
    "docs/CURRENT_PHASE.md",
    "config/base.yaml",
    "config/sources/yfinance.v1.yaml",
    ".env.example",
)


class DoctorAccessMode(StrEnum):
    """Explicit filesystem-access boundary for doctor diagnostics."""

    FULL = "FULL"
    OFFLINE_NO_PROTECTED_DATA = "OFFLINE_NO_PROTECTED_DATA"


class CheckStatus(StrEnum):
    """Stable doctor-check statuses."""

    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"
    INFO = "INFO"


@dataclass(frozen=True, slots=True)
class DoctorCheck:
    """One stable diagnostic result."""

    identifier: str
    status: CheckStatus
    explanation: str


@dataclass(frozen=True, slots=True)
class ProjectScan:
    """Evidence from a recursive scan that never follows reparse entries."""

    artifacts: tuple[Path, ...]
    reparse_entries: tuple[Path, ...]
    errors: tuple[str, ...]


def _project_scan_from_entries(
    entries: tuple[GovernedDirectoryEntry, ...],
) -> ProjectScan:
    """Classify one already-retained project-tree inventory."""
    artifacts: list[Path] = []
    reparse_entries: list[Path] = []
    for entry in entries:
        if is_reparse_stat(entry.stat_result):
            reparse_entries.append(entry.path)
            continue
        if not stat.S_ISREG(entry.stat_result.st_mode):
            continue
        suffix = entry.path.suffix.casefold()
        if suffix in DATA_SUFFIXES or entry.name.casefold().endswith((".duckdb.wal", ".wal")):
            artifacts.append(entry.path)
    return ProjectScan(tuple(sorted(artifacts)), tuple(sorted(reparse_entries)), ())


def _merge_project_scans(*scans: ProjectScan) -> ProjectScan:
    """Merge independent scan evidence without discarding any failure signal."""
    return ProjectScan(
        tuple(sorted({path for scan in scans for path in scan.artifacts})),
        tuple(sorted({path for scan in scans for path in scan.reparse_entries})),
        tuple(sorted({error for scan in scans for error in scan.errors})),
    )


@dataclass(frozen=True, slots=True)
class DoctorReport:
    """Complete diagnostic report."""

    tool_version: str
    current_checkpoint: str
    overall_status: str
    counts: dict[str, int]
    checks: tuple[DoctorCheck, ...]

    @property
    def exit_code(self) -> int:
        """Return one only when at least one check failed."""
        return 1 if self.counts[CheckStatus.FAIL] else 0

    def as_dict(self) -> dict[str, object]:
        """Return stable JSON-compatible report fields."""
        return {
            "tool_version": self.tool_version,
            "current_checkpoint": self.current_checkpoint,
            "overall_status": self.overall_status,
            "counts": self.counts,
            "checks": [asdict(check) for check in self.checks],
        }

    def to_json(self) -> str:
        """Serialize the report deterministically."""
        return json.dumps(self.as_dict(), indent=2, ensure_ascii=False)


def _result(identifier: str, condition: bool, passed: str, failed: str) -> DoctorCheck:
    return DoctorCheck(
        identifier,
        CheckStatus.PASS if condition else CheckStatus.FAIL,
        passed if condition else failed,
    )


def _current_candidate_semantics_are_consistent(
    current_phase_text: str,
    lifecycle_anchor: str,
) -> bool:
    """Require the complete Candidate 78 document to express one coherent current state."""
    lines = current_phase_text.splitlines()
    required_non_lifecycle_lines = (
        CURRENT_CANDIDATE_CONTROL_ANCHOR,
        CURRENT_CANDIDATE_ACTIVE_ANCHOR,
        CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR,
        CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR,
        CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR,
        CURRENT_CANDIDATE_77_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_76_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_75_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_74_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_73_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_72_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_71_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_70_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_69_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_68_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_67_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_66_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_65_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_64_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_63_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_62_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_61_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_60_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_59_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_58_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_57_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_56_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_55_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_54_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_53_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_52_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_51_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_50_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_49_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_48_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_47_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_46_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_45_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_44_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_43_OUTCOME_ANCHOR,
        CURRENT_CANDIDATE_42_REJECTION_ANCHOR,
        CURRENT_CANDIDATE_42_FREEZE_DATE_ANCHOR,
        CURRENT_CANDIDATE_41_OUTCOME_ANCHOR,
    )
    if any(lines.count(anchor) != 1 for anchor in required_non_lifecycle_lines):
        return False
    if any(label in current_phase_text for label in CURRENT_CANDIDATE_FORBIDDEN_DYNAMIC_LABELS):
        return False
    candidate_78_line = re.compile(r"candidate(?:[\t ]|\u00a0)+78", re.IGNORECASE)
    actual_candidate_lines = [
        line
        for line in lines
        if candidate_78_line.search(line)
        and line != CURRENT_CANDIDATE_77_AUTHORIZATION_HISTORY_ANCHOR
    ]
    expected_candidate_lines = [
        CURRENT_CANDIDATE_CONTROL_ANCHOR,
        CURRENT_CANDIDATE_ACTIVE_ANCHOR,
        lifecycle_anchor,
        CURRENT_CANDIDATE_AUTHORIZATION_RECORD_ANCHOR,
        CURRENT_CANDIDATE_OFFLINE_FREEZE_ANCHOR,
    ]
    return Counter(actual_candidate_lines) == Counter(expected_candidate_lines)


def _current_candidate_lifecycle_state(current_phase_text: str) -> str | None:
    """Return the Candidate 78 state only for exact bytes and coherent whole-document facts."""
    matched = [
        (state, anchor)
        for state, anchor in CURRENT_CANDIDATE_LIFECYCLE_ANCHORS
        if current_phase_text.count(anchor) == 1
    ]
    if len(matched) != 1:
        return None
    state, lifecycle_anchor = matched[0]
    normalized_phase = current_phase_text.replace(
        lifecycle_anchor,
        CURRENT_CANDIDATE_LIFECYCLE_PLACEHOLDER,
        1,
    )
    normalized_bytes = normalized_phase.encode("utf-8")
    if len(normalized_bytes) != CURRENT_PHASE_TEMPLATE_BYTES:
        return None
    if hashlib.sha256(normalized_bytes).hexdigest().upper() != CURRENT_PHASE_TEMPLATE_SHA256:
        return None
    if not _current_candidate_semantics_are_consistent(current_phase_text, lifecycle_anchor):
        return None
    return state


def _git(root: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", *arguments],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except OSError as exc:
        raise DoctorError("Git could not be invoked for a read-only doctor check.") from exc


def _git_output(root: Path, *arguments: str) -> tuple[bool, str]:
    completed = _git(root, *arguments)
    return completed.returncode == 0, completed.stdout.strip()


def _is_root_reparse(root: Path) -> bool:
    return is_reparse_stat(os.lstat(root))


DEFAULT_RAW_PATH: Final[Path] = Path("data/raw/yahoo")
"""Governed raw path used by ``raw.inventory`` when configuration does not validate."""


def _raw_inventory_check(root: Path, settings: Settings | None) -> DoctorCheck:
    """Reconcile the admitted raw inventory by re-hashing; absence is informational."""
    identifier = "raw.inventory"
    raw_path = DEFAULT_RAW_PATH if settings is None else settings.source.raw_path
    try:
        report = verify_current_raw_inventory(root, raw_path)
    except (MrieError, OSError) as exc:
        return DoctorCheck(
            identifier,
            CheckStatus.FAIL,
            f"Raw inventory could not be evaluated safely ({type(exc).__name__}).",
        )
    if report.status == "ABSENT":
        return DoctorCheck(identifier, CheckStatus.INFO, "No raw evidence inventory is present.")
    if report.status == "PASS":
        return DoctorCheck(
            identifier,
            CheckStatus.PASS,
            f"Raw inventory reconciles: {report.file_count} files, {report.byte_total} bytes, "
            f"aggregate {report.aggregate_sha256}.",
        )
    if report.status == "WARN":
        return DoctorCheck(
            identifier,
            CheckStatus.WARN,
            f"Raw inventory reconciles but {len(report.warnings)} entry(ies) have a link count "
            "other than one.",
        )
    return DoctorCheck(
        identifier,
        CheckStatus.FAIL,
        f"Raw inventory does not reconcile: {report.findings[0]}",
    )


def _manifest_lock_hash(root: Path) -> str:
    manifest = root / "docs/manifests/phase3b_dependency_lock.md"
    match = re.search(
        r"Lockfile SHA-256:\*\*\s*`([A-Fa-f0-9]{64})`",
        safe_read_text(manifest, root),
    )
    if match is None:
        raise GovernedFileError(
            "Checkpoint 3B dependency manifest contains no valid lockfile SHA-256."
        )
    return match.group(1).upper()


def _governed_file_failures(root: Path) -> tuple[str, ...]:
    """Return governed inputs that cannot cross the centralized safe-read boundary."""
    failures: list[str] = []
    for relative in GOVERNED_DOCTOR_FILES:
        try:
            safe_read_bytes(root / relative, root)
        except GovernedFileError:
            failures.append(relative)
    try:
        safe_read_bytes(root / ".env", root, required=False)
    except GovernedFileError:
        failures.append(".env")
    return tuple(failures)


def scan_project_tree(
    root: Path,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> ProjectScan:
    """Scan project files without descending through links, reparses, or unsafe paths."""
    if not isinstance(access_mode, DoctorAccessMode):
        raise DoctorError("Doctor access mode is invalid.")
    errors: list[str] = []
    try:
        root_stat = os.lstat(root)
    except OSError as exc:
        return ProjectScan((), (), (f"Cannot inspect scan root ({type(exc).__name__}).",))
    if is_reparse_stat(root_stat):
        return ProjectScan((), (root,), ())
    if not stat.S_ISDIR(root_stat.st_mode):
        return ProjectScan((), (), ("Scan root is not a directory.",))

    try:
        protected_exclusions = (
            ("data/raw", "data/private")
            if access_mode is DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA
            else ()
        )
        with hold_governed_directory_inventory(
            root,
            root,
            recursive=True,
            skip_root_directory_names=SKIPPED_DIRECTORIES,
            skip_relative_directory_paths=protected_exclusions,
        ) as entries:
            scan = _project_scan_from_entries(entries)
    except (GovernedFileError, OSError) as exc:
        errors.append(f"Cannot scan {root} ({type(exc).__name__}).")
        return ProjectScan((), (), tuple(sorted(errors)))
    return scan


def _manifested_paths(root: Path, manifest_path: Path) -> tuple[tuple[str, str], ...]:
    """Return (project-relative path, sha256) pairs listed by a silver or gold manifest."""
    if manifest_path.name == GOLD_MANIFEST_NAME:
        gold, _ = load_gold_manifest(manifest_path, root)
        return tuple((artifact.path, artifact.sha256) for artifact in gold.artifacts)
    silver, _ = load_silver_snapshot_manifest(manifest_path, root)
    return tuple((partition.path, partition.sha256) for partition in silver.partitions)


def _authorized_manifested_artifacts(
    root: Path, layers: tuple[tuple[Path, str], ...]
) -> frozenset[str]:
    """Return manifested silver/gold artifacts whose bytes re-hash to their recorded identity."""
    authorized: set[str] = set()
    for layer_root, manifest_name in layers:
        try:
            if is_reparse_stat(os.lstat(layer_root)) or not layer_root.is_dir():
                continue
            candidates = sorted(os.scandir(layer_root), key=lambda entry: entry.name)
        except OSError:
            continue
        for entry in candidates:
            try:
                if is_reparse_stat(entry.stat(follow_symlinks=False)) or not entry.is_dir(
                    follow_symlinks=False
                ):
                    continue
                manifest_path = Path(entry.path) / MANIFEST_DIRECTORY_NAME / manifest_name
                for relative, sha256 in _manifested_paths(root, manifest_path):
                    artifact_path = resolve_project_path(relative, root, require_exists=True)
                    digest = hashlib.sha256(safe_read_bytes(artifact_path, root)).hexdigest()
                    if digest.upper() == sha256:
                        authorized.add(os.path.normcase(os.path.abspath(artifact_path)))
            except (MrieError, OSError):
                continue
    return frozenset(authorized)


def _build_project_scope_checks(
    project_scan: ProjectScan,
    warehouse: WarehouseStatus | None,
    warehouse_failure: str,
    intended_database: Path,
    authorized_artifacts: frozenset[str] = frozenset(),
    *,
    complete_data_scope: bool = True,
) -> tuple[DoctorCheck, ...]:
    """Build project-scan and data-scope checks from retained immutable evidence."""
    unexpected_artifacts = tuple(
        artifact
        for artifact in project_scan.artifacts
        if os.path.normcase(os.path.abspath(artifact))
        != os.path.normcase(os.path.abspath(intended_database))
        and os.path.normcase(os.path.abspath(artifact)) not in authorized_artifacts
    )
    data_scope_valid = (
        warehouse is not None
        and not unexpected_artifacts
        and not project_scan.errors
        and not project_scan.reparse_entries
    )
    if unexpected_artifacts:
        data_scope_failure = f"Found {len(unexpected_artifacts)} unauthorized data artifact(s)."
    elif project_scan.errors:
        data_scope_failure = "Data scope cannot be verified because the project scan failed."
    elif project_scan.reparse_entries:
        data_scope_failure = "Data scope cannot be verified across a runtime reparse entry."
    else:
        data_scope_failure = "The governed warehouse is unavailable or invalid."
    data_scope_check = (
        _result(
            "data.scope",
            data_scope_valid,
            "Only the governed DuckDB warehouse and manifested silver or gold artifacts exist; "
            "no unmanifested columnar or WAL artifact exists.",
            data_scope_failure,
        )
        if complete_data_scope
        else DoctorCheck(
            "data.scope",
            CheckStatus.INFO,
            "Protected data subtrees were deliberately not inspected in offline code-only mode; "
            "full data-scope verification was not performed.",
        )
    )
    return (
        _result(
            "root.runtime_reparse",
            not project_scan.reparse_entries,
            "No runtime reparse entry exists in the scanned project tree.",
            f"Found {len(project_scan.reparse_entries)} runtime reparse entry or entries.",
        ),
        _result(
            "root.scan",
            not project_scan.errors,
            "Project scan completed without an inspection error.",
            f"Project scan failed closed with {len(project_scan.errors)} error or errors.",
        ),
        _result(
            "warehouse.file",
            warehouse is not None,
            "The governed project-local DuckDB warehouse is a unique regular file.",
            f"The governed warehouse could not be opened safely: {warehouse_failure}",
        ),
        _result(
            "warehouse.migrations",
            warehouse is not None and warehouse.is_current,
            "Warehouse migration history is checksum-valid and current.",
            "Warehouse migration history is unavailable, invalid, or not current.",
        ),
        data_scope_check,
    )


def _collect_project_scope_checks(
    root: Path,
    intended_database: Path,
    initial_scan: ProjectScan,
    silver_root: Path = DEFAULT_SILVER_PATH,
    gold_root: Path = DEFAULT_GOLD_PATH,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> tuple[DoctorCheck, ...]:
    """Retain project-tree provenance through warehouse and data-scope evaluation."""
    try:
        protected_exclusions = (
            ("data/raw", "data/private")
            if access_mode is DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA
            else ()
        )
        with hold_governed_directory_inventory(
            root,
            root,
            recursive=True,
            skip_root_directory_names=SKIPPED_DIRECTORIES,
            skip_relative_directory_paths=protected_exclusions,
        ) as entries:
            project_scan = _merge_project_scans(
                initial_scan,
                _project_scan_from_entries(entries),
            )
            try:
                warehouse = read_database_status(intended_database, root)
            except MrieError as exc:
                warehouse = None
                warehouse_failure = str(exc)
            else:
                warehouse_failure = ""
            checks = _build_project_scope_checks(
                project_scan,
                warehouse,
                warehouse_failure,
                intended_database,
                _authorized_manifested_artifacts(
                    root,
                    (
                        (root / silver_root, SNAPSHOT_MANIFEST_NAME),
                        (root / gold_root, GOLD_MANIFEST_NAME),
                    ),
                ),
                complete_data_scope=access_mode is DoctorAccessMode.FULL,
            )
    except (GovernedFileError, OSError) as exc:
        failed_scan = _merge_project_scans(
            initial_scan,
            ProjectScan(
                (),
                (),
                (f"Cannot retain project scan provenance ({type(exc).__name__}).",),
            ),
        )
        return _build_project_scope_checks(
            failed_scan,
            None,
            "project scan provenance could not be retained",
            intended_database,
            complete_data_scope=access_mode is DoctorAccessMode.FULL,
        )
    return checks


def _scan_import_tree_for_reparse(
    start: Path, root: Path
) -> tuple[tuple[Path, ...], tuple[str, ...]]:
    """Inspect one handle-bound import-tree inventory without following reparses."""
    reparse_entries: list[Path] = []
    errors: list[str] = []
    try:
        with hold_governed_directory_inventory(start, root, recursive=True) as entries:
            reparse_entries.extend(
                entry.path for entry in entries if is_reparse_stat(entry.stat_result)
            )
    except (GovernedFileError, OSError) as exc:
        errors.append(f"Cannot scan import path {start} ({type(exc).__name__}).")
    return tuple(sorted(reparse_entries)), tuple(sorted(errors))


def _assess_python_environment(root: Path) -> tuple[bool, bool, str | None]:
    """Bind import-path safety and package metadata to one retained venv snapshot."""
    expected_venv = root / ".venv"
    python_inside = os.path.commonpath(
        (
            os.path.normcase(os.path.abspath(sys.executable)),
            os.path.normcase(os.path.abspath(expected_venv)),
        )
    ) == os.path.normcase(os.path.abspath(expected_venv))
    if not python_inside:
        return False, False, None

    try:
        inspect_existing_components(Path(sys.executable), root)
        for raw_path in sys.path:
            candidate = Path(os.path.abspath(raw_path or root))
            if is_path_within(candidate, root):
                inspect_existing_components(candidate, root)

        client_version: str | None = None
        with hold_governed_directory_inventory(
            expected_venv,
            root,
            recursive=True,
        ) as entries:
            if any(is_reparse_stat(entry.stat_result) for entry in entries):
                return True, False, None
            try:
                client_version = installed_yfinance_version(root)
            except (
                MrieError,
                OSError,
                UnicodeError,
                ValueError,
                AttributeError,
                TypeError,
            ):
                client_version = None
    except (GovernedFileError, PathContainmentError, OSError):
        return True, False, None
    return True, True, client_version


def _ignored(root: Path, probe: str) -> bool:
    completed = _git(root, "check-ignore", "--quiet", "--no-index", "--", probe)
    return completed.returncode == 0


def _contains_obvious_secret(root: Path) -> bool:
    secret_value = re.compile(
        r"(?i)(-----BEGIN [A-Z ]*PRIVATE KEY-----|\bsk-[a-z0-9]{16,}|"
        r"(?:password|secret|token|api_?key|credential|authorization)\s*[:=]\s*[^\s#]+)"
    )
    return any(
        secret_value.search(safe_read_text(root / relative, root)) is not None
        for relative in (".env.example", "config/base.yaml")
    )


def _configuration_has_external_path(root: Path) -> bool:
    path_pattern = re.compile(r"(?i)(?:[A-Z]:\\[^\r\n'\"#]+|\\\\[^\r\n'\"#]+)")
    for relative in ("config/base.yaml", ".env.example"):
        text = safe_read_text(root / relative, root)
        for match in path_pattern.findall(text):
            value = match.strip()
            if PureWindowsPath(value).anchor.startswith("\\\\"):
                return True
            if not is_path_within(Path(value), root):
                return True
    return False


def collect_checks(
    root: Path = AUTHORIZED_ROOT,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> tuple[DoctorCheck, ...]:
    """Collect the governed read-only checks in their stable order."""
    if not isinstance(access_mode, DoctorAccessMode):
        raise DoctorError("Doctor access mode is invalid.")
    checks: list[DoctorCheck] = []
    try:
        root_stat = os.lstat(root)
        root_safe = not is_reparse_stat(root_stat) and stat.S_ISDIR(root_stat.st_mode)
        resolved_root = root.resolve(strict=True) if root_safe else root
    except OSError:
        root_safe = False
        resolved_root = root
    exact_root = root_safe and os.path.normcase(os.path.abspath(resolved_root)) == os.path.normcase(
        os.path.abspath(AUTHORIZED_ROOT)
    )
    checks.append(
        _result("root.exact", exact_root, "Root is the authorized MRIE root.", "Root mismatch.")
    )

    try:
        validate_project_root(root, markers=GOVERNED_MARKERS)
    except ProjectRootError as exc:
        markers_safe = False
        marker_explanation = str(exc)
    else:
        markers_safe = True
        marker_explanation = "All governed root markers are real in-root files."
    checks.append(
        _result(
            "root.markers",
            markers_safe,
            marker_explanation,
            marker_explanation,
        )
    )
    governed_failures = _governed_file_failures(root)
    governed_failure_text = ", ".join(governed_failures)
    checks.append(
        _result(
            "files.governed_safe",
            not governed_failures,
            "Every governed runtime and doctor input passed safe-read inspection.",
            f"Governed safe-read inspection failed for: {governed_failure_text}",
        )
    )
    checks.append(
        _result(
            "root.reparse",
            not _is_root_reparse(root),
            "Root is not a reparse point.",
            "Root is a symlink, junction, or reparse point.",
        )
    )

    python_inside, python_paths_safe, client_version = _assess_python_environment(root)
    checks.append(
        _result(
            "python.executable",
            python_inside and python_paths_safe,
            "Active Python and project-local import paths are in-root without reparses.",
            "Active Python is outside the MRIE .venv or uses an unsafe project-local path.",
        )
    )
    checks.append(
        _result(
            "python.version",
            sys.version_info[:2] == (3, 12),
            f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} is approved.",
            "Python is not version 3.12.x.",
        )
    )

    git_root_ok, git_root = _git_output(root, "rev-parse", "--show-toplevel")
    checks.append(
        _result(
            "git.root",
            git_root_ok
            and os.path.normcase(git_root.replace("/", "\\")) == os.path.normcase(str(root)),
            "Git root is exactly the MRIE root.",
            "Git root does not match the MRIE root.",
        )
    )
    branch_ok, branch = _git_output(root, "branch", "--show-current")
    checks.append(
        _result(
            "git.branch",
            branch_ok and branch == "main",
            "Branch is main.",
            f"Branch is {branch!r}.",
        )
    )
    remote_ok, remotes = _git_output(root, "remote")
    checks.append(
        _result(
            "git.remote", remote_ok and not remotes, "No Git remote exists.", "A Git remote exists."
        )
    )

    stage_ok, staged = _git_output(root, "ls-files", "--stage")
    no_gitlink = stage_ok and not any(line.startswith("160000 ") for line in staged.splitlines())
    no_gitlink = no_gitlink and not (root / ".gitmodules").exists()
    checks.append(
        _result(
            "git.gitlink",
            no_gitlink,
            "No gitlink or submodule exists.",
            "A gitlink or submodule exists.",
        )
    )

    worktree_ok, worktrees = _git_output(root, "worktree", "list", "--porcelain")
    worktree_paths = [line[9:] for line in worktrees.splitlines() if line.startswith("worktree ")]
    one_worktree = (
        worktree_ok
        and len(worktree_paths) == 1
        and os.path.normcase(worktree_paths[0].replace("/", "\\")) == os.path.normcase(str(root))
    )
    checks.append(
        _result(
            "git.worktree",
            one_worktree,
            "One MRIE-root worktree exists.",
            "Worktree layout is not governed.",
        )
    )

    status_ok, status = _git_output(root, "status", "--porcelain=v1")
    status_message = (
        "Working tree is clean." if not status else "Working tree has development changes."
    )
    checks.append(
        DoctorCheck(
            "git.status",
            CheckStatus.INFO if status_ok else CheckStatus.FAIL,
            status_message if status_ok else "Git status could not be read.",
        )
    )

    checks.append(
        _result(
            "file.pyproject",
            "pyproject.toml" not in governed_failures,
            "pyproject.toml exists.",
            "pyproject.toml is missing or unsafe.",
        )
    )
    lock_path = root / "requirements.lock"
    checks.append(
        _result(
            "file.lock",
            "requirements.lock" not in governed_failures,
            "requirements.lock exists.",
            "requirements.lock is missing or unsafe.",
        )
    )
    try:
        recorded_hash = _manifest_lock_hash(root)
        actual_hash = hashlib.sha256(safe_read_bytes(lock_path, root)).hexdigest().upper()
    except GovernedFileError:
        recorded_hash = None
        actual_hash = None
    checks.append(
        _result(
            "lock.sha256",
            recorded_hash is not None and actual_hash is not None and recorded_hash == actual_hash,
            "Lock hash matches the Checkpoint 3B dependency record.",
            "Lock hash does not match the Checkpoint 3B dependency record.",
        )
    )

    try:
        settings = load_settings(
            root=root,
            inspect_source_storage=access_mode is DoctorAccessMode.FULL,
        )
    except MrieError as exc:
        settings = None
        checks.append(DoctorCheck("config.valid", CheckStatus.FAIL, str(exc)))
    else:
        checks.append(
            DoctorCheck("config.valid", CheckStatus.PASS, "Configuration loads and validates.")
        )

    checks.append(
        _result(
            "source.network_default_off",
            settings is not None and settings.source.network_enabled is False,
            "Committed source configuration remains network-disabled by default.",
            "Committed source configuration does not fail closed on network access.",
        )
    )

    source_mapping: YFinanceMapping | None
    try:
        source_mapping = load_yfinance_mapping(root)
    except MrieError:
        source_mapping = None
        checks.append(
            DoctorCheck(
                "source.mapping",
                CheckStatus.FAIL,
                "The governed yfinance source mapping is missing, unsafe, or invalid.",
            )
        )
    else:
        checks.append(
            DoctorCheck(
                "source.mapping",
                CheckStatus.PASS,
                "The governed yfinance source mapping is valid.",
            )
        )

    client_compatible = source_mapping is not None and client_version is not None
    checks.append(
        _result(
            "source.client_version",
            client_compatible,
            f"Installed yfinance {client_version} is compatible with the governed mapping.",
            "Installed yfinance is missing or incompatible with the governed mapping.",
        )
    )

    configured_paths: list[tuple[Path, bool]] = (
        []
        if settings is None
        else [
            *(
                (
                    path,
                    access_mode is DoctorAccessMode.FULL or name != "raw",
                )
                for name, path in settings.paths.model_dump().items()
            ),
            (settings.logging.jsonl_path, True),
            (settings.source.raw_path, access_mode is DoctorAccessMode.FULL),
            (settings.source.cache_path, access_mode is DoctorAccessMode.FULL),
        ]
    )
    paths_inside = settings is not None
    paths_reparse_safe = settings is not None
    for configured_path, inspect_components in configured_paths:
        try:
            if inspect_components:
                resolve_project_path(configured_path, root)
                inspect_existing_components(configured_path, root)
            else:
                resolve_project_path_lexically(configured_path, root)
        except MrieError:
            paths_inside = False
            paths_reparse_safe = False
    checks.append(
        _result(
            "config.paths",
            paths_inside,
            "All configured paths are inside MRIE.",
            "A configured path escapes MRIE.",
        )
    )
    if paths_reparse_safe and access_mode is DoctorAccessMode.OFFLINE_NO_PROTECTED_DATA:
        checks.append(
            DoctorCheck(
                "config.reparse",
                CheckStatus.INFO,
                "Protected source-storage leaves were deliberately not inspected; other "
                "configured paths contain no observed reparse escape.",
            )
        )
    else:
        checks.append(
            _result(
                "config.reparse",
                paths_reparse_safe,
                "Governed paths contain no reparse escape.",
                "A governed path contains a reparse escape.",
            )
        )
    intended_database = root / "data/warehouse/mrie.duckdb"
    configured_database = None if settings is None else settings.paths.database
    database_configured_exactly = configured_database is not None and os.path.normcase(
        os.path.abspath(configured_database)
    ) == os.path.normcase(os.path.abspath(intended_database))
    checks.append(
        _result(
            "config.database",
            database_configured_exactly,
            "Configured database is exactly the governed warehouse path.",
            "Configured database is not the governed warehouse path.",
        )
    )

    checks.append(
        _result(
            "ignore.env",
            _ignored(root, ".env"),
            ".env is ignored by Git.",
            ".env is not ignored by Git.",
        )
    )
    checks.append(
        _result(
            "ignore.venv",
            _ignored(root, ".venv/probe"),
            ".venv is ignored by Git.",
            ".venv is not ignored by Git.",
        )
    )
    artifact_ignores = all(
        _ignored(root, probe)
        for probe in (
            "data/warehouse/probe.duckdb",
            "data/warehouse/probe.duckdb.wal",
            "data/raw/probe.parquet",
            "data/raw/probe.arrow",
            "data/raw/probe.feather",
            "data/raw/yahoo/probe.json",
            "data/cache/yfinance/probe.sqlite",
        )
    )
    checks.append(
        _result(
            "ignore.data",
            artifact_ignores,
            "Database, acquired-data, and client-cache artifacts are ignored.",
            "A governed data artifact is not ignored.",
        )
    )

    checks.extend(
        _collect_project_scope_checks(
            root,
            intended_database,
            scan_project_tree(root, access_mode=access_mode),
            DEFAULT_SILVER_PATH if settings is None else settings.paths.silver,
            DEFAULT_GOLD_PATH if settings is None else settings.paths.gold,
            access_mode=access_mode,
        )
    )
    if access_mode is DoctorAccessMode.FULL:
        checks.append(_raw_inventory_check(root, settings))
    else:
        checks.append(
            DoctorCheck(
                "raw.inventory",
                CheckStatus.INFO,
                "Raw inventory was deliberately not opened in offline code-only mode.",
            )
        )
    required_directories = (
        "config",
        "data",
        "docs",
        "logs",
        "models",
        "reports",
        "scripts",
        "src",
        "tasks",
        "tests",
    )
    missing_directories = [name for name in required_directories if not (root / name).is_dir()]
    checks.append(
        _result(
            "directories.required",
            not missing_directories,
            "Required directories exist.",
            f"Missing directories: {', '.join(missing_directories)}",
        )
    )
    try:
        examples_safe = not _contains_obvious_secret(root)
        examples_failure = "An obvious secret value appears in approved configuration."
    except GovernedFileError:
        examples_safe = False
        examples_failure = "Approved configuration examples could not be read safely."
    checks.append(
        _result(
            "secrets.examples",
            examples_safe,
            "Examples contain no obvious secret value.",
            examples_failure,
        )
    )

    try:
        current_phase_text = safe_read_text(root / "docs/CURRENT_PHASE.md", root)
        candidate_lifecycle_state = _current_candidate_lifecycle_state(current_phase_text)
        phase_current = candidate_lifecycle_state is not None
        phase_failure = (
            "CURRENT_PHASE.md does not match the exact Candidate 78 whole-document lifecycle-"
            "normalized template with fixed Candidate 77 and Candidate 76 execution-outcome anchors, "
            "Candidate 75 rejection, "
            "Candidate 74 execution-outcome, Candidate 73, "
            "Candidate 72, and Candidate 71 rejections, Candidate "
            "70, Candidate 69, "
            "Candidate 68, Candidate "
            "67, Candidate 66, Candidate 65, and Candidate 64 execution-outcome anchors, Candidate "
            "63 rejection, "
            "Candidate 62 "
            "execution-outcome, Candidate 61 rejection, Candidate 60 and Candidate 59 execution-"
            "outcomes, Candidate 58 rejection, Candidate 57, Candidate 56, and Candidate 55 "
            "execution-outcome anchors, Candidate 54 rejection, Candidate 53 execution-outcome, "
            "fixed Candidate 52, Candidate 51, and Candidate 50 rejections, Candidate 49 and "
            "Candidate 48 outcomes, Candidate 47, Candidate 46, Candidate 45, Candidate 44, and "
            "Candidate 42 rejection anchors, fixed Candidate 43 and Candidate 41 execution-outcome "
            "anchors, the fixed Candidate 42 freeze-preparation date, exactly one coherent pending-"
            "review, accepted, separately-authorized, execution-failed, execution-succeeded-pending-"
            "review, execution-succeeded-review-rejected, or execution-succeeded-review-accepted "
            "state, and no obsolete dynamic review, execution, or status-date labels."
        )
    except GovernedFileError:
        phase_current = False
        candidate_lifecycle_state = None
        phase_failure = "CURRENT_PHASE.md could not be read safely."
    checks.append(
        _result(
            "phase.current",
            phase_current,
            (
                f"CURRENT_PHASE.md identifies {CURRENT_PHASE_SUBSTRING}; "
                f"candidate status: {CURRENT_CANDIDATE_STATUS}; "
                f"lifecycle state: {candidate_lifecycle_state}."
            ),
            phase_failure,
        )
    )
    remote_recheck_ok, remote_recheck = _git_output(root, "remote")
    checks.append(
        _result(
            "git.remote_confirmed",
            remote_recheck_ok and not remote_recheck,
            "No MRIE Git remote exists.",
            "An MRIE Git remote exists.",
        )
    )
    try:
        runtime_paths_safe = not _configuration_has_external_path(root)
        runtime_paths_failure = "Approved configuration contains a prohibited runtime path."
    except GovernedFileError:
        runtime_paths_safe = False
        runtime_paths_failure = "Approved configuration could not be read safely."
    checks.append(
        _result(
            "config.runtime_paths",
            runtime_paths_safe,
            "Approved configuration contains no prohibited runtime path.",
            runtime_paths_failure,
        )
    )
    return tuple(checks)


def build_report(checks: tuple[DoctorCheck, ...]) -> DoctorReport:
    """Summarize checks without changing their evidence."""
    counted = Counter(check.status.value for check in checks)
    counts = {status.value: counted[status.value] for status in CheckStatus}
    overall = "FAIL" if counts[CheckStatus.FAIL] else "PASS"
    return DoctorReport(__version__, CURRENT_CHECKPOINT, overall, counts, checks)


def run_doctor(
    root: Path = AUTHORIZED_ROOT,
    *,
    access_mode: DoctorAccessMode = DoctorAccessMode.FULL,
) -> DoctorReport:
    """Run the read-only diagnostics and return a report."""
    return build_report(collect_checks(root, access_mode=access_mode))


def render_human(report: DoctorReport) -> str:
    """Render concise human-readable diagnostics."""
    lines = [
        f"MRIE doctor {report.tool_version}",
        f"Current checkpoint: {report.current_checkpoint}",
        "",
    ]
    lines.extend(
        f"[{check.status.value}] {check.identifier}: {check.explanation}" for check in report.checks
    )
    counts = " ".join(f"{name}={count}" for name, count in report.counts.items())
    lines.extend(("", f"Counts: {counts}", f"Overall: {report.overall_status}"))
    return "\n".join(lines)
