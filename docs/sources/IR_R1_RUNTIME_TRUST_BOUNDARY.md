# IR-R1 Runtime Trust Boundary

**Status:** IR-R1 incident-containment reference; no active candidate or live authority
**Scope:** Exact reviewed IR-R1 wrapper, controller, launcher, and runtime only

The proposed live launcher treats the project-local `.venv` as an exactly
inventoried, content-addressed **drift-detection boundary**. It is not an
adversarially sealed namespace. Before that boundary is scanned or exposed to
Python imports, the outer PowerShell wrapper, a hash-verified project-local
PowerShell controller, a fixed Python stage-zero protocol, and the launcher use
only host facilities and the Python standard library.

The outer wrapper validates the existing `reports`-to-project-root lexical
directory chain, stopping at the exact authorized root without inspecting its
parent, before creating the diagnostic subdirectories. It validates each new
subdirectory back to that same root after creation and revalidates the chain
around each create-once diagnostic write. It then reads the controller bytes
once, checks their exact SHA-256, strictly decodes those same bytes as UTF-8,
and invokes the resulting script block in memory. The controller independently
rechecks the same root-bounded chain, reserves its diagnostic slot, records the
pre-child state of exactly three launcher reservation and terminal filenames,
hashes a retained read-only handle for the exact project-local `python.exe`,
and reads and hashes the launcher. It starts an absolute `ProcessStartInfo`
with the reviewed argument string and project working directory. It disables
shell execution and user-profile loading, redirects standard input, clears the
inherited environment, restores only `SystemRoot` and `WINDIR`, and adds one
reserved profile-hash marker. Host `MRIE_*`, `GIT_*`, `PYTHON*`, proxy,
`PATH`, temporary-directory, and other ambient variables therefore do not
enter the Python child. The absolute Git executable was separately exercised
under the resulting minimal environment.

After child creation the controller's progress-marker writes are best-effort;
a marker collision cannot convert a successful child into a false failure or
leave it detached. Every handled fatal path, including controller exceptions
after process start and the controller's final cleanup path, closes standard
input, terminates a still-running child, waits for reconciliation, and only then
returns. A nonzero child exit is classified without capturing child output by
comparing only the exact pre-recorded and post-exit launcher journal filenames:
before launcher journal, journal without launcher terminal, launcher terminal
present, or journal state unknown. These categories are operational diagnostics,
not source-contact evidence.

The `-I -S -B -P -c` stage-zero code reads standard input exactly once and
checks its SHA-256 against the launcher hash argument before compilation. It
records the complete original and active argument vectors, isolation flags,
base and virtual-environment executable relationship, launcher path and byte
count, working directory, profile marker, and exact case-insensitive post-pop
environment. The launcher independently reconstructs and checks that state
before any Git command, HEAD-source read, dependency scan, settings load, MRIE
import exposure, or client construction. It executes in the real
`sys.modules["__main__"]` namespace and creates a canonical bootstrap
attestation digest. The digest is bound through the source-only finder and the
opaque runtime permit. Package-level validation rechecks the live executable,
working directory, environment, `sys.argv`, `sys.orig_argv`, `__main__`
globals, finder, and permit before client construction and at each final
pre-egress boundary.

Only after this entry proof passes does the launcher validate the exact
canonical authority v3 document, independent-review record, user-authorization
record, exact tracked `docs/CURRENT_PHASE.md` bytes with one canonical active
IR-R1 declaration, reviewed Git ancestry, and complete non-governance
implementation surface.

## Bounded non-authoritative diagnostics

The wrapper, controller, and launcher use the same fixed field set under
`mrie.ir_r1_diagnostic.v2`: schema version, writer, diagnostic token, slot,
event, stage, status, fixed reason code, bounded failure detail, child exit code
(nullable), and `contact_evidence=ATTEMPT_LEDGER_ONLY`. Events, stages, reasons,
statuses, and marker filenames are finite allowlists. Failure detail is normally
`NONE`; a launcher dependency-attestation refusal may instead retain only a
validated module name and project-relative `.venv` path, or `DETAIL_REDACTED`.
That detail is emitted only on a terminal launcher record and is limited to 768
ASCII characters.
Records never contain general exception text, standard output, standard error,
commands, environment values, URLs, headers, cookies, or response bytes. Child
output is not redirected or retained.

