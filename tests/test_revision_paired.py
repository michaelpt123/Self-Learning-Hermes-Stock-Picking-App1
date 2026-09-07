"""Synthetic-only proof for frozen-window paired baseline recomputation."""

from __future__ import annotations

import copy
import hashlib
import math
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

import mrie.revision.paired as paired_module
from mrie.gold.compute import BaselineTables
from mrie.gold.inputs import GoldInputs
from mrie.gold.policy import Phase4Policy, load_phase4_policy
from mrie.paths import AUTHORIZED_ROOT
from mrie.revision import (
    ComparisonWindow,
    SnapshotLineage,
    StructuralChange,
    StructuralChangeKind,
    build_revision_comparison_contract,
)
from mrie.revision.compare import compare_revision_values
from mrie.revision.contract import Phase4RevisionComparisonContract, RevisionContractError
from mrie.revision.models import (
    STRUCTURAL_OVERRIDE_KINDS,
    CanonicalComparisonKey,
    ComparisonStatus,
    NotComparableReason,
    RevisionResultState,
    RevisionValue,
    SidePresence,
    SilverIdentityState,
)
from mrie.revision.paired import (
    PAIRED_BASELINE_VERSION,
    PairedBaselineError,
    canonical_output_value,
    compare_paired_revision_values,
    derive_structural_changes,
    recompute_paired_baselines,
)
from mrie.revision.values import ReconciledRevisionValues, canonical_revision_field_semantics
from mrie.silver.manifests import (
    SilverPartition,
    SilverSnapshotManifest,
    canonical_silver_manifest_bytes,
)
from mrie.sources.calendar import xnys_sessions
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS

WINDOW = ComparisonWindow(
    first_session=date(2025, 1, 27),
    last_session=date(2026, 8, 28),
    session_count=400,
)
FROZEN_SESSIONS = tuple(
    item.session_date for item in xnys_sessions(WINDOW.first_session, WINDOW.last_session)
)
assert len(FROZEN_SESSIONS) == 400
PRIOR_AVAILABLE = datetime(2026, 9, 1, 12, tzinfo=UTC)
LATER_AVAILABLE = datetime(2026, 9, 2, 12, tzinfo=UTC)


def _manifest(
    policy: Phase4Policy,
    *,
    snapshot_id: str,
    raw_snapshot_id: str,
    raw_manifest_sha256: str,
    available: datetime,
) -> tuple[SilverSnapshotManifest, str]:
    partition = SilverPartition(
        path=f"data/silver/{snapshot_id}/observations.parquet",
        sha256="D" * 64,
        byte_count=1,
        record_count=1,
        min_event_time=datetime(2025, 1, 27, tzinfo=UTC),
        max_event_time=datetime(2026, 8, 28, 21, tzinfo=UTC),
        min_availability_time=available,
        max_availability_time=available,
    )
    manifest = SilverSnapshotManifest(
        snapshot_id=snapshot_id,
        parent_snapshot_id=raw_snapshot_id,
        parent_snapshot_manifest_sha256=raw_manifest_sha256,
        run_id=f"run-{snapshot_id}",
        code_identity="synthetic-paired-test",
        configuration_fingerprint="synthetic-configuration",
        admission_labels=policy.inputs.admission_labels,
        data_cutoff_at=datetime(2026, 8, 29, tzinfo=UTC),
        decision_eligible_at=available,
        universe_version_id=policy.universe.version_id,
        source_manifest_ids=(f"source-{snapshot_id}",),
        partitions=(partition,),
        quality_manifest_id=f"quality-{snapshot_id}",
        quality_state="WARN",
        created_at=available + timedelta(minutes=1),
    )
    digest = hashlib.sha256(canonical_silver_manifest_bytes(manifest)).hexdigest().upper()
    return manifest, digest


def _values(
    policy: Phase4Policy,
    sessions: tuple[date, ...],
) -> tuple[dict[str, tuple[float, ...]], dict[str, tuple[float, ...]]]:
    rates = {
        symbol: (len(CORE_UNIVERSE_SYMBOLS) - index) * 0.0001
        for index, symbol in enumerate(CORE_UNIVERSE_SYMBOLS)
    }
    rates[policy.universe.benchmark] = 0.0005
    prices = {
        symbol: tuple(100.0 * math.exp(rates[symbol] * index) for index in range(len(sessions)))
        for symbol in CORE_UNIVERSE_SYMBOLS
    }
    volumes = {
        symbol: tuple(1_000_000.0 + float((index % 20) * 1_000) for index in range(len(sessions)))
        for symbol in CORE_UNIVERSE_SYMBOLS
    }
    return prices, volumes


@pytest.fixture(scope="module")
def paired_inputs() -> tuple[
    Phase4Policy,
    Phase4RevisionComparisonContract,
    GoldInputs,
    GoldInputs,
]:
    policy, policy_sha256 = load_phase4_policy(AUTHORIZED_ROOT)
    sessions = FROZEN_SESSIONS
    prices, volumes = _values(policy, sessions)
    prior_manifest, prior_sha = _manifest(
        policy,
        snapshot_id="silver-prior",
        raw_snapshot_id="raw-prior",
        raw_manifest_sha256="A" * 64,
        available=PRIOR_AVAILABLE,
    )
    later_manifest, later_sha = _manifest(
        policy,
        snapshot_id="silver-later",
        raw_snapshot_id="raw-later",
        raw_manifest_sha256="B" * 64,
        available=LATER_AVAILABLE,
    )
    prior_lineage = SnapshotLineage(
        raw_snapshot_id="raw-prior",
        raw_snapshot_manifest_sha256="A" * 64,
        silver_snapshot_id=prior_manifest.snapshot_id,
        silver_snapshot_manifest_sha256=prior_sha,
    )
    later_lineage = SnapshotLineage(
        raw_snapshot_id="raw-later",
        raw_snapshot_manifest_sha256="B" * 64,
        silver_snapshot_id=later_manifest.snapshot_id,
        silver_snapshot_manifest_sha256=later_sha,
    )
    contract = build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=prior_lineage,
        later_snapshot=later_lineage,
        comparison_window=WINDOW,
        implementation_identity="synthetic-implementation",
        configuration_fingerprint="synthetic-configuration",
        dependency_lock_sha256="C" * 64,
    )
    prior = GoldInputs(
        silver_snapshot_id=prior_manifest.snapshot_id,
        silver_manifest=prior_manifest,
        silver_manifest_sha256=prior_sha,
        session_dates=sessions,
        prices=prices,
        volumes=volumes,
        max_availability_time=PRIOR_AVAILABLE,
    )
    later = GoldInputs(
        silver_snapshot_id=later_manifest.snapshot_id,
        silver_manifest=later_manifest,
        silver_manifest_sha256=later_sha,
        session_dates=sessions,
        prices=copy.deepcopy(prices),
        volumes=copy.deepcopy(volumes),
        max_availability_time=LATER_AVAILABLE,
    )
    return policy, contract, prior, later


