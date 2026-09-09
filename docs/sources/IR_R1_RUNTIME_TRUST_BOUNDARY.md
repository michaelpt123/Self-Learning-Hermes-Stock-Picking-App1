# IR-R1 Runtime Trust Boundary

**Status:** IR-R1 offline freeze candidate; no live authority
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
contact or authority consumption. Diagnostic records explicitly cannot do so.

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
the dependency tree.

The locked DuckDB native extension creates two direct child module objects from
its own binary during successful extension initialization. Those objects do not
carry normal Python module specs or loaders. The dependency finder therefore
captures an empty descendant baseline before native module creation and, only
after the parent binary executes successfully and receives its exact retained
attestation, registers a newly created direct child when its module name,
object identity, parent attribute, metadata, and `__file__` all bind it to that
same retained binary. Every later runtime check revalidates the child and parent
objects, canonical `sys.modules` entries, attribute binding, metadata, origin,
loader, and attestation. A pre-seeded descendant, nested pseudo-module,
different origin, failed parent initialization, deletion, replacement, or
mutation is refused. This is an object-and-origin proof for native-created
children, not a DuckDB name allowlist or a general exception for spec-less
modules.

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
