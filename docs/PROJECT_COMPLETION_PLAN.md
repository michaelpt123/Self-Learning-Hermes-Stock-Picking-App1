# MRIE Project Completion Plan

**Planning date:** August 25, 2026
**Status:** Planning estimate, not phase authorization

This plan translates the canonical roadmap into visible work packages and decision points. Estimates assume sequential work, prompt user decisions, available lawful data, proportionate independent review, and no major provider or licensing delay. Only the phase named in `CURRENT_PHASE.md` is authorized.

## Current state

- Phase 0: complete and accepted.
- Phase 1: complete and accepted.
- Phase 2: Checkpoints 2A, 2B, 2C, and 2D complete and accepted; Phase 2 accepted and closed.
- Phase 3: open after governance-only closure candidate `0101e8acf4b6bd748655938e34c323680e998fd5` was rejected `ONE_P1 / ONE_P2 / ZERO_P3` — Checkpoint 3A complete and accepted; Checkpoint 3B closed as "candidate rejected, evidence admitted" under ADR 0011; Checkpoint 3C explicitly deferrable, unexecuted, and breadth `DATA_INSUFFICIENT`; Checkpoint 3D-minimal accepted within Research Slice 1; full Checkpoint 3D still missing its clean-environment canonical reproduction and exact equivalence evidence.
- Research Slice 1 (Checkpoint 3D-minimal silver, Phase 4 price/volume-only baseline, Phase 5 Markdown report): complete, independently approved, explicitly accepted, and closed September 6, 2026.
- Storage/relocation track (ADR 0010, `M:` candidate, Stage B, R5–R11): parked.
- Design checkpoint `IR-D1` and offline implementation checkpoint `IR-I1` are complete, independently approved, accepted, and closed. Incomplete IR-S1, live IR-R1, and IR-A1 are inactive optional incremental-refresh work rather than prerequisites for the missing full-3D reproduction. Checkpoint 3C acquisition, clean-environment reproduction execution, dependency bootstrap, a second vintage, and Phases 6–11 remain unauthorized pending separate exact decisions.
- Automated market tasks and scheduled research reports: not implemented.

The Checkpoint 3B run used ordered universe `mrie.core19.v1`, exactly 400 XNYS sessions ending `2026-08-28`, and one explicit command invocation. The complete acquisition-level raw snapshot is labeled `LATEST_REVISED_HISTORY` with quality state `WARN`, and every derived artifact carries the ADR 0011 admission labels. That command must not be run again. Additional Yahoo access and incremental retrieval remain unauthorized; the first research artifacts are descriptive revised-history reconstructions until a second governed vintage exists.

## Remaining timeline

| Phase | Work packages | Primary deliverable | Planning range | User decision gate |
| --- | --- | --- | ---: | --- |
| 2 — Requirements and sources | Requirements → contracts → source/licensing comparison → source plan | Approved source plan and data contracts | 1–2 weeks | Cadence, budget, source approval |
| 3 — Market-data pipeline | Adapter foundation → core 19-instrument acquisition → point-in-time breadth inputs → normalization, quality, and reproduction | Governed dataset that explicitly separates latest-revised inputs from genuinely point-in-time evidence | 3–5 weeks after source approval | Provider access and each Phase 3 checkpoint authorization |
| 4 — Rotation baseline | Transparent components → leadership rules → leakage tests → diagnostics | Explainable sector baseline | 2–3 weeks | Indicator definitions and thresholds — pre-registered September 6, 2026 as `mrie.phase4_baseline.v1` ([`PHASE_4_SPECIFICATION.md`](PHASE_4_SPECIFICATION.md)) |
| 5 — Six-month reconstruction | Episodes → transition ledger → before/during/after analysis → report | First traceable research report | 1–2 weeks | Review transition definitions |
| 6 — Rotation Score v1 | Normalization → weights → sensitivity → attribution | Explainable 0–100 sector score | 2–3 weeks | Approve scoring specification |
| 7 — Probability baselines | Labels → walk-forward design → baselines → calibration | 5/10/20/60-day probability study | 3–5 weeks | Approve targets and evaluation rules |
| 8 — Narrative features | Sources → extraction contract → human validation → incremental-value test | Governed narrative experiment | 3–6 weeks | Approve text sources and human-review gate |
| 9 — Company/Management engines | Universe → fundamentals → management evidence → separate scores | Explainable company research candidates | 4–8 weeks | Company universe and optional Form 4/contract experiments |
| 10 — Advanced models | Pre-registration → complex models → uncontaminated evaluation → promote/reject | Advanced-model research decision | 4–8 weeks | Decide whether complexity adds stable value |
| 11 — Operational product | Monitoring → dashboard → scheduled reports → recovery procedures | Routine research product | 3–6 weeks | Approve each operational capability separately |

## Milestones

- First reproducible historical sector-transition report: after Phase 5, approximately 7–12 implementation weeks after source approval.
- Rotation Score v1: after Phase 6, approximately 9–15 implementation weeks after source approval.
- Walk-forward probability baselines: after Phase 7, approximately 12–20 implementation weeks after source approval.
- Individual-company research candidates under the current roadmap: Phase 9.
- Scheduled reports and dashboard under the current roadmap: Phase 11.
- Full roadmap through Phase 11: approximately 25–47 weeks if every experimental phase proceeds.

Phases 8 and 10 may legitimately conclude that added complexity does not create stable incremental value. MRIE will record that result rather than force the capability into production.

## Report and automation decision

Phase 5 produces a reproducible report when invoked; it does not schedule the report. Phase 11 currently governs scheduled reports and operating-system task registration. After the Phase 5 or Phase 6 workflow proves reliable, the user may request a separately governed roadmap amendment to operationalize a limited report earlier. No schedule should automate an unvalidated research process.

## Individual-company timing decision

The current roadmap introduces governed individual-company research candidates in Phase 9. After the Phase 5 sector study, the user may choose either:

1. retain Phase 9 for all company-level work; or
2. request a narrowly scoped roadmap amendment for a transparent constituent watchlist that remains separate from the Company Engine and makes no recommendation claim.

No such amendment is authorized by this planning document.
