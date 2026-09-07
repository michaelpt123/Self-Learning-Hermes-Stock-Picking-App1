# IR-R1 Runtime Trust Boundary

**Status:** Offline IR-I1 implementation note; no live authority
**Scope:** Future exact IR-R1 launcher only

The future live launcher treats the project-local `.venv` as an exactly
inventoried, content-addressed **drift-detection boundary**. It is not an
adversarially sealed namespace. Before that boundary is scanned or exposed to
Python imports, the launcher uses only the Python standard library to validate
the exact canonical authority v3 document, independent-review record,
user-authorization record, exact tracked `docs/CURRENT_PHASE.md` bytes with one
canonical active IR-R1 declaration, reviewed Git ancestry, and complete
non-governance implementation surface.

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

This design therefore explicitly trusts that no concurrent same-account process
mutates or substitutes the MRIE project, `.venv`, its ancestor namespace, or
new dependency/resource/DLL names during the one governed run. That assumption
is appropriate for the dedicated single-user machine and is a conscious limit,
not a hidden security claim. The installed base CPython runtime to which the
virtual environment delegates, the Windows kernel and loader, system DLLs,
device/storage firmware, and all other host components outside the authorized
project root are also trusted host assumptions.

If protection against an actively malicious same-account process is ever made a
requirement, this launcher is insufficient. MRIE would then need a separately
owned and ACL-protected runtime plus protected ancestor chain under a distinct
execution principal. The future IR-R1 review and freeze must repeat the present
trust boundary explicitly; neither this note nor the inventory may be described
as an atomic snapshot or sealed runtime.
