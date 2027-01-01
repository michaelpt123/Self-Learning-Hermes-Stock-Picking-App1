# MRIE Phase 3 One-Run Silver Reproduction Authority — Rule 235

Status: `PREPARED / PENDING_DIRECT_USER_ACCEPTANCE / NOT_EFFECTIVE`

## 1. Purpose and controlling relationship

Rule 234 authorizes autonomous Phase 3 completion work but preserves permanent
filesystem-isolation and Rule 2 rehearsal predicates. The reviewed silver
reproduction successor cannot run under those predicates because no accepted
in-root CPython 3.12 runtime and dependency environment exists. Rule 235 is the
sole narrow, nonprecedential, reduced-assurance exception needed to attempt that
reproduction once.

Rule 235 changes no substantive Phase 3 completion criterion. It does not
accept an implementation result, accept Phase 3, authorize Phase 4, or transfer
authority to another action. After one direct acceptance, the exact action
below proceeds through terminal readback without another MRIE governance pause.
An independently required platform approval can still be requested by the
application.

## 2. Exact one-run binding

- ActionId: `2089fc297bb0c5cbce969827c9265a1c`
- attempt: `1`
- reproduction ID: `rule235-silver-2089fc297bb0c5cb`
- public mode: `AUTHORIZED_REHEARSAL_THEN_REPRODUCTION`
- successor: `scripts/phase3d_silver_reproduction_successor.py`, 129,384 bytes,
  SHA-256 `D1D897C3DF8F74D521BE13BFA44B3C2A53C88C7BAEFC0E764A23D924C83B1445`
- fixed-path probe: `scripts/phase3d_rule235_runtime_probe.ps1`, 29,017 bytes,
  SHA-256 `405D356A5CD9CAA2C11EB3F89F850A0100202979738EEDFFBF61F0A34D8641A4`
- source manifest: `docs/manifests/phase3d_reproduction_source_manifest.v1.json`,
  9,108 bytes, SHA-256
  `EE9B0E4335109D3C96840E5AF5F602F1B80EC6BF6386F8276A1EBEA09794781E`
- source closure: 54 exact files, 3,153,268 bytes, aggregate SHA-256
  `2293FEE66ABAAFCA1648A4DEA53C8EF9E4983094BE0BC7BDAD69E583C04F0AE4`
- focused test: `tests/test_phase3d_silver_reproduction_successor.py`, 70,008
  bytes, SHA-256
  `56B1FB023D1F53DDBDCC5385E0C804E062DA664D771B6D64CCFD21EEF20A386B`
- dependency lock: `requirements.lock`, 133,394 bytes, SHA-256
  `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`
- configuration: `config/base.yaml`, 1,345 bytes, SHA-256
  `AA20362D09DBB230008C10F8DD6C1BDD079093D03EB3CE41001A0B13095B227B`
- Phase 3 specification: `docs/PHASE_3_SPECIFICATION.md`, 18,560 bytes,
  SHA-256 `2E1CF8BF22DE32ADCF99111D3D6CCD85059BE357678B0763AE6E7A3B8F15C112`

The accepted raw input remains the exact 62-file, 918,622-byte snapshot
`snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`, manifest SHA-256
`4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`,
aggregate SHA-256
`E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`.
The comparison target remains silver snapshot
`silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`, manifest SHA-256
`0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986`,
partition 2,425,116 bytes / SHA-256
`C04C4FF68E46886CBCB05A861432F72A271D52FEB8D6CF3D575AC1206B311222`,
and 45,729 records.

The existing Phase 3 equivalence contract remains mandatory. Stable comparison
must include the observation rows, silver manifest, quality manifest, and run
manifest. The quality projection excludes only `evaluated_at`,
`quality_manifest_id`, and `run_id`. The run projection excludes only
`completed_at`, `code_identity`, `configuration_fingerprint`, `created_at`,
`run_id`, and `started_at`. Every other quality and run decision remains exact,
including quality scope, coverage, rules, flags, counts, exceptions, and final
state, plus run schema, dependency lock, input/output, command, validation,
cutoff, eligibility, warehouse, seed, experiment, and status fields. The result
must report paired stable hashes for both projections and the controller must
verify their exact equality. The accepted quality- and run-manifest physical
SHA-256 values must also be retained in both the before and after reference
identities, validated as exact hashes, proved unchanged by the post-build
readback, and cross-bound by the controller to the accepted physical hashes in
the live-equivalence result.

## 3. Fixed runtime candidates and selection

The probe may inspect only these four literal paths, in this order:

1. `C:\Users\Michael\AppData\Local\Programs\Python\Python312\python.exe`
2. `C:\Program Files\Python312\python.exe`
3. `C:\Program Files\Python 3.12\python.exe`
4. `C:\Python312\python.exe`

