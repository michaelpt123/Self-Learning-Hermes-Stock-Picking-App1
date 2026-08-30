# MRIE Manual Portfolio Context

**Policy version:** `mrie.portfolio_context.v1`
**Authorization date:** August 28, 2026
**Status:** Manual private context authorized; no live tracking or implementation checkpoint active

## Purpose

The portfolio-context record lets MRIE consider positions explicitly supplied by the user when discussing exposure, concentration, company thesis, and sector or market-regime pressure. It is a contextual overlay, not a trading engine, brokerage record, canonical market dataset, or modification of MRIE's frozen research universe.

The exact private record is stored at `data/private/portfolio/position_snapshots.jsonl`. The `data/private` tree is Git-ignored and remains separate from raw, silver, gold, warehouse, quarantine, report, and model paths. It is a local plaintext file and must never contain a brokerage login, password, API key, account number, broker name, payment detail, or other access credential. Git ignore prevents accidental commits but is not encryption and does not prevent operating-system or cloud backups; local Windows account and disk protections remain the user's privacy boundary.

## Evidence and separation rules

- Every position, cost basis, display price, transaction, thesis, and note is labeled `USER_REPORTED` unless independently governed evidence is authorized later.
- User-displayed current and extended-hours prices are snapshots with unknown observation times unless the user supplies an exact time. They are not canonical MRIE price observations and must not be backfilled or silently refreshed.
- Exact quantities and cost bases remain in the ignored private record and must not be copied into tracked governance, reports, logs, tests, fixtures, or source code.
- A held symbol does not become a member of the frozen 19-instrument research universe, a Capital Engine input, a Company Engine candidate, or a model feature merely because the user owns it.
- When a held symbol already belongs to the frozen universe, position metadata remains separate from the instrument's future governed market data.
- Missing portfolio information is `NOT_REPORTED`; it is never inferred as zero.

## Permitted use

The manual record may support:

- exact arithmetic summaries using values supplied by the user;
- qualitative exposure and concentration context;
- separate tracking of company-specific thesis, sector or industry pressure, and broader market-regime pressure;
- thesis, invalidation, and decision notes explicitly stated by the user; and
- later comparison with approved MRIE research signals while preserving disagreement and uncertainty.

It may not produce or trigger automatic buy, sell, hold, sizing, entry, exit, target, stop, order, or execution instructions. A portfolio-aware observation must remain explainable and distinguish user-reported facts from MRIE-derived research.

## Manual update protocol

1. Update the private record only from an explicit user statement.
2. Append one complete snapshot for each confirmed update. The latest complete snapshot is current; prior snapshots remain local history and are never silently rewritten.
3. If the user reports only a partial change, append a complete snapshot but mark every unchanged value with explicit `carried_forward_from_snapshot_id` provenance. Only the changed fields may be labeled as newly user-reported. If no reliable prior snapshot exists, require a complete replacement snapshot.
4. Preserve the date, time zone, and precision actually supplied. Do not invent seconds or market timestamps.
5. Treat an intended or considered transaction as a decision note, not an executed trade.
6. Change shares or cost basis only after the user explicitly confirms execution or supplies a replacement position snapshot.
7. Record thesis and invalidation notes separately from sector and regime observations.
8. Never request or store brokerage credentials, an account number, or a broker name.
9. Do not connect to a brokerage, portfolio service, price feed, website, API, or external file under this authorization.

Live prices, automated updates, portfolio-aware reports, alerts, scheduled monitoring, external data, model inputs, and implementation work require separate explicit authorization under the governing phase process.
