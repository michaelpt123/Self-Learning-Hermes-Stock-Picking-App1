# MRIE Research Slice 1 Acceptance Record

**Checkpoint:** Research Slice 1 — evidence verification, Checkpoint 3D-minimal silver normalization, Phase 4 price/volume-only deterministic baseline, and Phase 5 Markdown transition report
**Acceptance date:** September 6, 2026
**Accepted implementation:** `97a733771125a90accb367a82becc93e5404ba80`
**Accepted closure commit:** `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18`
**Independent-approval evidence commit:** `f776769f6c150b7e8ee16b8b4f9b64a67181bb5c`
**Status:** Complete, accepted, and closed

## Acceptance decision

The user explicitly accepted the independently approved Research Slice 1 completion candidate and authorized recording its completion on September 6, 2026. A fresh independent Codex review approved the second corrected candidate with no remaining P1, P2, or P3 findings.

The accepted implementation preserves the admitted single-vintage raw snapshot, provides its canonical silver normalization, implements the frozen `mrie.phase4_baseline.v1` price/volume-only deterministic baseline, and produces the first on-demand Phase 5 Markdown market-rotation report. It remains a research and decision-support result with claim ceiling `INFERRED`, not a trade recommendation.

## Accepted review artifact

The independently approved bundle is `research_slice_1_second_corrected_final_review_bundle_5f9b1ba.zip`, containing 314 entries representing 264 tracked files plus 50 directories, 1,413,282 bytes, with SHA-256 `6DC366222399835965C382E6122B61891D183076A47AE03FDDA7BECCAC8C9000`. Every archived file byte reconciled to closure commit `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18`.

The accepted implementation, closure, and approval evidence retain separate identities: `97a733771125a90accb367a82becc93e5404ba80` is the final implementation; `5f9b1ba15381dd6e1dd2f8c940449c7b91aacb18` is the reviewed closure tree; and `f776769f6c150b7e8ee16b8b4f9b64a67181bb5c` records the independent approval before acceptance.

## Accepted derived evidence

- Silver snapshot: `silver-snapshot-c3b-20260828-20260831t023624z-8bcd4e003943`, 45,729 records, manifest SHA-256 `0BB08F58D8799FFB693661DEE3DF8709AA85BFD537ECFFD07A23EC49BDDEA986`.
- Gold run: `gold-exp-phase4-baseline-v1-20260907t005504z`, 400 sessions, 280 evaluable, 21 episodes, 30 handoffs, manifest SHA-256 `8A00294AF9F0131E8A13CA726D52CA7D4902E95B9A4767D851508F929BF6C7AD`.
- Report: `reports/report-rotation-20260907t005617z/rotation_report.md`, 18,032 bytes, SHA-256 `495F37D6028EBE30FCAFD58C60D4A5B1599312CEF552F034550BA00A58DA132B`; manifest SHA-256 `CDBA64755468FAD6478C219AAB23D5F90D617A32F0A7D1CD02D52CC8BCD1DF9`.
- All 86,051 gold records carry the exact seven admission labels, `claim_label: INFERRED`, and `availability_basis: REVISED_HISTORY_SIMULATION`; the independent review found zero mismatches.

## Verification inherited from the accepted candidate

- Full project gate: 782 tests passed and eight documented Windows/dependency skips; statement coverage 94.98%, branch coverage 90.45%, combined coverage 93.96%.
- Ruff, formatting, strict mypy, dependency, doctor, security, secret, and Git-history checks passed; doctor reported 35 `PASS`, 0 `WARN`, 0 `FAIL`, and 1 `INFO` during development.
- Independent review reconciled every bundle byte, all 86,051 gold records, all 45,729 silver records, all six historical corrections, deterministic recomputation, future-bar temporal isolation, episode and handoff calculations, abstention behavior, and report obligations.
- `mrie gold verify` returned `PASS`; all report and upstream manifest identities reconciled.

## Authorization boundary after acceptance

Acceptance closes only Research Slice 1. No implementation checkpoint is active. It does not authorize a second vintage or incremental retrieval, network or source access, Checkpoint 3C, Migration 2, Phase 6 or later phases, scheduling or delivery, `M:` access, storage-track re-entry, security or host changes, brokerage connectivity, orders, recommendations, or trading.

The single-vintage outputs retain `LATEST_REVISED_HISTORY`, `REVISION_UNKNOWN`, `LICENSING_UNKNOWN`, and the `INFERRED` claim ceiling. Breadth, Observed Flow, and Estimated Flow remain `DATA_INSUFFICIENT`. No conclusion is promoted to a `VERIFIED` point-in-time claim.

The next possible decisions require new explicit authorization: an incremental-refresh design checkpoint (the only path to a second vintage and promotion testing), Checkpoint 3C breadth inputs, or a governance decision to re-enter or permanently close the parked storage track.