Their UTF-8, LF-joined ordered representation is 170 bytes with SHA-256
`5A3535309FA59022F63582A10B2691870C0D00F10CD7BA4006B3E315D178D533`.
Only exact absence may advance to the next entry. The first present regular,
non-reparse candidate whose literal ancestor chain is also present,
directory-typed, and non-reparse is measured and selected. A present but
ineligible path, access error, ambiguous observation, over-limit file, or
measurement inconsistency terminates the action. No later candidate is tried.

The probe may query only those exact leaves and their explicitly coded literal
ancestors. Directory enumeration, parent or sibling discovery, PATH or
PATHEXT resolution, registry, WMI, COM, application-execution aliases, module
autoload, `Get-Command`, `Resolve-Path`, fallback discovery, and network access
are prohibited.

## 4. Narrow outside-root and orchestration exception

After direct acceptance, Rule 235 admits only:

1. the current Codex application transport needed to perform the two exact
   dispatches below, as an unmeasured reduced-assurance platform assumption;
2. one exact Windows PowerShell probe-host invocation using
   `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe` with
   `-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File`, the
   exact probe path, ActionId, and consumption-record SHA-256;
3. the fixed candidate leaves and coded literal ancestors in section 3;
4. read-only measurement and one platform-dispatched execution of the selected
   candidate as the outer controller, plus only the frozen successor-managed
   subprocess topology: its selected-base-runtime `venv` command; the in-root
   scratch runtime's `locked-install`, `wheel-build`, `project-install`,
   `pip-check`, and `worker` commands; and those commands' unavoidable Windows,
   CPython, pip, and build-backend process/runtime closures; and
5. successor-managed HTTPS package intake through the exact accepted lock,
   declared index `https://pypi.org/simple`, and intended hosts `pypi.org` and
   `files.pythonhosted.org`.

`-ExecutionPolicy Bypass` is process-scoped for the exact probe script only.
No policy, registry, profile, elevation, service, task, ACL, owner, disk, or
persistent environment change is permitted. The platform wrapper, PowerShell
startup closure, selected-runtime authenticity, loaded-image equivalence,
process-tree behavior, DNS, TLS, certificate, proxy, redirect, egress, and
network-response extent remain unauthenticated and not independently
contained. Hash locking constrains accepted package bytes but does not convert
those effects into independent evidence.

## 5. Sole Rule 1 and Rule 2 exception

Before any platform dispatch or candidate-path operation, Codex must publish
create-once and root-read back this exact six-member canonical JSON record at
`reports/phase3d-reproduction-authorities/2089fc297bb0c5cbce969827c9265a1c.consumed.json`:

```text
{"action_id":"2089fc297bb0c5cbce969827c9265a1c","automatic_retry":false,"consumed_at_utc":"<actual accepted-action UTC timestamp>","consumption_point":"BEFORE_FIRST_OUTSIDE_RUNTIME_CANDIDATE_CONTACT","mode":"AUTHORIZED_REHEARSAL_THEN_REPRODUCTION","schema":"mrie.phase3d.silver_reproduction_successor.launch_consumption.v1"}\n
```

The timestamp is the sole mechanically completed value. The file must be UTF-8
without BOM, contain no CR, end in exactly one LF, and be read back with exact
byte count and SHA-256. Successful publication and readback consume Rule 235.
Platform denial, candidate absence, probe refusal, plan failure, launch failure,
timeout, network failure, capture failure, missing terminal, or any later
uncertainty does not restore authority.

This is Rule 235's sole conservative exception to Operating Model Rule 1. It is
also the sole exception to Rule 2: the hash-locked dependency environment,
synthetic end-to-end rehearsal, and protected reproduction may occur in the
same consumed action. It narrowly overrides Rule 234 section 9's package and
download exclusion only for the exact successor-managed hash-locked public
PyPI intake bound here; every provider package, build, artifact, and other
download remains excluded. Pre-rehearsal exact identity-only readback of
`config/base.yaml` and its use in the disposable rehearsal are permitted. The
protected raw snapshot, accepted silver snapshot, and live reproduction
destination may not be opened, read, statted, resolved, or otherwise contacted
until the unchanged worker has completed the exact synthetic rehearsal with
`PASS`. The successor's later consumption check is a cross-check only; the
prior root-controlled readback is the reduced-assurance ordering evidence.

Rule 1 and Rule 2 remain unchanged for every other action.

## 6. Exact action sequence

After acceptance, Codex proceeds without a second MRIE decision:

1. Reverify every static identity in section 2 and the accepted Rule 235
   governance snapshot.
2. Create and read back the consumption record in section 5 before any shell
   or candidate operation.
3. Make exactly one platform dispatch of the exact probe. The probe publishes
   only
   `reports/phase3d-reproduction-authorities/2089fc297bb0c5cbce969827c9265a1c.runtime-probe.json`
   with create-new, flush, close, reopen, and byte-equality verification.
