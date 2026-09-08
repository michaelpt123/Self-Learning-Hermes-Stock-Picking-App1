# IR-R1 Runtime Trust Boundary

**Status:** Offline IR-I1 implementation note; no live authority
**Scope:** Future exact IR-R1 launcher only

The future live launcher treats the project-local `.venv` as an exactly
inventoried, content-addressed **drift-detection boundary**. It is not an
adversarially sealed namespace. Before that boundary is scanned or exposed to
Python imports, a fixed stage-zero protocol and the launcher use only the
Python standard library. PowerShell hashes a retained read-only handle for the
exact project-local `python.exe`, reads and hashes the launcher, and starts an
absolute `ProcessStartInfo` with the reviewed argument string and project
working directory. It disables shell execution and user-profile loading,
redirects standard input, clears the inherited environment, restores only
`SystemRoot` and `WINDIR`, and adds one reserved profile-hash marker. Host
`MRIE_*`, `GIT_*`, `PYTHON*`, proxy, `PATH`, temporary-directory, and other
ambient variables therefore do not enter the Python child. The absolute Git
executable was separately exercised under the resulting minimal environment.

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
mutates or substitutes the MRIE project, `.venv`, its ancestor namespace, or
new dependency/resource/DLL names during the one governed run. That assumption
is appropriate for the dedicated single-user machine and is a conscious limit,
not a hidden security claim. The installed base CPython runtime to which the
virtual environment delegates, the Windows kernel and loader, system DLLs,
PowerShell, .NET process creation, the absolute Git executable, device/storage
firmware, and all other host components outside the authorized project root are
also trusted host assumptions. These checks do not provide a kernel-mediated
atomic snapshot or an atomic namespace guarantee.

If protection against an actively malicious same-account process is ever made a
requirement, this launcher is insufficient. MRIE would then need a separately
owned and ACL-protected runtime plus protected ancestor chain under a distinct
execution principal. The future IR-R1 review and freeze must repeat the present
trust boundary explicitly; neither this note nor the inventory may be described
as an atomic snapshot or sealed runtime.
