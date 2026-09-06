# MRIE Phase 4 Specification — Price/Volume-Only Deterministic Rotation Baseline

**Policy version:** `mrie.phase4_baseline.v1` (frozen configuration: [`../config/research/phase4_baseline.v1.yaml`](../config/research/phase4_baseline.v1.yaml))
**Experiment ID:** `exp-phase4-baseline-v1`
**Pre-registered:** September 6, 2026, under [`ADR 0011`](adr/0011-content-hash-evidence-invariant-and-tiered-authority.md) Decision 6, before any adjusted-close or volume value of the admitted snapshot was inspected by the author or by project code beyond byte hashing (`mrie evidence verify` reads bytes to hash them and interprets nothing).
**Governing documents:** [Architecture Blueprint v1.1](ARCHITECTURE_BLUEPRINT.md) §5, §6, §9–14, §22–24; `mrie.contracts.v1`; `mrie.quality.v1`; [`CURRENT_PHASE.md`](CURRENT_PHASE.md) (controlling authorization)
**Status:** Frozen. Any parameter change after a Phase 4 result has been inspected creates `mrie.phase4_baseline.v2`; v1 is not tuned.

## 1. Research question and claim ceiling

Which of the eleven sector ETFs in `mrie.core19.v1` showed Demand Proxy leadership — measured only by price relative strength versus `SPY` and by volume participation — across the 400 XNYS sessions from `2025-01-27` through `2026-08-28`, and where did leadership transitions occur?

This is a deterministic, descriptive reconstruction, not a forecast and not a trade recommendation. No hypothesis test is registered and no statistical inference is performed. Every derived record and every report statement carries the ADR 0011 admission labels (`UNSEALED_HISTORICAL_EVIDENCE`, `LATEST_REVISED_HISTORY`, `AVAILABILITY_INFERRED`, `REVISION_UNKNOWN`, `LICENSING_UNKNOWN`, `CAPITAL_GAINS_DATA_INSUFFICIENT`, `PUBLICATION_NOT_PROVEN_LINEARIZABLE`) and a claim label of at most `INFERRED`. `VERIFIED` is unreachable from a single vintage; revision sensitivity is untested until a second governed vintage exists.

## 2. Inputs and point-in-time basis