def test_two_received_vintages_recompute_independently_over_exact_common_window(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior, later = paired_inputs
    result = recompute_paired_baselines(prior, later, policy, contract)
    assert result.schema_version == PAIRED_BASELINE_VERSION
    assert result.contract_id == contract.contract_id
    assert result.common_session_count == 400
    assert result.prior is not result.later
    assert result.prior.ranks == result.later.ranks
    assert result.prior.states == result.later.states
    assert result.structural_changes == ()


@pytest.mark.parametrize("side", ["prior", "later"])
def test_incomplete_session_window_abstains_by_raising(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
    side: str,
) -> None:
    policy, contract, prior, later = paired_inputs
    broken = replace(prior if side == "prior" else later, session_dates=prior.session_dates[:-1])
    args = (broken, later) if side == "prior" else (prior, broken)
    with pytest.raises(PairedBaselineError, match="exact frozen 400-session"):
        recompute_paired_baselines(*args, policy, contract)


@pytest.mark.parametrize("field", ["prices", "volumes"])
def test_missing_core_instrument_or_field_abstains(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
    field: str,
) -> None:
    policy, contract, prior, later = paired_inputs
    if field == "prices":
        prices = dict(later.prices)
        del prices["XLK"]
        broken = replace(later, prices=prices)
    else:
        volumes = dict(later.volumes)
        del volumes["XLK"]
        broken = replace(later, volumes=volumes)
    with pytest.raises(PairedBaselineError, match="core-19 field coverage"):
        recompute_paired_baselines(prior, broken, policy, contract)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), 0.0])
def test_invalid_adjusted_close_abstains(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
    bad: float,
) -> None:
    policy, contract, prior, later = paired_inputs
    prices = dict(later.prices)
    prices["XLK"] = (bad, *prices["XLK"][1:])
    with pytest.raises(PairedBaselineError, match="invalid adjusted close"):
        recompute_paired_baselines(prior, replace(later, prices=prices), policy, contract)


