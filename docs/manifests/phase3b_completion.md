# MRIE Checkpoint 3B Completion Candidate

**Checkpoint:** Phase 3, Checkpoint 3B — Core 19-instrument controlled acquisition
**Authorization date:** August 30, 2026
**Completion-candidate date:** August 30, 2026 (America/New_York)
**Authorization commit:** `a89443fe8c561d2ad30e9d914c6ad43e87aba826`
**Implementation commit:** `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`
**Correction implementation:** `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff`
**Status:** Both the original and corrected candidates were independently rejected; no replacement candidate exists, and the authorized one-shot attempt remains consumed

The original acquisition result and its code identity remain historical and immutable. The P1 disposition, corrective implementation, clean correction gate, and preserved-artifact evidence are recorded in [`phase3b_review_corrections.md`](phase3b_review_corrections.md).

## Authorized scope

Checkpoint 3B was limited to the minimum governed live Yahoo/yfinance boundary and one explicit initial backfill for ordered universe `mrie.core19.v1`: `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC`, `SPY`, `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, and `UUP`. The required window was exactly 400 XNYS sessions from `2025-01-27` through cutoff `2026-08-28` under calendar identity `mrie.calendar.xnys.exchange_calendars.4.13.2.v1`.

The authorization permitted HTTPS access only to `query2.finance.yahoo.com` beneath `/v8/finance/chart/{SYMBOL}`, no account or credential, immutable preservation of exact received responses, and acquisition-level request, source, run, quality, and raw snapshot evidence. The initial history must be labeled `LATEST_REVISED_HISTORY`.

It did not authorize a second operator attempt, incremental or recurring retrieval, a scheduler, an alternate provider, universe expansion, import from another project, Migration 2, canonical silver or Parquet normalization, Checkpoint 3C or 3D, breadth, ETF flow, macro acquisition, feature engineering, relative strength, rotation calculations, scores, models, reports, suggestions, alerts, dashboards, brokerage connectivity, orders, or execution.

## Implementation and adversarial hardening

Implementation commit `8bcd4e0039438d6a717da3b40373d56d88b7fb8a` adds:

- exact ordered-universe and XNYS-calendar identities;
- a one-shot create-once attempt marker and clean committed preflight;
- bounded query2-only HTTPS access with TLS verification, explicit timeouts, rate limiting, controlled proxy/trust behavior, redirect rejection, response limits, and no credential;
- strict Yahoo chart-v8 parsing and raw-versus-source-aligned cross-checks;
- acquisition-level typed request, source, run, quality, and snapshot manifests;
- fail-closed all-19-by-400 completeness rules and immutable content-addressed raw publication; and
- adversarial tests for Git identity and mode preflight, endpoint identity, hostile response/schema inputs, retry boundaries, request isolation, immutable-publication races, close failures, rollback behavior, duplicate snapshots, import isolation, and scope controls.

These were the implementation and audit claims submitted in the original candidate. Independent review later found the COMPLETE-publication P1 documented in [`phase3b_review_corrections.md`](phase3b_review_corrections.md); the original candidate was therefore rejected despite the other reconciled evidence.

## Clean implementation preflight

The complete project-local gate passed on clean committed `main` at implementation commit `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`, with no Git remote:

- 681 tests collected: 674 passed and seven documented skips;
- the skips were six real-link tests limited to unavailable Windows symbolic-link privilege error 1314 and one negative-path test skipped because the exact calendar dependency was installed;
- statement coverage: 94.68%;
- branch coverage: 90.14%;
- combined coverage: 93.60%;
- Ruff lint and formatting: passed across 103 files;
- strict mypy: passed across 40 source files;
- dependency integrity and `pip check`: passed;
- module and console commands: passed;
- DuckDB Migration 1 remained checksum-valid and current at version 1 of 1;
- doctor: 34 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO` for clean Git status; and
- security, tracked-history secret, exact runtime-import, Git-topology, lock-hash, and warehouse checks passed.

The exact 65-distribution lock was installed in MRIE's dedicated project-local `.venv`. Its SHA-256 is `7E726F3F5AA7E229869CE46F857AF39E81441468D50DE535CD8383D8C2E6581E`. It retains exact `yfinance==1.7.0`, adds exact `exchange-calendars==4.13.2`, and passed installed-version and import-origin verification.

## One-shot acquisition result

The authorized command was invoked exactly once after the clean committed gate:

```powershell
.\.venv\Scripts\python.exe -m mrie source acquire-core --cutoff 2026-08-28 --confirm-yahoo-risk
```

It succeeded without an operator rerun.

- Attempt marker: `data/raw/yahoo/checkpoint3b-initial-backfill-attempt.json`
- Run ID: `c3b-20260828-20260831t023624z-8bcd4e003943`
- Snapshot ID: `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`
- Started: `2026-08-31T02:36:24.821547Z`
- Completed and decision-eligible: `2026-08-31T02:39:26.239217Z`
- Code identity: `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`
- Configuration fingerprint: `4ADB94DECA5D1434D2B4E6BFEB3AF1345E16984D8BDB4164EFEE56C9C1F820F4`
- Snapshot-manifest SHA-256: `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`
- Result: 19 complete instruments, 400 exact sessions each, 7,600 records, no failed, invalid, partial, quarantined, rejected, or substituted instruments
- Publication state: `COMPLETE`
- Quality state: `WARN`
- History basis: `LATEST_REVISED_HISTORY`