Each writer has three create-once slots and each record is at most 2,048 bytes.
The wrapper can create at most two records per slot (six total), the controller
at most four per slot (12 total), and the launcher at most four per slot (12
total): no more than 30 bounded files for one diagnostic token. A required
reservation failure blocks before child creation; later progress or terminal
record failures are best-effort so diagnostics cannot strand a live child.
Only the immutable adapter-attempt and egress ledger can establish source
contact or IR-R1 source/network-authority consumption. Diagnostic records
explicitly cannot do so.

After governance passes, the launcher enumerates and hashes every regular file
under `.venv` exactly once. The inventory therefore includes `Scripts`, `Lib`,
`Lib/site-packages`, bytecode, extension modules, DLLs, metadata, and other
project-local runtime files rather than treating site-packages as the whole
environment. It rejects reparses, special files, case-fold collisions, unsafe
hard links, and detected mid-scan identity changes. It binds each retained
Windows handle to a second path-open identity and reads inventoried file bytes
through that retained handle. Normal Python imports from `.venv` pass through a
finder/loader that requires an inventoried entry and checks retained identities
before and after module execution. Each possible provider fetch performs
bounded handle, import-boundary, and loaded-module checks; it does not re-hash
the dependency tree. Dependency package search paths may use only an exact
built-in list or tuple. The finder copies the input once to an exact tuple,
validates that snapshot, and passes that same snapshot to `PathFinder`;
`_NamespacePath`, subclasses, and other iterable objects are refused without
iteration. Every contained entry must be an exact string inside the frozen
runtime or an explicitly trusted base-runtime root. A namespace result must
have an absent origin and loader plus a nonempty location set; the locations
are frozen to an exact tuple and later bound to the exact namespace spec,
namespace loader, and module. A path-based result cannot claim a `built-in` or
`frozen` origin. Trusted base-runtime file results are registered against their
exact spec and loader, while genuine built-in and frozen modules are checked
independently through CPython's corresponding importer.

The locked DuckDB native extension creates two direct child module objects from
its own binary during successful extension initialization. Those objects do not
carry normal Python module specs or loaders. The locked `curl_cffi` transport
extension also creates exactly one non-module entry,
`curl_cffi._wrapper.lib`, whose exact type is the `Lib` type owned by the
separately attested `_cffi_backend` native extension. Source-runtime contract
`mrie.ir_r1_source_only_runtime.v4` therefore requires an exact built-in
`sys.modules` dictionary with exact-string keys, captures each parent
`ModuleSpec`, verified wrapper, native delegate, created-module state, and empty
descendant baseline before execution, and refuses any replacement during
initialization. If an attested extension's native `create_module` returns a
module with an internal name that legitimately differs from its import key,
that exact returned name is captured before execution and must remain unchanged;
the `ModuleSpec` name and canonical `sys.modules` key must still equal the
requested import name.

Only after an exact retained parent binary executes successfully does the
finder transactionally freeze its complete descendant name-to-object namespace
in a one-time registration seal held by that exact verified loader. The seal,
parent record, descendant records, global-module records, native exports, and
finder indexes must retain their original object identities. A spec-less module
child must bind its exact built-in-string name, object, parent attribute,
metadata, and `__file__` to that same retained parent binary. The sole permitted
non-module shape is explicitly limited to
`curl_cffi._wrapper.lib`: its key, exact object and type identities, parent
attribute, and the exact registered `_cffi_backend.Lib` owner/type must all
agree, and the wrapper's entire descendant set must contain exactly that one
object. Ordinary normally-attested modules created under a native parent's
namespace are unnecessary in the locked runtime and are refused instead of
receiving a broader exception. No parent, child, global marker, or pseudo-object
record becomes visible unless the entire namespace passes.

The loader also freezes the complete global `sys.modules` baseline immediately
before native initialization. The parent may add only its sealed descendants,
the exact Cython runtime marker modules observed in the locked runtime, or
modules that independently satisfy the same MRIE-source, inventoried-venv,
trusted-host, namespace, built-in/frozen, or `six.moves` validation. Deletion or
replacement of a baseline binding and any unrelated new binding are refused.
At dependency-runtime activation the finder separately freezes every existing
module binding. Later validation requires each baseline object to remain exact
and classifies every later binding through the same closed set, with the sole
additional `__mp_main__` alias shape required by Python multiprocessing.
Registry containers must remain exact dictionaries; trusted-host and namespace
registrations additionally retain append-only identity seals.