def test_invalid_volume_naive_time_and_manifest_availability_mismatch_abstain(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior, later = paired_inputs
    volumes = dict(later.volumes)
    volumes["XLK"] = (-1.0, *volumes["XLK"][1:])
    with pytest.raises(PairedBaselineError, match="invalid volume"):
        recompute_paired_baselines(prior, replace(later, volumes=volumes), policy, contract)
    with pytest.raises(PairedBaselineError, match="naive availability"):
        recompute_paired_baselines(
            prior,
            replace(later, max_availability_time=datetime(2026, 9, 2, 12)),
            policy,
            contract,
        )
    with pytest.raises(PairedBaselineError, match="does not reconcile"):
        recompute_paired_baselines(
            prior,
            replace(later, max_availability_time=LATER_AVAILABLE + timedelta(minutes=1)),
            policy,
            contract,
        )


def test_extension_session_is_truncated_and_cannot_change_structural_result(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior, later = paired_inputs
    extended_dates = (*later.session_dates, date(2026, 8, 31))
    prices = {symbol: (*series, series[-1] * 100.0) for symbol, series in later.prices.items()}
    volumes = {symbol: (*series, series[-1] * 100.0) for symbol, series in later.volumes.items()}
    extended = replace(later, session_dates=extended_dates, prices=prices, volumes=volumes)
    result = recompute_paired_baselines(prior, extended, policy, contract)
    assert result.common_session_count == 400
    assert result.structural_changes == ()


def test_missing_critical_coverage_on_both_sides_never_looks_stable(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior, later = paired_inputs
    prior_prices = dict(prior.prices)
    later_prices = dict(later.prices)
    del prior_prices["XLK"]
    del later_prices["XLK"]
    with pytest.raises(PairedBaselineError, match="core-19 field coverage"):
        recompute_paired_baselines(
            replace(prior, prices=prior_prices),
            replace(later, prices=later_prices),
            policy,
            contract,
        )

    with pytest.raises(PairedBaselineError, match="exact frozen 400-session"):
        recompute_paired_baselines(
            replace(prior, session_dates=prior.session_dates[:-1]),
            replace(later, session_dates=later.session_dates[:-1]),
            policy,
            contract,
        )

    prior_volumes = dict(prior.volumes)
    later_volumes = dict(later.volumes)
    prior_volumes["SPY"] = prior_volumes["SPY"][:-1]
    later_volumes["SPY"] = later_volumes["SPY"][:-1]
    with pytest.raises(PairedBaselineError, match="aligned to every comparison session"):
        recompute_paired_baselines(
            replace(prior, volumes=prior_volumes),
            replace(later, volumes=later_volumes),
            policy,
            contract,
        )


def test_lineage_hash_availability_and_policy_drift_fail_closed(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior, later = paired_inputs
    with pytest.raises(PairedBaselineError, match="lineage"):
        recompute_paired_baselines(
            prior, replace(later, silver_snapshot_id="silver-wrong"), policy, contract
        )
    same_partition = later.silver_manifest.partitions[0].model_copy(
        update={
            "min_availability_time": prior.max_availability_time,
            "max_availability_time": prior.max_availability_time,
        }
    )
    same_time_manifest = later.silver_manifest.model_copy(
        update={
            "partitions": (same_partition,),
            "decision_eligible_at": prior.silver_manifest.decision_eligible_at,
        }
    )
    same_time_sha = (
        hashlib.sha256(canonical_silver_manifest_bytes(same_time_manifest)).hexdigest().upper()
    )
    same_time_lineage = contract.later_snapshot.model_copy(
        update={"silver_snapshot_manifest_sha256": same_time_sha}
    )
    _, policy_sha256 = load_phase4_policy(AUTHORIZED_ROOT)
    same_time_contract = build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=contract.prior_snapshot,
        later_snapshot=same_time_lineage,
        comparison_window=WINDOW,
        implementation_identity="synthetic-implementation",
        configuration_fingerprint="synthetic-configuration",
        dependency_lock_sha256="C" * 64,
    )
    with pytest.raises(PairedBaselineError, match="after the prior"):
        recompute_paired_baselines(
            prior,
            replace(
                later,
                silver_manifest=same_time_manifest,
                silver_manifest_sha256=same_time_sha,
                max_availability_time=prior.max_availability_time,
            ),
            policy,
            same_time_contract,
        )
    drifted = policy.model_copy(update={"invalidation": (*policy.invalidation, "synthetic drift")})
    with pytest.raises(RevisionContractError, match="parameters drift"):
        recompute_paired_baselines(prior, later, drifted, contract)


def test_decision_eligibility_reconciles_to_manifested_availability(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior, later = paired_inputs
    early = later.silver_manifest.model_copy(
        update={"decision_eligible_at": later.max_availability_time - timedelta(hours=1)}
    )
    early_sha = hashlib.sha256(canonical_silver_manifest_bytes(early)).hexdigest().upper()
    early_lineage = contract.later_snapshot.model_copy(
        update={"silver_snapshot_manifest_sha256": early_sha}
    )
    _, policy_sha256 = load_phase4_policy(AUTHORIZED_ROOT)
    early_contract = build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=contract.prior_snapshot,
        later_snapshot=early_lineage,
        comparison_window=WINDOW,
        implementation_identity="synthetic-implementation",
        configuration_fingerprint="synthetic-configuration",
        dependency_lock_sha256="C" * 64,
    )
    with pytest.raises(PairedBaselineError, match="decision eligibility precedes"):
        recompute_paired_baselines(
            prior,
            replace(later, silver_manifest=early, silver_manifest_sha256=early_sha),
            policy,
            early_contract,
        )


def test_future_session_change_cannot_rewrite_an_earlier_computation(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior, later = paired_inputs
    prices = dict(later.prices)
    prices["XLK"] = (*prices["XLK"][:-1], prices["XLK"][-1] * 1.25)
    result = recompute_paired_baselines(prior, replace(later, prices=prices), policy, contract)

    def before_as_of(rows: list[dict[str, object]]) -> list[dict[str, object]]:
        return [row for row in rows if row.get("session_date") != WINDOW.last_session]

    assert before_as_of(result.prior.measures) == before_as_of(result.later.measures)
    assert before_as_of(result.prior.ranks) == before_as_of(result.later.ranks)
    assert before_as_of(result.prior.states) == before_as_of(result.later.states)
    assert result.structural_changes


AS_OF = FROZEN_SESSIONS[-1]


def _revision_evidence(
    inputs: GoldInputs,
    snapshot: SnapshotLineage,
    policy: Phase4Policy,
    *,
    label: str,
) -> ReconciledRevisionValues:
    values: list[RevisionValue] = []
    universe_version_id = inputs.silver_manifest.universe_version_id
    field_specs = (
        ("price.open", "RAW", "currency_per_share", "USD", inputs.prices),
        ("price.high", "RAW", "currency_per_share", "USD", inputs.prices),
        ("price.low", "RAW", "currency_per_share", "USD", inputs.prices),
        ("price.close", "RAW", "currency_per_share", "USD", inputs.prices),
        (
            policy.inputs.price_field,
            policy.inputs.price_basis,
            "currency_per_share",
            "USD",
            inputs.prices,
        ),
        (policy.inputs.volume_field, None, "shares", None, inputs.volumes),
    )
    for symbol in policy.all_symbols:
        instrument_version_id = f"{symbol}:{universe_version_id}"
        for session_index, session_date in enumerate(inputs.session_dates):
            for field_name, price_basis, unit, currency, series in field_specs:
                suffix = f"{label}-{symbol}-{session_index}-{field_name}"
                values.append(
                    RevisionValue.create(
                        key=CanonicalComparisonKey(
                            instrument_version_id=instrument_version_id,
                            session_date=session_date,
                            field_name=field_name,
                            price_basis=price_basis,
                            unit=unit,
                            currency=currency,
                        ),
                        value=Decimal(str(series[symbol][session_index])),
                        snapshot=snapshot,
                        observation_id=f"observation-{suffix}",
                        revision_id=f"revision-{suffix}",
                        source_record_id=f"record-{suffix}",
                        source_manifest_id=inputs.silver_manifest.source_manifest_ids[0],
                        raw_partition_sha256=("A" if label == "prior" else "B") * 64,
                        retrieval_time=inputs.max_availability_time,
                    )
                )
    return ReconciledRevisionValues(
        snapshot=snapshot,
        silver_partition_sha256=inputs.silver_manifest.partitions[0].sha256,
        values=tuple(sorted(values, key=lambda value: value.key.sort_key)),
        capital_gains_evidence_count=0,
        instrument_symbols=CORE_UNIVERSE_SYMBOLS,
        session_dates=inputs.session_dates,
        source_manifest_ids=inputs.silver_manifest.source_manifest_ids,
        sparse_presence_verified=True,
    )


@pytest.fixture(scope="module")
def prior_revision_binding(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> tuple[Phase4Policy, Phase4RevisionComparisonContract, GoldInputs, ReconciledRevisionValues]:
    policy, contract, prior_inputs, _later_inputs = paired_inputs
    return (
        policy,
        contract,
        prior_inputs,
        _revision_evidence(
            prior_inputs,
            contract.prior_snapshot,
            policy,
            label="prior-binding",
        ),
    )


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("contract_snapshot", "frozen contract snapshot"),
        ("foreign_value_snapshot", "foreign snapshot lineage"),
        ("partition_count", "exactly one silver partition"),
        ("partition_identity", "different silver partition"),
        ("instrument_order", "ordered core-19 universe"),
        ("session_metadata", "session metadata"),
        ("source_metadata", "source manifests"),
        ("sparse_presence", "sparse-event presence"),
        ("unknown_field", "unknown field"),
        ("foreign_session", "foreign session"),
        ("duplicate_identity", "duplicates a required paired input"),
        ("field_semantics", "invalid paired input semantics"),
        ("foreign_source", "foreign source manifest"),
        ("retrieval_window", "outside silver availability"),
        ("missing_series", "lacks a required"),
    ),
)
def test_revision_value_binder_rejects_corrupted_upstream_evidence(
    prior_revision_binding: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        ReconciledRevisionValues,
    ],
    case: str,
    message: str,
) -> None:
    policy, contract, original_inputs, original_evidence = prior_revision_binding
    inputs = original_inputs
    evidence = copy.copy(original_evidence)
    first = evidence.values[0]
    if case == "contract_snapshot":
        object.__setattr__(evidence, "snapshot", contract.later_snapshot)
    elif case == "foreign_value_snapshot":
        changed = first.model_copy(update={"snapshot": contract.later_snapshot})
        object.__setattr__(evidence, "values", (changed, *evidence.values[1:]))
    elif case == "partition_count":
        partition = inputs.silver_manifest.partitions[0]
        second = partition.model_copy(
            update={
                "path": "data/silver/foreign/observations.parquet",
                "sha256": "E" * 64,
            }
        )
        inputs = replace(
            inputs,
            silver_manifest=inputs.silver_manifest.model_copy(
                update={"partitions": (partition, second)}
            ),
        )
    elif case == "partition_identity":
        object.__setattr__(evidence, "silver_partition_sha256", "E" * 64)
    elif case == "instrument_order":
        object.__setattr__(evidence, "instrument_symbols", tuple(reversed(CORE_UNIVERSE_SYMBOLS)))
    elif case == "session_metadata":
        object.__setattr__(evidence, "session_dates", evidence.session_dates[:-1])
    elif case == "source_metadata":
        object.__setattr__(evidence, "source_manifest_ids", ("source-foreign",))
    elif case == "sparse_presence":
        object.__setattr__(evidence, "sparse_presence_verified", False)
    elif case in {"unknown_field", "foreign_session", "field_semantics"}:
        key_updates: dict[str, object]
        if case == "unknown_field":
            key_updates = {"field_name": "unknown.field"}
        elif case == "foreign_session":
            key_updates = {"session_date": date(2020, 1, 1)}
        else:
            key_updates = {"unit": "ratio"}
        changed = first.model_copy(update={"key": first.key.model_copy(update=key_updates)})
        object.__setattr__(evidence, "values", (changed, *evidence.values[1:]))
    elif case == "duplicate_identity":
        object.__setattr__(evidence, "values", (first, first, *evidence.values[1:]))
    elif case == "foreign_source":
        changed = first.model_copy(update={"source_manifest_id": "source-foreign"})
        object.__setattr__(evidence, "values", (changed, *evidence.values[1:]))
    elif case == "retrieval_window":
        changed = first.model_copy(
            update={"retrieval_time": inputs.max_availability_time - timedelta(days=1)}
        )
        object.__setattr__(evidence, "values", (changed, *evidence.values[1:]))
    else:
        assert case == "missing_series"
        inputs = replace(
            inputs,
            prices={
                symbol: series
                for symbol, series in inputs.prices.items()
                if symbol != CORE_UNIVERSE_SYMBOLS[0]
            },
        )

    with pytest.raises(PairedBaselineError, match=message):
        paired_module._validate_revision_value_input_binding(
            inputs,
            evidence,
            policy,
            contract.prior_snapshot,
            label="prior",
        )


def test_revision_value_binder_rejects_policy_and_registry_semantic_drift(
    prior_revision_binding: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        ReconciledRevisionValues,
    ],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    policy, contract, inputs, evidence = prior_revision_binding
    changed_policy = policy.model_copy(
        update={"inputs": policy.inputs.model_copy(update={"price_field": "price.close"})}
    )
    with pytest.raises(PairedBaselineError, match="does not recognize"):
        paired_module._validate_revision_value_input_binding(
            inputs,
            evidence,
            changed_policy,
            contract.prior_snapshot,
            label="prior",
        )

    semantics = canonical_revision_field_semantics()
    monkeypatch.setattr(
        paired_module,
        "canonical_revision_field_semantics",
        lambda: {
            field: (basis, unit, currency, False)
            for field, (basis, unit, currency, _required) in semantics.items()
        },
    )
    with pytest.raises(PairedBaselineError, match="registry is inconsistent"):
        paired_module._validate_revision_value_input_binding(
            inputs,
            evidence,
            policy,
            contract.prior_snapshot,
            label="prior",
        )


def _with_raw_only_reported_zero(
    evidence: ReconciledRevisionValues,
    inputs: GoldInputs,
    *,
    session_date: date,
    label: str,
) -> ReconciledRevisionValues:
    value = RevisionValue.create(
        key=CanonicalComparisonKey(
            instrument_version_id=(f"XLK:{inputs.silver_manifest.universe_version_id}"),
            session_date=session_date,
            field_name="distribution.cash_per_share",
            price_basis=None,
            unit="currency_per_share",
            currency="USD",
        ),
        value="0",
        snapshot=evidence.snapshot,
        silver_identity_state=SilverIdentityState.RAW_ONLY_REPORTED_ZERO,
        observation_id=None,
        revision_id=None,
        source_record_id=f"record-{label}-raw-only-zero",
        source_manifest_id=inputs.silver_manifest.source_manifest_ids[0],
        raw_partition_sha256=("A" if label == "prior" else "B") * 64,
        retrieval_time=inputs.max_availability_time,
        comparison_eligible=False,
        ineligibility_reason="RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION",
    )
    return replace(
        evidence,
        values=tuple(sorted((*evidence.values, value), key=lambda item: item.key.sort_key)),
    )


def _simple_tables() -> BaselineTables:
    ranks: list[dict[str, object]] = []
    states: list[dict[str, object]] = []
    measures: list[dict[str, object]] = []
    sectors = CORE_UNIVERSE_SYMBOLS[:11]
    for session_index, session_date in enumerate(FROZEN_SESSIONS):
        for rank, symbol in enumerate(sectors, start=1):
            ranks.append({"session_date": session_date, "symbol": symbol, "rank": rank})
            states.append(
                {
                    "session_index": session_index,
                    "session_date": session_date,
                    "symbol": symbol,
                    "rank": rank,
                    "composite": float(rank),
                    "entry_condition": rank <= 3,
                    "exit_condition": rank >= 6,
                    "underlying_state": "NEUTRAL",
                    "reported_state": "NEUTRAL",
                    "run_length": 0,
                    "first_observed_session_date": None,
                    "confirmed_session_date": None,
                }
            )
        for symbol in CORE_UNIVERSE_SYMBOLS:
            measures.append(
                {
                    "session_date": session_date,
                    "symbol": symbol,
                    "measure": "volume.participation_confirms",
                    "lookback": 20,
                    "status": "OK",
                    "value": 0.0,
                }
            )
            if session_date == AS_OF:
                measures.append(
                    {
                        "session_date": session_date,
                        "symbol": symbol,
                        "measure": "volume.participation",
                        "lookback": 20,
                        "status": "OK",
                        "value": 1.0,
                    }
                )
    for symbol in CORE_UNIVERSE_SYMBOLS:
        for lookback in (20, 60, 120):
            measures.append(
                {
                    "session_date": AS_OF,
                    "symbol": symbol,
                    "measure": "return.log",
                    "lookback": lookback,
                    "status": "OK",
                    "value": 0.01,
                }
            )
    for symbol in sectors:
        for lookback in (20, 60, 120):
            measures.append(
                {
                    "session_date": AS_OF,
                    "symbol": symbol,
                    "measure": "relative_strength.log",
                    "lookback": lookback,
                    "status": "OK",
                    "value": 0.005,
                }
            )
    return BaselineTables(
        measures=measures,
        ranks=ranks,
        states=states,
        episodes=[],
        handoffs=[],
        evaluable_session_count=280,
        first_evaluable_session_index=120,
    )


def _row(rows: list[dict[str, object]], symbol: str) -> dict[str, object]:
    return next(row for row in rows if row["symbol"] == symbol and row["session_date"] == AS_OF)


def test_rank_threshold_state_leader_and_report_classification_are_structural() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = copy.deepcopy(prior)

    _row(later.ranks, "XLI")["rank"] = 4
    _row(later.ranks, "XLE")["rank"] = 3
    _row(later.states, "XLI")["rank"] = 4
    _row(later.states, "XLE")["rank"] = 3
    xlk = _row(later.states, "XLK")
    xlk["underlying_state"] = "LEADING"
    xlk["reported_state"] = "LEADING"
    xlf = _row(later.states, "XLF")
    xlf["run_length"] = 1
    xlf["entry_condition"] = False
    _row(later.measures, "XLF")["value"] = 1.0

    kinds = {change.kind for change in derive_structural_changes(prior, later, policy)}
    assert {
        StructuralChangeKind.SECTOR_RANK,
        StructuralChangeKind.THRESHOLD_RESULT,
        StructuralChangeKind.LEADERSHIP_STATE,
        StructuralChangeKind.AS_OF_LEADER_SET,
        StructuralChangeKind.REPORT_CLASSIFICATION,
    } <= kinds


def _episode() -> dict[str, object]:
    return {
        "episode_id": "ep-one",
        "symbol": "XLK",
        "first_observed_session_date": "2026-08-20",
        "confirmed_session_date": "2026-08-24",
        "end_session_date": "2026-08-28",
        "duration_sessions": 5,
        "termination_reason": "OPEN_AT_CUTOFF",
        "states": [{"session_date": "2026-08-28", "reported_state": "LEADING"}],
        "mean_volume_participation": 1.0,
        "sector_log_return": 0.01,
        "benchmark_relative_log_return": 0.005,
    }


def test_bound_comparison_cannot_omit_a_sub_tolerance_rank_change(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior_inputs, later_inputs = paired_inputs
    later_prices = dict(later_inputs.prices)
    revised_xlf = list(later_prices["XLF"])
    revised_xlf[-1] *= 1.009
    later_prices["XLF"] = tuple(revised_xlf)
    revised_later_inputs = replace(later_inputs, prices=later_prices)
    prior_evidence = _revision_evidence(
        prior_inputs, contract.prior_snapshot, policy, label="prior"
    )
    later_evidence = _revision_evidence(
        revised_later_inputs, contract.later_snapshot, policy, label="later"
    )

    with pytest.raises(TypeError, match="structural_changes"):
        compare_revision_values(  # type: ignore[call-arg]
            prior_evidence.values,
            later_evidence.values,
            prior_snapshot=contract.prior_snapshot,
            later_snapshot=contract.later_snapshot,
            comparison_window=contract.comparison_window,
        )

    bound = compare_paired_revision_values(
        prior_inputs,
        revised_later_inputs,
        prior_evidence,
        later_evidence,
        policy,
        contract,
    )

    assert bound.result.structural_changes == bound.paired.structural_changes
    assert any(
        change.kind is StructuralChangeKind.SECTOR_RANK
        for change in bound.paired.structural_changes
    )
    assert bound.result.result_state is RevisionResultState.REVISION_SENSITIVE


def test_bound_comparison_retains_common_raw_only_zero_as_typed_partial(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior_inputs, later_inputs = paired_inputs
    prior_evidence = _with_raw_only_reported_zero(
        _revision_evidence(prior_inputs, contract.prior_snapshot, policy, label="prior"),
        prior_inputs,
        session_date=WINDOW.last_session,
        label="prior",
    )
    later_evidence = _revision_evidence(
        later_inputs,
        contract.later_snapshot,
        policy,
        label="later",
    )

    bound = compare_paired_revision_values(
        prior_inputs,
        later_inputs,
        prior_evidence,
        later_evidence,
        policy,
        contract,
    )

    record = next(
        item
        for item in bound.result.records
        if item.key.instrument_version_id == "XLK:mrie.core19.v1"
        and item.key.session_date == WINDOW.last_session
        and item.key.field_name == "distribution.cash_per_share"
    )
    assert record.status is ComparisonStatus.NOT_COMPARABLE
    assert record.not_comparable_reasons == (NotComparableReason.PRIOR_INELIGIBLE,)
    assert record.prior.presence is SidePresence.PRESENT
    assert record.prior.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
    assert record.prior.canonical_decimal == "0"
    assert record.later.presence is SidePresence.ABSENT
    assert bound.result.partial_input_fields == ("distribution.cash_per_share",)


def test_bound_comparison_retains_extension_raw_only_zero_as_new_observation(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior_inputs, later_inputs = paired_inputs
    extension_session = date(2026, 8, 31)
    extended_later = replace(
        later_inputs,
        session_dates=(*later_inputs.session_dates, extension_session),
        prices={
            symbol: (*series, series[-1] + 0.01) for symbol, series in later_inputs.prices.items()
        },
        volumes={
            symbol: (*series, series[-1] + 1.0) for symbol, series in later_inputs.volumes.items()
        },
    )
    prior_evidence = _revision_evidence(
        prior_inputs,
        contract.prior_snapshot,
        policy,
        label="prior",
    )
    later_evidence = _with_raw_only_reported_zero(
        _revision_evidence(
            extended_later,
            contract.later_snapshot,
            policy,
            label="later",
        ),
        extended_later,
        session_date=extension_session,
        label="later",
    )

    bound = compare_paired_revision_values(
        prior_inputs,
        extended_later,
        prior_evidence,
        later_evidence,
        policy,
        contract,
    )

    extension = next(
        item
        for item in bound.result.extensions
        if item.key.instrument_version_id == "XLK:mrie.core19.v1"
        and item.key.session_date == extension_session
        and item.key.field_name == "distribution.cash_per_share"
    )
    assert extension.status == "NEW_SESSION_OBSERVATION"
    assert extension.later.presence is SidePresence.PRESENT
    assert extension.later.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
    assert extension.later.canonical_decimal == "0"
    assert extension.later.comparison_eligible is False
    assert bound.result.partial_input_fields == ()


def test_bound_comparison_still_rejects_every_other_ineligible_sparse_value(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior_inputs, later_inputs = paired_inputs
    prior_evidence = _revision_evidence(
        prior_inputs,
        contract.prior_snapshot,
        policy,
        label="prior",
    )
    later_evidence = _revision_evidence(
        later_inputs,
        contract.later_snapshot,
        policy,
        label="later",
    )
    unsupported = RevisionValue.create(
        key=CanonicalComparisonKey(
            instrument_version_id="XLK:mrie.core19.v1",
            session_date=WINDOW.last_session,
            field_name="distribution.cash_per_share",
            price_basis=None,
            unit="currency_per_share",
            currency="USD",
        ),
        value="0",
        snapshot=contract.prior_snapshot,
        observation_id="observation-unsupported-ineligible",
        revision_id="revision-unsupported-ineligible",
        source_record_id="record-unsupported-ineligible",
        source_manifest_id=prior_inputs.silver_manifest.source_manifest_ids[0],
        raw_partition_sha256="A" * 64,
        retrieval_time=prior_inputs.max_availability_time,
        comparison_eligible=False,
        ineligibility_reason="UNSUPPORTED_SYNTHETIC_INELIGIBILITY",
    )
    contaminated = replace(
        prior_evidence,
        values=tuple(
            sorted((*prior_evidence.values, unsupported), key=lambda item: item.key.sort_key)
        ),
    )

    with pytest.raises(PairedBaselineError, match="invalid paired input semantics"):
        compare_paired_revision_values(
            prior_inputs,
            later_inputs,
            contaminated,
            later_evidence,
            policy,
            contract,
        )


def test_bound_comparison_rejects_foreign_revision_companions(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior_inputs, later_inputs = paired_inputs
    prior_evidence = _revision_evidence(
        prior_inputs, contract.prior_snapshot, policy, label="prior"
    )
    later_evidence = _revision_evidence(
        later_inputs, contract.later_snapshot, policy, label="later"
    )
    later_prices = dict(later_inputs.prices)
    revised_xlf = list(later_prices["XLF"])
    revised_xlf[-1] *= 1.009
    later_prices["XLF"] = tuple(revised_xlf)
    unbound_later_inputs = replace(later_inputs, prices=later_prices)

    with pytest.raises(PairedBaselineError, match="not bound"):
        compare_paired_revision_values(
            prior_inputs,
            unbound_later_inputs,
            prior_evidence,
            later_evidence,
            policy,
            contract,
        )


def test_bound_comparison_requires_exact_core19_window_and_all_mandatory_fields(
    paired_inputs: tuple[
        Phase4Policy,
        Phase4RevisionComparisonContract,
        GoldInputs,
        GoldInputs,
    ],
) -> None:
    policy, contract, prior_inputs, later_inputs = paired_inputs
    prior_evidence = _revision_evidence(
        prior_inputs, contract.prior_snapshot, policy, label="prior"
    )
    later_evidence = _revision_evidence(
        later_inputs, contract.later_snapshot, policy, label="later"
    )

    omitted_open = next(
        value for value in prior_evidence.values if value.key.field_name == "price.open"
    )
    incomplete = replace(
        prior_evidence,
        values=tuple(value for value in prior_evidence.values if value != omitted_open),
    )
    with pytest.raises(PairedBaselineError, match="complete canonical core-19/session"):
        compare_paired_revision_values(
            prior_inputs,
            later_inputs,
            incomplete,
            later_evidence,
            policy,
            contract,
        )

    foreign = RevisionValue.create(
        key=CanonicalComparisonKey(
            instrument_version_id="FOREIGN:mrie.core19.v1",
            session_date=prior_inputs.session_dates[0],
            field_name="price.open",
            price_basis="RAW",
            unit="currency_per_share",
            currency="USD",
        ),
        value="100",
        snapshot=contract.prior_snapshot,
        observation_id="observation-foreign",
        revision_id="revision-foreign",
        source_record_id="record-foreign",
        source_manifest_id=prior_inputs.silver_manifest.source_manifest_ids[0],
        raw_partition_sha256="A" * 64,
        retrieval_time=prior_inputs.max_availability_time,
    )
    contaminated = replace(
        prior_evidence,
        values=tuple(
            sorted((*prior_evidence.values, foreign), key=lambda value: value.key.sort_key)
        ),
    )
    with pytest.raises(PairedBaselineError, match="foreign instrument"):
        compare_paired_revision_values(
            prior_inputs,
            later_inputs,
            contaminated,
            later_evidence,
            policy,
            contract,
        )


def test_report_display_values_are_preserved_without_structural_override() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = copy.deepcopy(prior)

    prior_composite = _row(prior.states, "XLK")["composite"]
    assert type(prior_composite) is float
    _row(later.states, "XLK")["composite"] = math.nextafter(prior_composite, math.inf)
    volume = next(
        row
        for row in later.measures
        if row["session_date"] == AS_OF
        and row["symbol"] == "QQQ"
        and row["measure"] == "volume.participation"
    )
    volume_value = volume["value"]
    assert type(volume_value) is float
    volume["value"] = math.nextafter(volume_value, math.inf)
    prior.episodes.append(_episode())
    later_episode = _episode()
    later_episode["mean_volume_participation"] = math.nextafter(1.0, math.inf)
    later.episodes.append(later_episode)

    changes = derive_structural_changes(prior, later, policy)
    report_values = [
        change for change in changes if change.kind is StructuralChangeKind.REPORT_VALUE
    ]

    assert len(report_values) == 3
    assert all("float64" in str(change.later_value) for change in report_values)
    assert StructuralChangeKind.REPORT_VALUE not in STRUCTURAL_OVERRIDE_KINDS


def test_episode_returns_are_exactly_reported_but_not_structural_overrides() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = copy.deepcopy(prior)
    prior.episodes.append(_episode())
    later_episode = _episode()
    later_episode["sector_log_return"] = math.nextafter(0.01, math.inf)
    later_episode["benchmark_relative_log_return"] = math.nextafter(0.005, math.inf)
    later.episodes.append(later_episode)

    changes = derive_structural_changes(prior, later, policy)
    assert {change.kind for change in changes} == {
        StructuralChangeKind.ABSOLUTE_RETURN,
        StructuralChangeKind.SPY_RELATIVE_RETURN,
    }
    assert all("float64" in str(change.later_value) for change in changes)


def test_as_of_reported_returns_retain_machine_exact_changes() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = copy.deepcopy(prior)
    absolute = next(
        row
        for row in later.measures
        if row.get("session_date") == AS_OF
        and row.get("symbol") == "QQQ"
        and row.get("measure") == "return.log"
        and row.get("lookback") == 20
    )
    relative = next(
        row
        for row in later.measures
        if row.get("session_date") == AS_OF
        and row.get("symbol") == "XLK"
        and row.get("measure") == "relative_strength.log"
        and row.get("lookback") == 20
    )
    absolute_value = absolute["value"]
    relative_value = relative["value"]
    assert type(absolute_value) is float
    assert type(relative_value) is float
    absolute["value"] = math.nextafter(absolute_value, math.inf)
    relative["value"] = math.nextafter(relative_value, math.inf)
    changes = derive_structural_changes(prior, later, policy)
    assert {change.kind for change in changes} == {
        StructuralChangeKind.ABSOLUTE_RETURN,
        StructuralChangeKind.SPY_RELATIVE_RETURN,
    }
    assert all("float64" in str(change.later_value) for change in changes)


def test_episode_entry_exit_duration_and_handoff_changes_are_preserved() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = copy.deepcopy(prior)
    prior.episodes.append(_episode())
    later_episode = _episode()
    later_episode["first_observed_session_date"] = "2026-08-19"
    later_episode["end_session_date"] = "2026-08-27"
    later_episode["duration_sessions"] = 4
    later.episodes.append(later_episode)
    later.handoffs.append(
        {
            "predecessor_episode_id": "ep-old",
            "successor_episode_id": "ep-one",
            "predecessor_symbol": "XLF",
            "successor_symbol": "XLK",
            "overlap_sessions": 0,
            "lag_sessions": 1,
            "predecessor_reference": "EXIT_CONFIRMED",
            "reference_gap_sessions": 1,
        }
    )

    kinds = {change.kind for change in derive_structural_changes(prior, later, policy)}
    assert {
        StructuralChangeKind.ENTRY_DATE,
        StructuralChangeKind.EXIT_DATE,
        StructuralChangeKind.DURATION,
        StructuralChangeKind.HANDOFF,
    } <= kinds


def test_structural_identities_are_independent_of_row_order() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = copy.deepcopy(prior)
    _row(later.ranks, "XLK")["rank"] = 2
    _row(later.ranks, "XLF")["rank"] = 1
    forward = derive_structural_changes(prior, later, policy)
    reversed_prior = replace(
        prior,
        ranks=list(reversed(prior.ranks)),
        states=list(reversed(prior.states)),
        measures=list(reversed(prior.measures)),
    )
    reversed_later = replace(
        later,
        ranks=list(reversed(later.ranks)),
        states=list(reversed(later.states)),
        measures=list(reversed(later.measures)),
    )
    assert derive_structural_changes(reversed_prior, reversed_later, policy) == forward


def test_missing_common_window_output_and_nonfinite_output_fail_closed() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = copy.deepcopy(prior)
    later.ranks.pop()
    with pytest.raises(PairedBaselineError, match="incomplete"):
        derive_structural_changes(prior, later, policy)

    with pytest.raises(PairedBaselineError, match="non-finite"):
        canonical_output_value(float("nan"))


def test_defensive_output_validation_rejects_malformed_and_incomplete_tables() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    base = _simple_tables()

    missing_key = copy.deepcopy(base)
    del missing_key.ranks[0]["symbol"]
    with pytest.raises(PairedBaselineError, match="lacks required key field"):
        derive_structural_changes(missing_key, base, policy)

    duplicate = copy.deepcopy(base)
    duplicate.ranks.append(copy.deepcopy(duplicate.ranks[0]))
    with pytest.raises(PairedBaselineError, match="duplicate deterministic key"):
        derive_structural_changes(duplicate, base, policy)

    bad_index = copy.deepcopy(base)
    bad_index.states[0]["session_index"] = 99
    with pytest.raises(PairedBaselineError, match="invalid session index"):
        derive_structural_changes(bad_index, base, policy)

    missing_threshold = copy.deepcopy(base)
    missing_threshold.measures.pop(0)
    with pytest.raises(PairedBaselineError, match="threshold output"):
        derive_structural_changes(missing_threshold, base, policy)

    bad_warmup = replace(base, first_evaluable_session_index=119)
    with pytest.raises(PairedBaselineError, match="warm-up"):
        derive_structural_changes(bad_warmup, base, policy)

    bad_evaluable = replace(base, evaluable_session_count=401)
    with pytest.raises(PairedBaselineError, match="evaluable-session"):
        derive_structural_changes(bad_evaluable, base, policy)

    missing_return = copy.deepcopy(base)
    missing_return.measures.pop()
    with pytest.raises(PairedBaselineError, match="reported as-of returns"):
        derive_structural_changes(missing_return, base, policy)


def test_missing_compared_output_fields_never_collapse_to_unchanged() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    base = _simple_tables()

    for one_sided in (False, True):
        prior = copy.deepcopy(base)
        later = copy.deepcopy(base)
        del prior.ranks[0]["rank"]
        if not one_sided:
            del later.ranks[0]["rank"]
        with pytest.raises(PairedBaselineError, match="required field"):
            derive_structural_changes(prior, later, policy)

    for collection, field in (
        ("states", "composite"),
        ("states", "reported_state"),
    ):
        prior = copy.deepcopy(base)
        later = copy.deepcopy(base)
        del getattr(prior, collection)[0][field]
        del getattr(later, collection)[0][field]
        with pytest.raises(PairedBaselineError, match="required field"):
            derive_structural_changes(prior, later, policy)

    prior = copy.deepcopy(base)
    later = copy.deepcopy(base)
    del prior.measures[0]["status"]
    del later.measures[0]["status"]
    with pytest.raises(PairedBaselineError, match="required field"):
        derive_structural_changes(prior, later, policy)

    prior = copy.deepcopy(base)
    later = copy.deepcopy(base)
    return_row = next(row for row in prior.measures if row.get("measure") == "return.log")
    matching_return = next(
        row
        for row in later.measures
        if all(
            row.get(key) == return_row.get(key)
            for key in ("session_date", "symbol", "measure", "lookback")
        )
    )
    del return_row["value"]
    del matching_return["value"]
    with pytest.raises(PairedBaselineError, match="required field"):
        derive_structural_changes(prior, later, policy)


def test_episode_and_handoff_evidence_refuses_missing_keys_and_preserves_add_remove() -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    base = _simple_tables()
    bad_episode = _episode()
    del bad_episode["episode_id"]
    base.episodes.append(bad_episode)
    with pytest.raises(PairedBaselineError, match="episode output lacks"):
        derive_structural_changes(base, _simple_tables(), policy)

    bad_handoff: dict[str, object] = {"predecessor_symbol": "XLK"}
    base = _simple_tables()
    base.handoffs.append(bad_handoff)
    with pytest.raises(PairedBaselineError, match="handoff output lacks"):
        derive_structural_changes(base, _simple_tables(), policy)

    prior = _simple_tables()
    later = _simple_tables()
    later.episodes.append(_episode())
    changes = derive_structural_changes(prior, later, policy)
    assert any(change.kind is StructuralChangeKind.EPISODE for change in changes)


def test_canonical_output_representation_is_type_explicit_and_machine_exact() -> None:
    assert canonical_output_value(1) != canonical_output_value(1.0)
    assert canonical_output_value(0.0) != canonical_output_value(-0.0)
    assert canonical_output_value(("XLK", "XLF")) == canonical_output_value(("XLK", "XLF"))
    nested = {
        "none": None,
        "bool": True,
        "date": AS_OF,
        "datetime": datetime(2026, 9, 7, tzinfo=UTC),
        "enum": StructuralChangeKind.SECTOR_RANK,
        "list": [1, 1.0],
    }
    rendered = canonical_output_value(nested)
    assert rendered is not None and all(
        marker in rendered for marker in ("null", "bool", "date", "datetime", "enum", "sequence")
    )
    with pytest.raises(PairedBaselineError, match="naive datetime"):
        canonical_output_value(datetime(2026, 9, 7))
    with pytest.raises(PairedBaselineError, match="unsupported canonical type"):
        canonical_output_value(object())


def test_calendar_cardinality_drift_fails_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    monkeypatch.setattr(paired_module, "xnys_sessions", lambda *_: ())
    with pytest.raises(PairedBaselineError, match="calendar"):
        paired_module._expected_policy_sessions(policy)


def test_bound_revision_comparison_rejects_structural_evidence_mismatch() -> None:
    prior_snapshot = SnapshotLineage(
        raw_snapshot_id="raw-bound-prior",
        raw_snapshot_manifest_sha256="A" * 64,
        silver_snapshot_id="silver-bound-prior",
        silver_snapshot_manifest_sha256="B" * 64,
    )
    later_snapshot = SnapshotLineage(
        raw_snapshot_id="raw-bound-later",
        raw_snapshot_manifest_sha256="C" * 64,
        silver_snapshot_id="silver-bound-later",
        silver_snapshot_manifest_sha256="D" * 64,
    )
    result = compare_revision_values(
        [],
        [],
        prior_snapshot=prior_snapshot,
        later_snapshot=later_snapshot,
        comparison_window=WINDOW,
        structural_changes=(),
    )
    structural = StructuralChange.create(
        kind=StructuralChangeKind.SECTOR_RANK,
        output_identity="rank.2026-08-28.XLK.rank",
        prior_value="1",
        later_value="2",
    )
    paired = paired_module.PairedBaselineComparison(
        schema_version=PAIRED_BASELINE_VERSION,
        contract_id="contract-bound-test",
        common_session_count=WINDOW.session_count,
        prior=_simple_tables(),
        later=_simple_tables(),
        structural_changes=(structural,),
    )

    with pytest.raises(PairedBaselineError, match="not bound"):
        paired_module.BoundRevisionComparison(paired=paired, result=result)


def test_row_comparison_requires_a_complete_pair_for_every_deterministic_key() -> None:
    with pytest.raises(PairedBaselineError, match="lacks a paired row"):
        paired_module._row_field_changes(
            prior_rows=({"session_date": AS_OF, "symbol": "XLK", "rank": 1},),
            later_rows=(),
            key_fields=("session_date", "symbol"),
            compared_fields=(("rank", StructuralChangeKind.SECTOR_RANK),),
            identity_prefix="rank",
        )


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("missing_state", "complete reported as-of state"),
        ("missing_composite", "reported as-of composite"),
        ("missing_volume", "complete reported as-of volume"),
        ("missing_volume_value", "reported as-of volume participation value"),
    ),
)
def test_reported_display_comparison_fails_closed_on_incomplete_rendered_values(
    case: str,
    message: str,
) -> None:
    policy, _ = load_phase4_policy(AUTHORIZED_ROOT)
    prior = _simple_tables()
    later = _simple_tables()
    if case == "missing_state":
        prior = replace(
            prior,
            states=[
                row
                for row in prior.states
                if not (row["session_date"] == AS_OF and row["symbol"] == "XLK")
            ],
        )
    elif case == "missing_composite":
        states = copy.deepcopy(prior.states)
        _row(states, "XLK").pop("composite")
        prior = replace(prior, states=states)
    elif case == "missing_volume":
        prior = replace(
            prior,
            measures=[
                row
                for row in prior.measures
                if not (
                    row["session_date"] == AS_OF
                    and row["symbol"] == "XLK"
                    and row["measure"] == "volume.participation"
                )
            ],
        )
    elif case == "missing_volume_value":
        measures = copy.deepcopy(prior.measures)
        target = next(
            row
            for row in measures
            if row["session_date"] == AS_OF
            and row["symbol"] == "XLK"
            and row["measure"] == "volume.participation"
        )
        target.pop("value")
        prior = replace(prior, measures=measures)
    else:
        raise AssertionError(case)

    with pytest.raises(PairedBaselineError, match=message):
        paired_module._reported_display_value_changes(prior, later, policy, AS_OF)