4. If and only if the probe reports `RUNTIME_CANDIDATE_SELECTED`, root-read the
   retained probe result and create-once publish the exact successor plan at
   `reports/phase3d-reproduction-authorities/2089fc297bb0c5cbce969827c9265a1c.plan.json`.
   The plan may mechanically complete only acceptance/expiry timestamps; the
   consumption identity; and the probe-returned selected runtime path, byte
   count, and SHA-256. Every other field is frozen here or by the successor.
5. Make exactly one platform controller dispatch that starts the selected absolute
   `python.exe` with `-I -S`, the exact successor path, `--action-id
   2089fc297bb0c5cbce969827c9265a1c`, and `--authority-plan-sha256` followed by
   the exact plan SHA-256. No other platform-dispatched candidate or controller
   launch is permitted. That controller may start only the frozen
   successor-managed subprocess topology enumerated in section 4.
6. Root-read the exact terminal at
   `reports/phase3d-reproduction-authorities/2089fc297bb0c5cbce969827c9265a1c.terminal.json`
   and every exact successor evidence identity. A durable success remains
   `PASS_CANDIDATE_PENDING_ROOT_READBACK` until this readback and independent
   result reconciliation complete.

Before launch, root orchestration must retain the probe-result byte count and
SHA-256 and prove that its selected-runtime path, byte count, and SHA-256 equal
the plan's runtime object and that the launch executable is that same path. Any
mismatch refuses before launch. The final reconciliation records this binding;
the already-running controller is not precontact ordering proof.

The plan uses a 7,200-second controller deadline, an 8,388,608-byte capture
bound, an acceptance window no longer than 12 hours, filesystem assurance
`USER_ACCEPTED_REDUCED_ASSURANCE_ONE_RUN`, and these exact roots:

- scratch: `build/phase3d-reproduction-successor/2089fc297bb0c5cbce969827c9265a1c`
- rehearsal output:
  `build/phase3d-reproduction-successor/2089fc297bb0c5cbce969827c9265a1c/rehearsal-project/data/silver/reproductions/rule235-silver-2089fc297bb0c5cb`
- live create-once output:
  `data/silver/reproductions/rule235-silver-2089fc297bb0c5cb`

The probe bounds the candidate at 100,000,000 bytes, consumption input at
100,000 bytes, and result at 262,144 bytes. The successor bounds its plan at
262,144 bytes. No independent filesystem quota, total network-byte limit,
process-tree containment, or memory containment exists; no result may claim
one.

## 7. Failure, retention, and retry

There is one probe dispatch and at most one platform-dispatched controller
launch. The exact locked-install invocation sets `--retries 0`,
`PIP_RETRIES=0`, `--resume-retries 0`, and `PIP_RESUME_RETRIES=0`; no
successor-managed package transport retry or incomplete-download resume/restart
retry is permitted. A pip version that does not recognize either option must
refuse before network contact.
There is no action/controller retry, manual in-place retry, second candidate
set, alternate runtime after selection, second controller, fallback index,
path discovery, overwrite, repair, deletion cleanup, or reuse of this ActionId.
Normal handle closure and process termination remain required. All success,
partial, refusal, capture, plan, probe, output, and terminal material is retained
create-once for review.

If no candidate is eligible, or any later stage fails or is uncertain, the
action closes consumed and Phase 3 remains incomplete. A different attempt
would require a new exact governance decision; it cannot be inferred from Rule
234 or Rule 235.

## 8. Hard exclusions and expiry

Rule 235 never permits contact with or mutation of canonical `.venv`, canonical
`data/gold`, any gold artifact, accepted analytical report content, private
accounts, credentials, secrets, provider accounts or builds, live market data,
brokerage systems, orders, trades, other projects, or any Phase 4 resource.
The exact source-manifest-bound `src/mrie/gold/*` files are source code, not
gold artifacts, and remain eligible only as part of that frozen 54-file source
closure. Existing raw and accepted silver inputs are read-only and remain
immutable. The literal path
`old stock app builds/BREAKOUT (live).lnk` remains preserved, unopened,
unresolved, unqueried, unchanged, and excluded from every inventory and action.

After a successful terminal, Rule 234 may autonomously perform its unchanged
Phase 3 closure sequence: deterministic checks, exact result reconciliation,
one fresh independent completion review, compact in-root documentation, and
root-controlled final readback. Only after all those Rule 234 completion
criteria pass may Codex record Phase 3 complete. Rule 235 expires at terminal
readback. Rule 234 expires at Phase 3 final readback. Codex then stops before
Phase 4.

## 9. Direct acceptance gate

This snapshot remains `NOT_ACCEPTED / NOT_EFFECTIVE / NO_AUTHORITY_CONSUMED`
until its exact final governance identities pass one fresh independent review
and root-controlled readback and the user directly accepts the sole presented
decision. No magic phrase is required: an unambiguous `accept` in response to
that sole decision is sufficient.