The marker now permanently consumes the one authorized Checkpoint 3B operator attempt. The acquisition command must not be run again, and the marker must not be removed, without new explicit authorization.

## Independent local artifact reconciliation

A separate read-only reconciliation of the completed project-local acquisition found:

- 62 unique regular artifact files totaling 918,622 bytes under `data/raw/yahoo`;
- one attempt marker;
- 19 exact raw response files totaling 855,720 bytes;
- 42 canonical manifests: 19 request, 19 source, two run (`STARTED` and `COMPLETE`), one quality, and one snapshot;
- every manifest validated through its exact typed schema, canonical byte representation, identity-addressed path, and referenced hash/size;
- every request used the exact symbol, end-exclusive date window, history basis, safe query-free identity, and query2 chart endpoint;
- every response reported a null Yahoo chart error, the exact requested symbol, and 400 timestamps with matching OHLC, volume, and adjusted-close arrays over the exact XNYS session set;
- every snapshot partition matched the exact raw-response inventory, hash, size, and 400-record count;
- no linked artifact, duplicate path, silver/gold output, Parquet file, Migration 2, or unauthorized warehouse change; and
- aggregate inventory SHA-256 `E7D601353F536044D35693E5ACB3EB74F5001BF8CBA1D98F9D5B73C3CD2DE59B`.

The aggregate inventory digest is SHA-256 over sorted UTF-8 lines of the form `FILE_SHA256  BYTE_COUNT  PROJECT_RELATIVE_POSIX_PATH\n` for every file under `data/raw/yahoo`, including the one-shot marker.

The acquired Yahoo responses and acquisition manifests remain Git-ignored, private, and project-local. They are not redistributed in the tracked final-review archive because licensing remains `UNKNOWN`; an independent data-artifact review must inspect them read-only in this MRIE root and reconcile them to the digest above.

## Quality disposition and limitations

The complete snapshot correctly carries `WARN`, not `PASS`:

- `core19.identity`: `PASS`;
- `xnys.coverage`: `PASS`;
- `source.schema`: `PASS`;
- `availability.inferred`: `WARN` for 7,600 records;
- `revision.history`: `DATA_INSUFFICIENT` for 7,600 records because only one received vintage exists;
- `licensing.status`: `WARN` for 7,600 records because Yahoo licensing remains `UNKNOWN` under ADR 0008; and
- `capital_gains.mapping`: `DATA_INSUFFICIENT` for 19 instruments because v1 preserves raw values without a supported downstream canonical mapping.

Price, adjusted price, volume, distributions, and splits remain `DEMAND_PROXY`. This snapshot does not establish breadth, Estimated Flow, Observed Flow, institutional activity, or literal dollar migration. Its historical values were available to MRIE only at their actual retrieval times; they are not point-in-time vintages for earlier simulated decisions.

## P1 review-correction overlay

Independent review of evidence commit `5f5d60c679547fb1f6b4874344ff25caaac5210d` rejected the original candidate because raw-payload and prerequisite-manifest guards could be released before COMPLETE snapshot commit. The user authorized a narrowly bounded correction at governance commit `41f1cce491bc3918ecf9b839f4aed861f13714d7`.

Corrective implementation `8d77d8930cad447fc11dcf1c42cacbc5f0b80aff` was submitted with the claim that it retained exact evidence identities through native commit and closed the missing/restored and mutation/replacement handoff windows. It preserved the tested rollback and duplicate-COMPLETE behavior and passed the clean offline 700-test gate recorded in [`phase3b_review_corrections.md`](phase3b_review_corrections.md). Fresh review later disproved complete evidence retention by identifying both repeatable caller-input consumption and the unresolved new-hard-link interval; those findings are controlling. A post-correction read-only reconciliation nevertheless confirmed that the one-shot marker and 62-file, 918,622-byte ignored acquisition inventory remained unchanged.

The corrected implementation did not perform an acquisition. Run `c3b-20260828-20260831t023624z-8bcd4e003943`, snapshot `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`, and all acquired artifacts remain bound to historical implementation `8bcd4e0039438d6a717da3b40373d56d88b7fb8a`.

The historical acquisition evidence still shows all 19 instruments, the exact 400-session coverage, source-contract checks, bound lineage, and explicit limitations. The corrected candidate did not meet the complete Checkpoint 3B exit criteria because fresh review found that the P1 publication boundary was neither fully closed nor fully covered. Those acquisition facts therefore remain historical evidence only and are not acceptance evidence.

## Exit and acceptance boundary

This record is not acceptance. Fresh independent review rejected the correction overlay for the findings preserved in [`phase3b_fresh_review_rejection.md`](phase3b_fresh_review_rejection.md), and no replacement candidate exists. Checkpoint 3B remains rejected and unaccepted. No implementation checkpoint is active. The completed one-shot authorization is exhausted; no additional Yahoo access or rerun is authorized. Checkpoints 3C–3D and Phases 4–11 remain unauthorized.
