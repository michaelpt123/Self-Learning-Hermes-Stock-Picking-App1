# Phase 3B Protected-Namespace Readiness Audit — Stage A Outcome

**Status:** `NOT_READY / STAGE A CLOSED / HOST-METADATA ATTEMPT CONSUMED / STAGE B NOT AUTHORIZED`
**Audit ID:** `namespace-readiness-20260902t164951z-6275a373`
**Implementation commit:** `164a4831a306ef874873baa806bf471a10f39182`
**Authorization commit:** `531d3451ef01d3a850ca98ff0eb142ee81f8b734`
**Execution-freeze commit:** `1cd6545395821947fcaa14e0f4f789baa704ed2a`
**Result SHA-256:** `6E5F4168FB82ED0AC7406B92D655B3C794227BDC6255A9C5E24741ECE10D84DF`
**Result body SHA-256:** `571E7961E082D63D65E1D9FB5E326C37F6F2DED63350CF91D90014D900357F88`

## Disposition

Stage A completed with disposition `NOT_READY` and reason code `BROAD_PRINCIPAL_DANGEROUS_ALLOW`. The one authorized host-metadata attempt is consumed. Stage B is not authorized, no remediation or rerun is authorized, and Checkpoint 3B remains rejected and unaccepted.

The exact stdout result is preserved at `reports/prototypes/phase3b-protected-namespace-readiness/namespace-readiness-20260902t164951z-6275a373/result.json`. It is canonical JSON, 10,540 bytes, and its complete file SHA-256 and canonical body SHA-256 match the identities above. The result binds authorization-record SHA-256 `60EC3360B68EE38087199963D3578AFA3595DFA115038D14E4288B17073F7723` and execution-freeze-record SHA-256 `DEB57E627FF9AD4BC19400310500477D7E63179799748D4E54EB6B83BBAEA879`.

## Exact findings

The audit completed from `2026-09-02T16:57:50.607709Z` through `2026-09-02T16:57:50.607709Z`. It produced nine `PASS` checks and one `BLOCKING` check:

| Check | Result | Evidence summary |
| --- | --- | --- |
| Exact component-by-component scope | `PASS` | Exactly `C:\`, `C:\Projects`, and the MRIE root were opened; no child enumeration occurred. |
| Final path | `PASS` | Every retained handle resolved to its exact authorized DOS path. |
| Volume | `PASS` | All three objects were on one observed local fixed NTFS volume identity. |
| Native object identity | `PASS` | The three directories had distinct 128-bit file identities. |
| Reparse status | `PASS` | Every object was a directory and none was a reparse point. |
| Binding stability | `PASS` | Initial, retained-handle, and component-relative reopen identity/security bindings agreed. |
| ACL shape | `PASS` | Every queried OWNER+DACL descriptor was canonical and contained no unsupported ACE semantics. |
| Prospective Reader | `BLOCKING` | Applicable ordinary broad-principal ALLOW ACEs grant dangerous mutation rights. |
| Prospective parent | `PASS`, DACL-only | The current non-elevated controller's OWNER+DACL-only AccessCheck permits requesting `FILE_ADD_SUBDIRECTORY` on the MRIE root. Mandatory-label/SACL enforcement and actual creation were not evaluated. |
| Stage B deferral | `PASS` | Exact future tokens, actual opens, child collision, protected creation, and surviving-handle proof remain deferred. |

The blocking broad-principal implications were:

| Exact object | Broad-principal dangerous rights observed |
| --- | --- |
| `C:\` | `ADD_SUBDIRECTORY_OR_APPEND_DATA` |
| `C:\Projects` | `ADD_FILE_OR_WRITE_DATA`, `ADD_SUBDIRECTORY_OR_APPEND_DATA`, `DELETE`, `WRITE_ATTRIBUTES`, `WRITE_EA` |
| `C:\Projects\Market Rotation Intelligence Engine` | `ADD_FILE_OR_WRITE_DATA`, `ADD_SUBDIRECTORY_OR_APPEND_DATA`, `DELETE`, `WRITE_ATTRIBUTES`, `WRITE_EA` |

The `C:\` finding comes from an ordinary `Authenticated Users` ALLOW applying to the directory. The `C:\Projects` and MRIE-root findings come from inherited ordinary `Authenticated Users` ALLOW authority. Under the proposal's conservative future-Reader screen, those grants are dispositive. A DENY was not inferred, synthesized, or used to cancel an observed ALLOW.

### Preserved P3 wording defect

The immutable canonical result's `PROSPECTIVE-READER-01` summary states the pass predicate—“No ordinary broad-principal allow or ownership fact grants prospective Reader mutation authority”—while that check's status is `BLOCKING`. The summary wording is therefore inverted for the observed outcome. The authoritative status, `BROAD_PRINCIPAL_DANGEROUS_ALLOW` reason code, and per-object `plannedReaderBroadGrants` listed above all consistently establish the blocking condition. This wording defect does not change the disposition, grants, or governance consequence. The canonical result is preserved unchanged; any future separately authorized reuse of the audit implementation must correct the summary wording and add a regression, but no rerun or correction implementation is authorized now.

## Meaning and limitations

The existing namespace is not eligible for Stage B role bootstrap under the current architecture and conservative Reader launch shape. This is a Stage A readiness result, not evidence that an exploit occurred and not a statement about Administrator, `SYSTEM`, kernel, physical, or offline compromise.

The audit did not inspect an object SACL or mandatory label, did not obtain exact future Reader or Custodian tokens, did not create or open a synthetic child, did not test actual create behavior, and did not prove surviving-handle containment. Those were explicitly deferred Stage B obligations, and Stage B was never authorized.

The proposal identifies only future governance choices: provision a separately protected NTFS root, separately authorize a narrowly scoped ancestor-security change, or replace the ADR 0010 pathname architecture. This result authorizes none of them. The hard-link P1 and host-containment/recovery proof remain open; no replacement Checkpoint 3B candidate exists.

## Scope compliance

- No child was enumerated and no file content was read.
- No owner, DACL, SACL, attribute, reparse point, pathname, or audited host object was changed.
- No account, group, credential, logon, service, task, driver, feature, dependency, elevation, VHDX, disk, volume, format, attach, mount, activation, recovery, or cleanup action occurred.
- No network or Yahoo/yfinance access, acquisition, historical replication, migration, later checkpoint, or acceptance action occurred.
- Historical raw evidence and the consumed marker were not enumerated, read, hashed, copied, or mutated.
- Run mode emitted only canonical stdout. The result file and this outcome are the separately permitted project-local governance artifacts created after termination.

The earlier pre-host `DATA_INSUFFICIENT` invocation and its bounded token-preflight correction remain preserved separately in `docs/manifests/phase3b_protected_namespace_readiness_audit_preflight_failure.md`; it contained zero host observations and did not consume this host-metadata attempt.