Every later runtime check revalidates the parent spec, wrapper, delegate,
initialization state, attestation, and exact frozen descendant inventory before
considering ordinary module attestation. It separately revalidates every
registered spec-less module and CFFI pseudo-object. A pre-seeded or late
descendant, including an alias to an otherwise valid dependency module, is
refused, as are subclassed module keys or objects, nested or malformed
pseudo-modules, different origins, partial or failed initialization, deletion,
replacement, and metadata, loader, parent-attribute, or type-owner mutation.
The exact locked transport-import proof produces only `_duckdb._func`,
`_duckdb._sqltypes`, and the explicitly bound `curl_cffi._wrapper.lib` in native
parent namespaces. It also verifies the three exact Cython runtime markers, the
two observed Google namespace packages, and the exact `six.moves` importer
shape. This is an exact lifecycle-and-identity proof for the locked runtime's
observed special values, not a general exception for spec-less modules,
arbitrary objects, or arbitrary future imports.

Python modules may legitimately complete deterministic lazy initialization
after their own loader returns. In the locked runtime this includes standard
library configuration and executor exports, logging handler registration,
Pydantic and NumPy lazy exports, and certifi and websockets caches or lazy
submodules. The loader-completion snapshots are therefore provisional only
during one bounded bootstrap window. Their provenance is never provisional:
the activation-time `sys.modules` object bindings, retained file identities,
source payloads, specs, loaders, delegates, origins, import machinery, finder
registries, and native descendant records remain continuously checked and are
never rebased.

The launcher explicitly imports the complete reviewed MRIE settings,
incremental-run, and yfinance-live closure before runtime authority, client
construction, attempt or egress ledgers, retrieval writes, or source contact.
It then requires the exact canonical closure of 967 post-activation bindings,
whose sorted name/category/origin descriptor has SHA-256
`D39B2B260BAD10750C52860F088182401E8910FA1E8856DC1FD30E25A4F9343E`.
A private caller-bound, one-use finalizer rechecks every continuous provenance
invariant, requires that no module remains initializing, captures fresh exact
module namespaces and Python callable code/default/global/builtin/closure
states locally, and publishes the complete seal atomically. The existing
`__mp_main__` alias is still bound exactly to `__main__`, but its shared
launcher namespace is not duplicated as a module-state seal. Finalization is
irreversible: a second finalization, any later import, any added, deleted, or
replaced closure binding, and any later sealed namespace or callable-state
change are refused. Every runtime-permit and final pre-egress validation
requires closure schema `mrie.ir_r1_runtime_closure.v1`, the exact count, and
the exact digest above.

This is a quiescent post-bootstrap identity attestation over exact reviewed
code, not permission for arbitrary bootstrap mutation. It relies on the
documented trust in the exact inventoried CPython/dependency/MRIE bytes and the
absence of an unrestricted concurrent in-process attacker. It does not weaken
missing-global, mutable-default, function-code, or namespace checks after the
single finalization point.

These checks are not a general Python sandbox. They detect exposed registry,
namespace, metadata, and ordinary identity retargeting while the exact frozen
launcher, its validation machinery, and the exact inventoried dependency code
remain trusted. An actor already able to execute unrestricted code in-process
and coherently rewrite every private seal and every redundant identity anchor
is outside this design's enforceable boundary.

Directory path comparisons bind type/mode, volume/device, file identity, link
count, and modification time while excluding only directory size. On Windows,
an unmodified directory's reported size can materialize from zero to an
allocation-sized value merely because it was enumerated. The complete directory
and file set is still inventoried twice, every regular file retains its full
metadata and content identity, reparse status is checked explicitly, and each
directory's retained Windows handles must agree with one another.

The external PowerShell bootstrap keeps `python.exe` open with read-only sharing
from its first SHA-256 calculation through child creation, then hashes that same
handle again before sending the verified launcher bytes to standard input. This
detects ordinary leaf-file drift. It does **not** prove which executable would
start if an actively malicious same-account process concurrently renamed an
unprotected ancestor and substituted a different path.

The reserved profile hash is deterministic, public correlation and drift
evidence; it is not a secret and does not authenticate a malicious parent or a
replacement bootstrap. Some `ProcessStartInfo` properties—including the
shell-execution, profile-loading, and redirection booleans—cannot be
independently observed by the child. The child checks their observable
consequences where possible. A malicious parent able to replace the bootstrap
and forge all observable state remains outside this design's threat boundary.

