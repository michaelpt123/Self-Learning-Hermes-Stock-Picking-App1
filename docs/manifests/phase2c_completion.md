# MRIE Checkpoint 2C Completion Candidate

**Checkpoint:** Phase 2, Checkpoint 2C — Source and Licensing Evaluation
**Authorization date:** August 28, 2026
**Completion-candidate date:** August 28, 2026
**Accepted starting point:** Checkpoint 2B acceptance and Checkpoint 2C authorization commit `6b7d6a81605959b48a4d6550da3f79823c2d65c9`
**Status:** Documentation complete; awaiting explicit user acceptance

## Authorized scope

Checkpoint 2C was limited to read-only comparison of publicly documented provider coverage, historical depth, point-in-time quality, licensing, cost, reproducibility, direct ETF flow or assets-under-management availability, evidence gaps, and TradingView's visual-companion boundary.

It did not authorize a source selection, expenditure, account, trial, credential, connection, API call, download, dependency change, Migration 2, data acquisition, source adapter, Parquet creation, market feature, rotation calculation, score, model, dashboard, report generation, alert, scheduled task, brokerage connection, or trade execution.

## Completion artifacts

- [`../sources/PHASE_2C_SOURCE_EVALUATION.md`](../sources/PHASE_2C_SOURCE_EVALUATION.md) — evaluation criteria, provider matrix, cost tiers, recommendation, licensing questions, evidence classifications, and gaps; and
- [`../adr/0006-phase2c-staged-source-recommendation.md`](../adr/0006-phase2c-staged-source-recommendation.md) — staged-source decision proposal.

## Recommendation

- Alpha Vantage premium is the preferred conditional core EOD candidate.
- ETF Global Constituents through Massive is the preferred conditional point-in-time breadth candidate.
- ETF Global Fund Flows through Massive is the preferred conditional later flow candidate, classified as Estimated Flow.
- FRED/ALFRED is recommended for later approved macro series and vintages.
- TradingView remains a human visual companion only.
- All paid candidates require written raw-retention, non-display analytics, derived-output, post-cancellation, coverage, and correction answers before selection.

## Key findings

- No reviewed provider satisfies every requirement under clearly compatible standard terms.
- Tiingo's standard retention terms and Massive core's default non-display restrictions conflict with MRIE.
- ETF Global exposes both `effective_date` and `processed_date`, supporting honest point-in-time lagging.
- The published ETF Global SPY sample indicates `fund_flow` is derived from the change in shares outstanding multiplied by prior NAV. MRIE therefore classifies it as Estimated Flow, not Observed Flow or institutional flow.
- Observed ETF flow and institutional investor-class flow remain `DATA_INSUFFICIENT`.
- The recommended staged planning cost is approximately $149/month for EOD plus constituents and approximately $248/month after the later flow add-on, subject to written terms and current checkout pricing.

## Verification

- The full project suite passed 150 tests; five real symbolic-link tests skipped only for documented Windows privilege error 1314.
- Statement coverage was 94.53% and branch coverage was 91.39%.
- Dependency, Ruff, formatting, strict mypy, CLI, warehouse, doctor, and security checks passed.
- Doctor reported 31 `PASS`, 1 `INFO`, and 0 `FAIL`; the informational result reflected the expected uncommitted documentation changes during verification.
- Every project-local Markdown link resolved.
- The two published ETF Global SPY sample flow values reproduced exactly from the change in shares outstanding multiplied by prior-day NAV.
- `git diff --check` passed.

## Exit assessment

The Checkpoint 2C exit requirement is met: MRIE has a source evaluation matrix and a recommended source plan for user review. The recommendation is conditional and creates no provider or implementation authorization.

## Acceptance boundary

This document is a completion record, not an acceptance record. Checkpoint 2C remains unaccepted until the user explicitly accepts it. Checkpoint 2D remains unauthorized unless the user separately chooses to begin the consolidated source plan and Phase 3 specification. Phases 3–11 remain unauthorized.