- **Source snapshot:** `snapshot-c3b-20260828-20260831t023624z-8bcd4e003943` (snapshot-manifest SHA-256 `4CD1702FD4236B70A29104C7367BD82FF84947630D0D00C32AD97C63AEE61CA1`), normalized by Checkpoint 3D-minimal to `mrie.observation.v1` records under `transformation_version mrie.silver.yfinance.v1`. Phase 4 reads silver only; it never reads raw payloads, `data/private`, `M:`, or the network.
- **Fields used:** `price.adjusted_close` with `price_basis TOTAL_RETURN_ADJUSTED` (the provider's latest back-adjusted series, `LATEST_REVISED_HISTORY`) and `volume.shares`. Raw OHLC, distributions, and splits are not inputs to v1.
- **Calendar and sessions:** `mrie.calendar.xnys.exchange_calendars.4.13.2.v1`; sessions are indexed `t = 0 … 399` in calendar order; `event_time` of each bar is the 16:00 America/New_York close of session `t` in UTC.
- **Decision time:** 21:00 America/New_York on session `T`, using bars with `event_time` through the session-`T` close. Feature lag is zero sessions; no bar after the session-`T` close is readable at decision `T`. This is enforced by construction (features are computed from the session-ordered array up to and including index `T`) and by the temporal-integrity tests in §9.
- **Availability basis:** every record's `availability_time` equals its `retrieval_time` (`2026-08-31T02:39:26Z`, `AVAILABILITY_INFERRED`). Strict as-of eligibility would therefore make every session ineligible before that instant. Phase 4 v1 is explicitly a **revised-history simulation**: the simulated decision at session `T` uses the single-vintage values as they exist today. Every state record carries `availability_basis: REVISED_HISTORY_SIMULATION`. This is why the claim ceiling is `INFERRED`.

## 3. Universe

- **Ranked sectors (11), in `mrie.core19.v1` order:** `XLK`, `XLF`, `XLI`, `XLE`, `XLV`, `XLY`, `XLP`, `XLU`, `XLB`, `XLRE`, `XLC`.
- **Benchmark:** `SPY`.
- **Context instruments (7), measures computed and reported, never ranked and never eligible for a leadership state:** `QQQ`, `IWM`, `GDX`, `GLD`, `TLT`, `HYG`, `UUP`.
- **Tie-break everywhere:** universe order (the earlier symbol in the list above takes the better rank). No hidden tie-breaking.

## 4. Measures (Demand Proxy, price and participation sub-scores kept separate)

For sector or instrument `i`, session `T`, lookback `L ∈ {20, 60, 120}` sessions, adjusted close `AC`:

| Measure | Definition | Sub-score | Evidence category |
| --- | --- | --- | --- |
| `return.log[L]` | `ln(AC_i[T]) − ln(AC_i[T−L])` | price | `DEMAND_PROXY` |
| `relative_strength.log[L]` | `return.log[L](i) − return.log[L](SPY)` = change in `ln(AC_i / AC_SPY)` over `L` sessions | price | `DEMAND_PROXY` |
| `relative_strength.z[L]` | cross-sectional z-score of `relative_strength.log[L]` across the 11 ranked sectors at `T`: `(x − mean) / sd`, sample standard deviation (`n − 1`); if `sd = 0` then `z = 0` | price | `DEMAND_PROXY` |
| `composite.rs` | equal-weighted mean of `relative_strength.z[20]`, `[60]`, `[120]` | price | `DEMAND_PROXY` |
| `volume.participation` | mean daily `volume.shares` over the 20 sessions ending at `T` inclusive ÷ median daily `volume.shares` over the 120 sessions ending at `T` inclusive | participation | `DEMAND_PROXY` |
| `volume.participation_confirms` | `true` when `volume.participation ≥ 1.0`, else `false`; reported as confirming or conflicting evidence, never part of the composite | participation | `DEMAND_PROXY` |

Every measure record carries `policy_version`, `lookback`, `lag_sessions = 0`, `formula_id`, `input_field`, `price_basis`, `history_basis`, `availability_basis`, and `status ∈ {OK, DATA_INSUFFICIENT}`.

Breadth, Observed Flow, and Estimated Flow sub-scores are fixed `DATA_INSUFFICIENT` (no governed breadth or flow source is admitted). Regime and narrative context are `NOT_EVALUATED`. None of these is converted to zero or neutral.

## 5. Ranking

At each evaluable session `T`, the 11 ranked sectors are ordered by `composite.rs` descending; rank 1 is the strongest. Ties are broken by universe order. Context instruments receive no rank.

## 6. Leadership state policy (hysteresis and persistence)

- **Warm-up:** sessions `t < 120` are `NOT_EVALUATED` for every sector (lookback 120 and the 120-session volume median need index `T − 120 ≥ 0` and 120 volumes). First evaluable session index is 120; 280 sessions (`t = 120 … 399`) are evaluable.
- **Entry condition** `E(T)`: rank ≤ 3. **Exit condition** `X(T)`: rank ≥ 6. Ranks 4–5 form the hysteresis band: they neither enter nor exit.
- **Persistence:** 5 consecutive evaluable sessions.
- **Per-sector transitions**, evaluated in session order using only ranks at or before `T`:
  - `NEUTRAL` (or the session after `EXITED`): if `E(T)` → `EMERGING` with run length 1; otherwise `NEUTRAL`.
  - `EMERGING`: if `E(T)` → run length + 1; when the run length reaches 5 → `LEADING` at `T` (confirmed timestamp = decision `T`; first-observed timestamp = the first session of the run). If `E(T)` fails → `NEUTRAL`, run length reset.
  - `LEADING`: if `X(T)` → `WEAKENING` with run length 1; otherwise remain `LEADING`.
  - `WEAKENING`: if `X(T)` → run length + 1; when it reaches 5 → `EXITED` at `T` (episode end = decision `T`, termination reason `EXIT_RULE_SUSTAINED`). If `X(T)` fails → `LEADING`, run length reset; the episode continues.
  - `EXITED` lasts exactly one session; the next evaluable session is evaluated from the `NEUTRAL` rule.
- **Co-leadership overlay:** at session `T`, among the sectors whose underlying state is `LEADING`, let `S*` be the highest `composite.rs` and `sd_T` the sample standard deviation of `composite.rs` across the 11 ranked sectors at `T`. Every `LEADING` sector with `composite.rs ≥ S* − 0.25 × sd_T` is reported as `CO_LEADING` when at least two sectors satisfy that band; otherwise the single sector in the band is `LEADING`. `LEADING` sectors outside the band remain `LEADING`. The overlay changes the reported state only; run lengths, entry, and exit are unaffected, and an episode continues across `LEADING`/`CO_LEADING` changes.
- **Gaps and missing data:** if any ranked sector or `SPY` lacks a valid adjusted close or volume for a session in the required window, that sector's measures are `DATA_INSUFFICIENT` at `T`; ranking requires all 11 sectors and `SPY` valid, otherwise every sector is `NOT_EVALUATED` at `T`. A `NOT_EVALUATED` session resets persistence run lengths and never terminates an open episode. (The admitted snapshot is `COMPLETE` for 19 × 400 bars, so this rule is expected to be exercised only by tests.)
- **No retrospective rewriting:** the state at `T` is final once computed; later sessions never alter it. Provisional (first-observed) and confirmed timestamps are stored separately.

## 7. Episodes and handoffs (Blueprint §14)

An **episode** is the interval a sector holds `LEADING` or `CO_LEADING` under this policy. Its record contains: `episode_id` (`ep-mrie.phase4_baseline.v1-<SYMBOL>-<confirmation_session_date>`), symbol, policy version, per-session state sequence, first-observed and confirmed decision timestamps, end decision timestamp, trading-session duration (confirmation through end, inclusive), sector log return and `SPY`-relative log return from the confirmation close to the end close, mean `volume.participation` over the episode, Observed Flow / Estimated Flow / breadth = `DATA_INSUFFICIENT`, regime and narrative = `NOT_EVALUATED`, coverage, claim label (`INFERRED`), termination reason (`EXIT_RULE_SUSTAINED` or `OPEN_AT_CUTOFF` for episodes still open at `2026-08-28`), and run identifiers.

A **handoff** record is created for every pair (predecessor, successor) where the predecessor episode's `WEAKENING` onset or exit confirmation lies within 10 sessions before or after the successor episode's confirmation. It records the two episode IDs, overlap in sessions (both `LEADING`/`CO_LEADING`), lag in sessions (successor confirmation minus predecessor exit; negative when the successor confirmed first), scope, contemporaneous participation evidence, and an `INFERRED` claim label. It never states that dollars moved from predecessor to successor.

## 8. Outputs and run manifest

Phase 4 (`mrie gold build`) writes under `data/gold/<run_id>/`: `measures` (long records: `session_date`, `symbol`, `measure`, `lookback`, `value`, `status`), `ranks`, `states` (per session per sector: underlying state, reported state, run length, rank, first-observed and confirmed timestamps), `episodes`, `handoffs`, and a run manifest binding: run and experiment IDs; start, completion, and data-cutoff (`2026-08-28`) timestamps; code identity (Git commit); the SHA-256 of `config/research/phase4_baseline.v1.yaml` and its frozen values; dependency-lock identity; raw snapshot ID and manifest hash; silver snapshot ID and manifest hash; policy version; validation outcomes; the admission labels; and output identities with checksums. Outputs become visible with the manifest or are marked incomplete.

Rerunning the same commit on the same silver snapshot must reproduce byte-identical outputs.

## 9. Tests required before any result is inspected

- Formula known-answer tests for each measure with hand-computed values.
- Cross-sectional z-score, zero-dispersion, and tie-break tests.
- State-machine tests: entry after exactly 5 sessions, reset on a single failing session, hysteresis band (ranks 4–5) holding `LEADING`, exit after exactly 5 sessions of rank ≥ 6, one-session `EXITED`, co-leadership band, gap reset, open-at-cutoff termination.
- Temporal-integrity tests: perturbing any bar after session `T` leaves every measure, rank, and state at `T` unchanged; warm-up sessions are `NOT_EVALUATED`; no measure at `T` reads index `> T`.
- Abstention tests: breadth and flow sub-scores are `DATA_INSUFFICIENT` and never zero; `DATA_INSUFFICIENT` and `NOT_EVALUATED` never become `NEUTRAL`.
- Determinism test: two runs on the same inputs produce identical output hashes.

## 10. Invalidation

A run is invalid — retained, labeled invalid, never presented as evidence — if any feature at `T` reads an observation with `event_time` after the session-`T` close; if a silver input hash differs from the silver snapshot manifest; if the run manifest is missing, incomplete, or mismatched in code, configuration, lock, or snapshot identity; if silver quality is `FAIL`; or if any v1 parameter was changed after results were inspected without creating v2.

## 11. Report classification rules consumed by Phase 5

At the report's as-of session (`2026-08-28`): the **strengthening Demand Proxy** table lists ranked sectors whose reported state is `EMERGING`, `LEADING`, or `CO_LEADING`, or whose rank is ≤ 3, ordered by rank; the **weakening Demand Proxy** table lists ranked sectors whose reported state is `WEAKENING` or `EXITED`, or whose rank is ≥ 9, ordered by rank descending. Both tables show every lookback's relative strength, the composite, volume participation and its confirmation flag, the state, run length, and the claim label. The credible capital-outflow and capital-inflow sections are `DATA_INSUFFICIENT` (no flow source). Regime context is `NOT_EVALUATED`.

## 12. Non-authorization

This specification does not authorize the Rotation Score (Phase 6), any weighting beyond the equal-weighted composite above, machine learning, breadth or flow acquisition, Checkpoint 3C, a second vintage, scheduling, delivery, or any trading, sizing, entry, exit, target, or stop instruction.