This design therefore explicitly trusts that no concurrent same-account process
mutates or substitutes the MRIE project, `.venv`, its ancestor namespace, the
diagnostic namespace, or new dependency/resource/DLL names during the one
governed run. The wrapper, controller, and launcher perform full lexical
ancestor validation and revalidation, but those checks are not atomic against
an active same-account namespace attacker. The assumption is appropriate for
the dedicated single-user machine and is a conscious limit, not a hidden
security claim. The installed base CPython runtime to which the virtual
environment delegates, the Windows kernel and loader, system DLLs, PowerShell,
.NET process creation, the absolute Git executable, device/storage firmware,
and all other host components outside the authorized project root are also
trusted host assumptions. These checks do not provide a kernel-mediated atomic
snapshot or an atomic namespace guarantee. Abrupt host-process termination,
power loss, or kernel failure can also prevent final diagnostics or child
cleanup; post-event truth then comes only from the immutable attempt/egress
ledger and governed recovery inspection.

If protection against an actively malicious same-account process is ever made a
requirement, this launcher is insufficient. MRIE would then need a separately
owned and ACL-protected runtime plus protected ancestor chain under a distinct
execution principal. The exact IR-R1 review and freeze repeat this trust
boundary explicitly; neither this note nor the inventory may be described as an
atomic snapshot or sealed runtime. This document and the proposed freeze grant
no network or live-run authority.

## Offline-test network boundary

A Python `sys.addaudithook` callback that refuses `socket*` events is not an
egress barrier for `curl_cffi`, libcurl, or another native transport. It may
observe or stop Python socket use, but native code can perform network I/O below
that audit surface. An offline or no-contact test must therefore never call a
real native transport method on the assumption that a Python socket hook will
contain it. Such tests must use a transport that is synthetic by construction
or a separately reviewed operating-system-level egress barrier.

An unsandboxed test process must be treated as network-capable even when a
Python socket audit hook is installed.

This limitation was confirmed by the September 9, 2026 incident recorded in
[`../manifests/ir_r1_ungoverned_test_contact_incident_20260909.md`](../manifests/ir_r1_ungoverned_test_contact_incident_20260909.md).

## Selected future IR-S1 host boundary

ADR 0012 selects, for a future separately reviewed and explicitly authorized
host proof, a temporary host-wide Windows Defender Firewall IPv4-and-IPv6
outbound deny plus a Job Object-contained non-elevated test tree and a minimal
elevated firewall broker. Readiness is proved from local policy and lifecycle
state only; an external connectivity probe is prohibited. The complete gate
must pass first and the exact same-entry synthetic rehearsal must pass second
inside one continuously verified boundary, followed by exact cleanup.

See
[`../adr/0012-ir-r1-offline-windows-egress-boundary.md`](../adr/0012-ir-r1-offline-windows-egress-boundary.md)
for the threat model, fail-closed lifecycle, evidence contract, recovery rules,
and required fields for a future Tier 1 authorization. That ADR is presently
design/documentation only: no firewall or Job Object boundary has been
activated, no host state has been inspected or changed, no network or source
contact has occurred, and neither host-boundary nor IR-R1 source/network Tier 1
authority exists. IR-S1's elevation-free, non-persistent, per-process target is
not feasible for arbitrary native child processes through the approved
dependency-free Windows management surfaces. The selected host-wide,
elevated, persistent-store rule lifecycle is a future Tier 1 design only; it may
not be activated under current authority and is not current checkpoint
completion.

Before any Tier 1 host-boundary authority may be requested, the exact
replacement coordinator and broker entry paths must complete ADR 0012's
non-elevated `REHEARSE_TOOL` lifecycle against the project-local fake policy
backend, including its mutate-then-throw, rule-drift, timeout, and parent-death
cases. The complete IR-S1 gate must then pass, and the exact candidate and
evidence must receive fresh independent exact-byte approval. That offline tool
rehearsal is separate from, and cannot replace, the later real-firewall IR-R1
same-entry synthetic rehearsal. Neither rehearsal permits source or network
contact.

The offline tool rehearsal reports only `PASS_SYNTHETIC` under its separate
schema, with `policy_backend = PROJECT_LOCAL_FAKE`, both host-boundary and
source authority `NOT_GRANTED / NOT_CONSUMED`, and no host mutation.
`PASS_CLEAN` is reserved for a later authorized real-firewall proof in which
host-boundary authority was consumed and exact cleanup was verified.

A real-firewall proof cannot transition directly to user acceptance or IR-S1
closure. Its complete evidence must be placed in a newly frozen exact candidate
and bundle, followed by fresh independent exact-byte
`APPROVE / ZERO_P1 / ZERO_P2 / ZERO_P3`. Only then may the user be asked to
accept that exact post-proof candidate. Even accepted IR-S1 proof creates no
IR-R1 source/network authority.
