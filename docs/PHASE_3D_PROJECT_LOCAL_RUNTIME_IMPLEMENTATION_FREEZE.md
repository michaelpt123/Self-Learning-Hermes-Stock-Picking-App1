# Phase 3D Project-Local Runtime Implementation-Freeze Preconditions — Design Only

## Status

This document is a Rule 74 design candidate. Its lifecycle is:

`PROJECT_LOCAL_RUNTIME_IMPLEMENTATION_FREEZE_PLAN_CANDIDATE / PENDING_FRESH_INDEPENDENT_REVIEW / DOCUMENTATION_ONLY / REQUIRED_PROVIDER_CLASS_WINDOWS_FILTER_MANAGER_MINIFILTER / NO_FEASIBLE_PROVIDER_IDENTITY_PROVED / EXACT_PROVIDER_BYTES_UNSET / NATIVE_BOOTSTRAP_BYTES_UNSET / EXTERNAL_GIT_CLOSURE_UNSET / RUNTIME_INPUT_UNSET / POWERSHELL7_UNAVAILABLE / RULE71_ENTRYPOINT_NOT_EXECUTABLE / PROVISIONING_UNAUTHORIZED / IMPLEMENTATION_BLOCKED / EXECUTION_UNAUTHORIZED / AUTHORIZED_REPRODUCTION_DORMANT / NO_TIER_1_AUTHORITY`

This document does not select executable provider bytes, authorize implementation,
or make the Rule 71 entry point executable. It records why implementation must
remain blocked and freezes the conditions that a future separately authorized
implementation proposal would have to satisfy.

## Precedence and controlling identities

The accepted Rule 72 contract in
`docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md` controls every runtime,
containment, budget, recovery, and evidence requirement. If this document can
be read to weaken or conflict with that accepted contract, the accepted
contract controls and the proposed action stops.

The controlling source baseline remains:

- branch `main`;
- commit `f67f24d4e8f5feb11f6972d428e8ed30fbf9d349`;
- parent `0101e8acf4b6bd748655938e34c323680e998fd5`; and
- tree `8168820e6295a2561d8ad18110b685b365b891c0`.

The accepted entry contract is immutable at 121,228 bytes and SHA-256
`8DF97BF02A5568AD595A2C885C99CAF9CC55A8849622C87FA811B3EA28605EB7`.
Its accepted external lifecycle is governed by Rule 73; its internal
freeze-time lifecycle must not be rewritten.

Rule 74 began from the externally accepted Rule 73 record:

- `docs/CURRENT_PHASE.md`: 291,510 bytes, SHA-256
  `444F5C0270439405537C90A121070DCFB2384AB3B0976BE2E54909371E71C0E6`;
- `docs/PROJECT_MEMORY.md`: 414,765 bytes, SHA-256
  `7C9D221ECDE29A5CB8192CD7F77B0234D53392B47F87A05A77614FFB8CFBEBB3`;
- append-only `docs/timeline/PROJECT_TIMELINE.md`: 906,571 bytes, SHA-256
  `D8D0C03401DB73D76DF7CF2C81B16C731F1071BD10AECDD343A33BFA31DCC385`.

The timeline identity above is the Rule 74 immutable prefix. Every Rule 74
timeline byte must begin strictly after byte 906,571. The earlier immutable
830,719-byte, 836,321-byte, 879,946-byte, and 902,237-byte prefixes remain
nested and byte-identical.

The accepted data and dependency anchors remain:

- `requirements.lock` SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`;
- admitted raw snapshot-manifest SHA-256
  `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`;
- accepted 2,425,116-byte silver partition SHA-256
  `C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222`;
- accepted silver manifest SHA-256
  `0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986`;
  and
- accepted silver record count 45,729.

These identities are references only. Rule 74 does not authorize reading,
hashing, verifying, or changing the corresponding runtime or protected data.

## Exact Rule 74 scope

Rule 74 permits only:

1. creation of this document;
2. updates to `docs/CURRENT_PHASE.md`;
3. updates to `docs/PROJECT_MEMORY.md`;
4. an append strictly after the 906,571-byte immutable prefix of
   `docs/timeline/PROJECT_TIMELINE.md`;
5. project-local static checks of the resulting candidate; and
6. fresh independent review of the exact four-document freeze.

This narrowly supersedes Rule 71's 16-path stop only for these four Rule 74
documentation paths. Rule 71's original 16 paths and lifecycle otherwise remain
unchanged. A fifth Rule 74 path, or an eighteenth total dirty path, stops this
action.

Rule 74 authorizes no runtime, archive, or attachment intake or hashing; no
source, script, test, configuration, lockfile, dependency, or `.venv` change;
no native source or binary creation; no compilation, signing, driver/service
installation, registry or ACL change, host feature enablement, provisioning,
or governed-runtime execution; no PowerShell substitution; no protected-data or
accepted-artifact access; no network, `M:`, elevation, host-security, migration,
staging, commit, live reproduction, irreversible, or Tier 1 action; no
outside-root artifact or runtime-closure inspection or mutation beyond the
configured Git executable's permitted read-only repository static checks and
Windows PowerShell 5.1's permitted parser-only checks; and no Rule 71
acceptance, Phase 3 acceptance, or Phase 3 closure.

## Feasibility decision: implementation remains blocked

No elevation-free Windows mechanism is currently proved to satisfy the
accepted Rule 72 filesystem contract on the canonical project layout and the
absolute external Git runtime. The contract simultaneously requires:

- operating-system-enforced, deny-by-default read and write policy before the
  first loader or target file access;
- exact pathname and direct-object control across the project-local runtime,
  canonical `.venv`, governed child workspaces, Windows system files, and the
  frozen external Git closure;
- inherited descendant containment without relaxation;
- pre-operation enforcement of file, directory, and logical-byte budgets;
- complete allowed and denied access evidence; and
- fail-closed behavior on policy, controller, telemetry, or process-identity
  uncertainty.

The feasibility disposition is therefore:

`FILESYSTEM_CONTAINMENT_PROVIDER_UNSELECTED / NO_ELEVATION_FREE_EXACT_PROVIDER_PROVED / IMPLEMENTATION_HARD_REFUSED`

The only presently credible provider *class* is a signed Windows Filter Manager
minifilter combined with a reviewed user-mode controller and the accepted Job,
token, handle, and native-bootstrap controls. That class is a design conclusion,
not a provider selection. No exact driver, publisher, version, source, binary,
signature, catalog, INF, service name, altitude, control protocol, installation
path, or uninstall/recovery procedure is known or approved. Installing or
activating such a driver would be a separately reviewed Tier 1 host mutation.
The provider would also become an explicit trusted-host dependency, so it cannot
be silently described as a wholly project-local solution.

### Provider feasibility matrix

| Candidate mechanism | Useful property | Decisive gap under Rule 72 | Disposition |
| --- | --- | --- | --- |
| Windows Job Object | Atomic process-tree membership, limits, termination, and descendant accounting | Does not restrict filesystem reads or writes and does not provide access telemetry | Required companion control only |
| Environment, Python isolation flags, handle allowlists | Removes ambient inputs and narrows inherited authority | Native code can open arbitrary paths permitted by the token; not OS filesystem containment | Required defense in depth only |
| Restricted token or low-integrity token | Narrows SID privileges and ACL-authorized access | Cannot express the required exact arbitrary path allowlist without ACE changes; canonical Program Files/System32/project objects are not uniformly accessible under a unique exact identity | Insufficient alone |
| AppContainer or capability SID | Kernel-enforced token/ACL boundary | Broad existing grants expose unlisted paths; unique access requires object ACE changes; registered profiles introduce outside-root state; exact per-open telemetry and logical-byte ceilings are absent | Rejected as sole provider; any composite use requires a new Tier 1 design |
| ACL overlay | Can deny or allow named principals on controlled objects | Non-elevated Rule 74 cannot rewrite all required project, Program Files, or system objects; broad grants remain; rollback and concurrent mutation are unproved | Infeasible in current authority |
| ProjFS or another user-mode projected view | Can present a curated namespace | Does not by itself deny direct access to original paths, enforce every write form, or prove complete access evidence | Insufficient alone |
| Python audit hooks, injected hooks, DLL detours, or file watchers | May observe cooperative or selected calls | Bypassable by native code and late relative to loader/native access; cannot be the security boundary | Prohibited as provider |
| Windows Sandbox, Hyper-V, or another VM | Stronger whole-environment boundary may be possible | Distinct environment, host-feature/dependency requirements, canonical-path mismatch, and Rule 2 equivalence remain unproved; setup is a separate Tier 1 action | Future alternative architecture only |
| Signed Filter Manager minifilter plus controller | Can mediate kernel file operations and emit policy evidence | No exact reviewed provider or installation path exists; full mutation coverage, atomic launch binding, telemetry, quotas, loss behavior, and safe host lifecycle remain to be proved | Required provider class; identity unset and execution refused |

Job Objects, restricted tokens, environment scrubbing, handle allowlists, and
native bootstrap remain mandatory even if a minifilter is later proved. None is
a substitute for the missing filesystem provider.

## Conditional provider contract

A future provider proposal must prove all of the following before it can support
any governed child:

1. A policy is durably registered before process creation and applies before
   the first executable, loader, manifest, DLL, configuration, or target file
   access attributable to that launch.
2. Policy binding uses exact process creation identity, controlling owner,
   private Job lineage, target image identity, launch ordinal, and a
   non-replayable policy nonce. PID alone is never sufficient.
3. Every descendant inherits an equal or narrower policy. A process that cannot
   be bound at creation is prevented from starting.
4. Reads and writes are decided from normalized kernel object identity, not a
   user-mode string alone. The provider rejects unreviewed reparse points,
   symlinks, junctions, hard links, alternate data streams, device paths,
   volume-GUID paths, UNC paths, short names, case aliases, mount-point aliases,
   and namespace redirections.
5. Create, overwrite, append, truncate, extend, rename, link, delete,
   disposition, metadata mutation, directory creation, memory-mapped writes,
   paging writes, and every other content or namespace mutation are covered.
6. File-count, directory-count, and logical-byte reservations are checked with
   overflow-safe arithmetic and atomically debited before the granting
   operation. Concurrency cannot oversubscribe a ceiling; interrupted or failed
   operations have a deterministic, evidenced reservation disposition.
7. Allowed and denied operations produce ordered, bounded, loss-detecting
   evidence linked to the claim and observed-launch record. Policy admission
   pre-reserves an exact maximum access-record count and byte allocation inside
   the accepted evidence budget; the provider denies the next operation before
   that allocation can be exhausted. Dropping, overwriting, sampling, or
   silently aggregating an event is prohibited unless the frozen evidence form
   still proves that exact operation and disposition. Missing, dropped,
   reordered, ambiguous, or unauthenticated evidence is `UNPROVABLE`, never an
   inferred success.
8. Driver, controller, policy-channel, Job, parent, owner-lock, or evidence-sink
   loss denies new access, prevents PASS, converges the process tree safely, and
   preserves the accepted recovery/quarantine contract.
9. Policy teardown cannot occur until the complete tree is proved empty and all
   final access evidence is reconciled. PID reuse or an unenumerable member
   preserves quarantine.
10. The controller and driver cannot grant a broader path or budget than the
    exact frozen policy, including under rollback or recovery ownership.

The governed policy is not an atomic namespace seal against unrelated
same-account processes. The accepted dispositions remain exactly:

- `identity_assurance=NOT_SEALED__DRIFT_DETECTION_ONLY`;
- `same_account_concurrent_mutation_assumption=ABSENT_DURING_GOVERNED_RUN`;
- `same_account_concurrent_mutation_protection=false`.

Any future provider must preserve those statements unless a separately
reviewed governance decision explicitly changes the accepted trust model.

## Prospective implementation-path manifest

The following paths are names for a possible later implementation. They do not
currently exist by authority of Rule 74, and this list authorizes no future
write. A later Rule 8 action must enumerate every exact path it would create or
change; a wildcard or directory name alone never authorizes a write.

### Native and shared sources

- `native/phase3d/runtime_contract/mrie_phase3d_runtime_v1.h`
- `native/phase3d/runtime_supervisor/mrie_runtime_supervisor.c`
- `native/phase3d/runtime_supervisor/mrie_runtime_supervisor.manifest`
- `native/phase3d/runtime_child_bootstrap/mrie_runtime_child_bootstrap.c`
- `native/phase3d/runtime_child_bootstrap/mrie_runtime_child_protocol.h`
- `native/phase3d/runtime_child_bootstrap/mrie_runtime_child_bootstrap.manifest`
- `native/phase3d/filesystem_filter/mrie_phase3d_filter.c`
- `native/phase3d/filesystem_filter/mrie_phase3d_filter.inf`

Exact compiler, linker, Windows SDK, project/build files, build command,
reproducibility method, signature flow, and provenance are intentionally unset.
Their absence is a hard refusal, not authority to choose them later.

### Prospective runtime files

- `runtime/phase3d/mrie-runtime-supervisor.exe`
- `runtime/phase3d/mrie-runtime-child-bootstrap.exe`
- `runtime/phase3d/mrie-phase3d-filter.sys`
- `runtime/phase3d/mrie-runtime-target-stage0.py`
- `runtime/phase3d/runtime-contract-v1.json`
- `runtime/phase3d/runtime-probe-manifest-v1.json`
- `runtime/phase3d/git-closure-manifest-v1.json`
- `runtime/phase3d/pe-closure-manifest-v1.json`

The child-bootstrap path is the sole path already named by the accepted Rule 72
contract. Every other path in this section remains prospective. Exact bytes,
hashes, signatures, and closure identities are unset for every path.

### Prospective project integration and focused tests

- `src/mrie/phase3d_runtime_provisioning.py`
- `scripts/phase3d_runtime_provision.py`
- `tests/test_phase3d_runtime_provisioning.py`
- `tests/test_phase3d_runtime_bootstrap.py`
- `tests/test_phase3d_filesystem_containment.py`
- `tests/test_phase3d_pe_closure.py`
- `tests/test_phase3d_git_closure.py`
- `tests/test_phase3d_runtime_recovery.py`

A still-later integration action requires a separately authorized exact freeze
of these existing paths:

- `scripts/phase3_silver_reproduction.py`;
- `scripts/reproduce_phase3_silver.ps1`;
- `tests/test_phase3_silver_reproduction_entry.py`;
- `src/mrie/doctor.py`;
- `scripts/check.ps1`;
- `tests/test_doctor.py`;
- `tests/test_cli.py`; and
- `docs/PHASE_3D_SILVER_REPRODUCTION_ENTRYPOINT.md`.

Those paths are prospective integration scope only and are not authorized for
change by Rule 74. The accepted entry contract must remain byte-identical unless
a new exact successor-contract decision explicitly authorizes otherwise.

## Closed schema and protocol family

A future exact freeze must use one closed family named
`MRIE_PHASE3D_RUNTIME_V1`, with `schema_version` equal to the exact integer `1`.
It must define distinct, non-interchangeable schema identifiers for:

- attempt genesis;
- setup refusal;
- ACTIVE state;
- durable phase state;
- recovery-owner generation;
- child claim;
- observed launch;
- containment policy;
- filesystem access record;
- cumulative evidence manifest;
- terminal-ready generation; and
- final terminal.

Every JSON form must be UTF-8 without BOM, reject duplicate keys, reject unknown
or missing fields, reject non-integer numeric substitutes such as `92.0`, use
checked exact integers, and have one deterministic key order and byte
serialization. Provider ABI v1, controller/driver protocol v1, and
supervisor/bootstrap protocol v1 must be frozen together. Unknown versions,
forward-compatible interpretation, optional field accretion, and in-place
migration are hard refusals. A schema change requires a new reviewed checkpoint
and can never reinterpret an existing attempt.

## Conditional native launch and bootstrap policy

The native policy below is conditional on a future provider satisfying the
creation-time contract above. It is not independently executable.

1. The supervisor and bootstrap are C17/Win32 Unicode programs with no shell,
   COM, registry discovery, path search, or ambient configuration. Their exact
   CRT disposition and complete imports must be frozen; the bootstrap should
   use no CRT unless a separately frozen static CRT closure proves an equal or
   narrower boundary.
2. The supervisor registers the exact launch policy before process creation and
   creates the bootstrap with `CreateProcessW`, `STARTUPINFOEXW`,
   `CREATE_SUSPENDED`, `EXTENDED_STARTUPINFO_PRESENT`,
   `CREATE_UNICODE_ENVIRONMENT`, and `CREATE_NO_WINDOW`.
3. Creation attributes atomically apply the exact handle list, private Job list,
   frozen image-load mitigations, and provider-specific creation-time identity.
   Creating a process first and assigning the Job or filesystem policy later is
   prohibited.
4. The bootstrap inherits only the accepted five read-only evidence handles, or
   six after takeover; a rights-minimized duplicate of the retained owner-lock
   object; a parent handle limited to liveness and exact identity queries; the
   one exact one-use capability read handle; and the frozen capture/launch
   handles. If atomic target admission requires a private Job handle, that
   rights-minimized `JOB_OBJECT_ASSIGN_PROCESS | JOB_OBJECT_QUERY` duplicate is
   classified and frozen as one of the exact launch handles already permitted
   by Rule 72; otherwise it is absent. No standalone launch-descriptor mapping
   is inherited. No token, registry-key, directory, or unrelated-file handle,
   and no other process, section, pipe, or synchronization handle, is inherited.
5. The final child-claim bytes are the canonical launch descriptor already
   present in the accepted evidence-handle set. They bind transaction, ordinal,
   controlling owner, evidence identities, Job limits, provider policy,
   bootstrap and target file identities, canonical argv vector, sorted
   environment block, working directory, capture/launch handles, DLL
   directories, and every corresponding hash. No environment-only or separate
   ungoverned descriptor is authoritative.
6. The capability is an anonymous pipe containing exactly 32 CSPRNG bytes. The
   supervisor writes exactly those bytes, binds their SHA-256 in the claim, and
   closes every write-side handle before claim publication and bootstrap
   creation. Only the read side is present in the bootstrap's exact handle
   list; after successful suspended process creation and before resume, the
   supervisor closes its remaining read-side duplicate. The bootstrap must
   read exactly 32 bytes, verify the digest, and then perform a one-byte
   `ReadFile` that returns false with zero
   bytes and `GetLastError() == ERROR_BROKEN_PIPE`. That proved end-of-stream is
   the only successful consumption point. Duplicate, short, mismatched,
   replayed, non-terminal, or unprovable consumption prevents target creation.
   The target never inherits the capability handle.
7. Before it opens or resolves the target, the bootstrap validates the retained
   evidence bytes and direct identities; parent PID, creation time, executable,
   liveness, and owner-lock object; transaction and owner chain; Job membership
   and limits; descriptor; command, environment, DLL, and policy hashes; and
   capability consumption.
8. The bootstrap creates exactly one target suspended as its direct child,
   atomically inside the same Job and the target-specific filesystem policy. It
   inherits only exact capture/operation handles. All governance handles are
   closed before target resume. Failure or uncertainty means target
   non-creation or contained-tree termination and a non-PASS launch artifact.
9. The supervisor owns bounded capture, Job lifetime, deadlines, cancellation,
   and evidence publication. The bootstrap cannot publish governance state or
   relax policy.

The future freeze must bind the complete failure matrix around claim
publication, capability issuance/consumption, bootstrap creation, policy
attachment, target creation, governance-handle closure, resume, parent loss,
Job loss, controller loss, cancellation, and observed-launch publication.

## Conditional pre-load PE and DLL policy

Creation-time containment and image-load mitigations must protect the launcher's
initial loader activity. A target-local stage zero must then establish the
restricted search policy before dependency-site exposure or any governed
dependency import. Parent-process DLL-directory state is never treated as
inherited.

The static closure must recursively bind normal and delay imports, forwarded
exports, API-set resolution for the exact Windows build, embedded and external
side-by-side manifests, the launcher, `python312.dll`, base-runtime DLLs,
`_ctypes.pyd` and libffi closure, every dependency `.pyd`, every non-system DLL,
and every dynamic library permitted by the frozen runtime-probe manifest. It
must reject unresolved imports, ambiguous case-folded names, duplicate DLL
basenames, unrepresented bound/delay imports, outside-root non-system
resolutions, CLR or mixed-mode images unless separately frozen, and any unlisted
dynamic load.

Before dependency-site insertion, exact target stage zero must:

1. run under `-I -S -B -P`;
2. load only the frozen base-runtime `_ctypes` closure already protected by the
   creation-time policy;
3. load Kernel32 from its exact frozen System32 resolution;
4. call `SetDllDirectoryW(L\"\")`;
5. call `SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_SYSTEM32 |
   LOAD_LIBRARY_SEARCH_USER_DIRS)`;
6. call `AddDllDirectory` for a canonically sorted exact list of in-root runtime
   and dependency DLL directories and retain every returned cookie for the
   process lifetime;
7. use an empty project-local working directory and PATH containing only exact
   reviewed Windows system directories; and
8. only then insert the frozen dependency-site path and import governed
   dependencies.

Post-load module-origin reconciliation is mandatory but secondary. It cannot
repair a pre-load or creation-time failure. Current-directory, PATH, registry,
ambiguous, unresolved, or outside-root non-system resolution refuses before
governed native dependency initialization.

## Conditional external Git closure

Rule 74 does not inspect the external Git runtime closure or execute Git as part
of the prospective governed runtime. Its static freeze may invoke the already
configured Git executable only for permitted read-only repository state and
diff checks; that ordinary tool use does not freeze or prove the runtime
closure. The only prospective governed executable path remains
`C:\Program Files\Git\cmd\git.exe`. A future exact freeze must bind that file
and every transitive executable, DLL, helper, locale, resource, and
configuration file read or executed by each exact command. It must separately
bind enumerated trusted System32/API-set identities, exact target mitigations,
provider policy, working directory, capture limits, and every descendant.

The finite command family is limited to the existing repository-verification
and source-materialization needs:

- `rev-parse --show-toplevel`;
- `branch --show-current`;
- `remote`;
- `rev-parse HEAD`;
- `rev-parse HEAD^{tree}`;
- `ls-tree -r --name-only -z HEAD`;
- `status --porcelain=v1 -z --untracked-files=no --ignore-submodules=all`;
- the conditionally required baseline `rev-parse` and
  `merge-base --is-ancestor` forms;
- the exact `diff --name-only --no-renames --no-ext-diff -z ... --` forms;
- `archive --format=tar --output=<exact-ordinal-work-source.tar> <commit>`; and
- `show HEAD:<coordinator-path>`.

Each invocation must additionally freeze `--no-pager`, `--no-optional-locks`,
`--no-replace-objects`, `-C <exact-root>`, and the existing safe overrides:

- `-c core.fsmonitor=false`;
- `-c core.hooksPath=NUL`;
- `-c core.excludesFile=NUL`;
- `-c core.attributesFile=NUL`;
- `-c diff.external=`; and
- `-c interactive.diffFilter=`;
- `-c protocol.allow=never`.

The archive command must run directly against the canonical root repository
through the exact `-C <exact-root>` binding. Its output is an exact absent path
inside that child's governed ordinal work tree. The provider must reserve and
charge the archive's maximum file and logical-byte contribution atomically
before launch, deny creation or extension beyond the applicable child,
attempt, capture, evidence, and global ceilings, and include the output in the
complete access and capacity evidence. The coordinator may subsequently read
and extract only the bound archive through the separately frozen bounded
standard-library path into the exact rehearsal scratch tree.

No `--git-dir` isolated repository, child-local object database, or
`objects/info/alternates` file is permitted. Before any future implementation
freeze, `scripts/phase3_silver_reproduction.py::_archive_source_commit` must be
separately authorized and rewritten so it does not create its current
child-local repository or alternate pointing at the canonical `.git/objects`.
The rewrite must bind the direct canonical-repository command, exact commit,
output path, environment, runtime closure, provider policy, budgets, and
subsequent bounded extraction. Until that no-alternate rewrite and its tests,
contract reconciliation, static gates, and fresh exact-byte review are complete,
the current coordinator is incompatible with this design and the Rule 71 entry
point remains non-executable.

The rebuilt environment must freeze at least `GIT_ATTR_NOSYSTEM=1`,
`GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL` bound to a frozen empty child-local
file, `GIT_NO_REPLACE_OBJECTS=1`, `GIT_OPTIONAL_LOCKS=0`,
`GIT_TERMINAL_PROMPT=0`, `GCM_INTERACTIVE=never`, child-local `TEMP`, `TMP`,
`HOME`, `USERPROFILE`, and `XDG_CONFIG_HOME`, plus deterministic `LC_ALL=C`,
`LANG=C`, `TERM=dumb`, and `NO_COLOR=1`.

The Git target may read only the frozen Git closure, enumerated trusted system
files, and exact root-confined worktree/`.git` files required by that command.
It may write only its ordinal work/temp trees. Shells, pagers, editors, hooks,
credential or remote helpers, filters, textconv, fsmonitor, maintenance,
networking, alternates, linked worktrees, submodules, replace objects, external
object stores, optional locks/index refresh, user/system configuration, and
every unlisted descendant are prohibited. If Git requires a helper, it must be
individually frozen and contained; otherwise the command refuses. Until exact
outside-root identities and access evidence are separately authorized and
frozen, Git verification and the governed action refuse.

## Inherited closed budgets and capacity certificate

Rule 74 does not increase any accepted Rule 72 ceiling. A future machine-derived
worst-case certificate must show, with checked arithmetic and atomic pre-debit,
that every permitted final and pending form fits simultaneously within:

- 16 lifetime provisioning identifiers;
- 50,000 files, 10,000 directories, and 10 GiB retained globally;
- 800 files, 128 directories, and 192 MiB in the fixed registry;
- 64 files, eight directories, and 16 MiB for each identifier's persistent
  registry-convergence envelope;
- 8,400 files, 2,100 directories, and 2 GiB for each attempt;
- 8,192 files, 2,048 directories, and 1 GiB for each probe;
- 32 child workspaces, each 256 files, 64 directories, and 64 MiB, with a
  4,096-file / 1,024-directory / 256-MiB aggregate;
- ordinary child ordinals `000` through `023`, with ordinals `024` through
  `031` and 512 files / 128 directories / 64 MiB reserved for recovery and
  finalization;
- 64 MiB per stdout or stderr capture, 512 MiB aggregate, with 128 MiB reserved
  for recovery/finalization and 384 MiB available to ordinary work;
- the accepted activation-source, phase-record, and pending-publication limits;
- at most seven 1-MiB durable phase records and their single legal pending form;
- eight recovery-owner slots at 262,144 bytes each and 2 MiB total;
- 32 gapless, count-partitioned manifest/terminal-ready generation slots, each
  terminal-ready record no more than 32,768 bytes, with 24 ordinary and eight
  held recovery generations;
- 128 detailed evidence artifact slots and 512 MiB total, partitioned into 96
  slots / 384 MiB ordinary and 32 slots / 128 MiB recovery/finalization;
- 10 MiB for complete transaction metadata;
- 32,768 bytes for the final terminal; and
- every accepted whole-action, discovery, archive, inventory, proof, gate,
  cancellation, and recovery deadline.

The certificate must derive an exact per-policy and aggregate access-record
count and byte ceiling that fits entirely inside the pre-reserved ordinary or
recovery evidence allocation and causes pre-operation denial before telemetry
capacity exhaustion. It must also cover the fixed active-record reservation; every atomic
claim/launch pair; pending-file debit; manifest and terminal-ready predecessor
chains; phase and recovery-owner chains; setup-refusal branch; active-held and
takeover recovery; worst-case access telemetry; final terminal construction;
and unused-reservation release after a durable final rename. No class may borrow
another class's reserve, and no interruption may produce an unauthorized
recredit.

## Required proof matrix

A later exact-byte candidate cannot be described as implementation-ready until
all applicable rows below have exact commands, inputs, expected results,
artifacts, and independent review:

1. **Static schemas and paths:** closed-field and duplicate-key rejection;
   exact-integer enforcement; canonical serialization; path grammar; direct
   identity; no wildcard authorization; ABI layout; and protocol-version proof.
2. **Build and provenance:** exact source and toolchain identities;
   reproducible native builds; PE/import/manifest closure; Authenticode/catalog
   status; driver publisher, signature, INF, service, altitude, and rollback
   evidence.
3. **Containment allow canaries:** every production-shaped permitted read and
   write, each reconciled to exact access evidence and budget debit.
4. **Containment deny canaries:** outside-root and protected paths; canonical
   `.venv` writes; sibling child trees; other evidence/registry paths; aliases,
   hard links, ADS, reparse points, volume/device/UNC forms; rename, delete,
   truncate, mmap/paging writes; one-unit-over-limit operations; and concurrent
   boundary races.
5. **Provider loss:** controller, driver channel, evidence sink, parent, owner,
   Job, and policy loss before and after each launch boundary, proving denied
   access, bounded termination, non-PASS evidence, and no stale PASS.
6. **Bootstrap:** capability replay, duplication, partial read, digest mismatch,
   or missing EOF; owner/lock/ACTIVE/phase drift; suspended-target policy
   binding; exact handle inheritance and closure; target non-creation;
   post-create interruption; Job escape; descendant inheritance; and zero
   governance handles in the target.
7. **DLL origin:** current-directory and PATH poison canaries; unresolved and
   ambiguous imports; complete normal/delay/forwarded/API-set/SxS closure; exact
   pre-load policy; and full post-load reconciliation.
8. **Git:** exact finite command vectors and environment; exact transitive
   closure; helper and network refusal; zero write outside ordinal work/temp;
   complete access reconciliation; and unchanged worktree/`.git` proof.
9. **Recovery:** every crash window from opening and genesis through ACTIVE,
   every phase, activation states, rollback, same-owner active-held recovery,
   each of eight takeover generations, terminal-ready publication, and final
   rename.
10. **Capacity:** exhaustive arithmetic at zero, exact limit, and one over for
    every file, directory, byte, child, capture, evidence, metadata, generation,
    and deadline ceiling, including worst-case terminal serialization.
11. **Disposable end to end:** success, injected functional failure, provider
    failure, cancellation, parent loss, and recovery against disposable data,
    with unchanged canonical `.venv` proved before any canonical mutation is
    proposed.

Absent telemetry is `UNPROVABLE`, never success. A static or post-run inventory
cannot substitute for creation-time containment or pre-operation budget
enforcement.

## Decision gates

The Rule 74 sequence is strictly bounded:

1. freeze exactly this four-document design candidate;
2. run project-local static checks without runtime or protected-data access;
3. obtain fresh independent governance/precedence, native-containment/security,
   and schema/budget/crash reviews;
4. report the exact four document identities and review verdicts externally;
5. require a separate user decision to accept those exact bytes; and
6. keep every implementation, provider acquisition/creation, compilation,
   signing, installation, provisioning, rehearsal, and execution decision
   separate.

No document can contain its own final size/hash or a review verdict issued only
after its bytes were frozen. A later acceptance-record pass must preserve this
document byte-for-byte.

## Required future decision fork

Implementation cannot proceed from this design alone. A future separately
reviewed action must choose one of these paths:

1. identify and freeze an exact signed minifilter/controller implementation,
   prove its complete contract in a disposable environment, then separately
   request the Tier 1 authority needed for installation and host lifecycle;
2. adopt a separately reviewed VM/sandbox architecture and prove canonical
   path, runtime, data, Git, and Rule 2 equivalence without weakening the
   accepted evidence contract; or
3. explicitly revise the accepted Rule 72 containment requirement through a
   new governance decision, with the reduced security claim and resulting
   limitations stated plainly.

Until one fork is accepted and its exact prerequisites are met, the correct
state remains `IMPLEMENTATION_BLOCKED / EXECUTION_UNAUTHORIZED`. PowerShell 7
also remains independently unavailable, so even a future filesystem-provider
resolution would not by itself make the Rule 71 wrapper executable.
