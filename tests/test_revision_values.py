"""Adversarial exact-value companion tests for incremental revision evidence."""

from __future__ import annotations

import hashlib
import inspect
import json
from collections.abc import Callable
from dataclasses import dataclass, fields, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, localcontext
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pyarrow as pa  # type: ignore[import-untyped]
import pytest

import mrie.revision.contract as contract_module
import mrie.revision.values as values_module
import mrie.silver.manifests as silver_manifests_module
import mrie.silver.publish as silver_publish_module
from mrie.errors import SilverEvidenceError
from mrie.gold.policy import load_phase4_policy
from mrie.paths import AUTHORIZED_ROOT, safe_read_bytes
from mrie.revision.authority import (
    SYNTHETIC_AUTHORITY_PATH,
    RevisionAuthorityError,
    RevisionExecutionPermit,
    canonical_synthetic_authority_bytes,
    issue_synthetic_revision_permit,
)
from mrie.revision.contract import (
    build_revision_comparison_contract,
    revision_configuration_fingerprint,
    revision_dependency_lock_sha256,
)
from mrie.revision.models import ComparisonWindow, SilverIdentityState, SnapshotLineage
from mrie.revision.values import (
    REVISION_VALUE_BUNDLE_ROOT,
    ReconciledRevisionValues,
    RevisionValueEvidenceError,
    _raw_sparse_event_values,
    canonical_revision_value_bundle,
    load_reconciled_revision_values,
    parse_revision_value_bundle,
    publish_revision_value_bundle,
    reconcile_revision_values,
)
from mrie.silver.manifests import (
    SilverSnapshotManifest,
    canonical_silver_manifest_bytes,
    parse_silver_snapshot_manifest,
)
from mrie.silver.normalize import (
    observation_arrow_schema,
    read_observation_table,
    serialize_observation_table,
)
from mrie.silver.publish import build_silver_snapshot
from mrie.silver.reader import RawSnapshotEvidence, load_raw_snapshot
from tests.support import create_governed_root
from tests.test_silver import (
    RAW_SNAPSHOT_ID,
    SESSION_DATES,
    Clock,
    _bar_timestamp,
    chart_document,
    publish_synthetic_raw_snapshot,
    synthetic_settings,
)

BUNDLE_CREATED = datetime(2026, 9, 7, 12, 0, tzinfo=UTC)


@dataclass(frozen=True, slots=True)
class RevisionValueFixture:
    """One complete synthetic raw/silver pair and its exact bytes."""

    root: Path
    raw: RawSnapshotEvidence
    silver: SilverSnapshotManifest
    silver_manifest_payload: bytes
    silver_partition_payload: bytes


def _build_revision_fixture(
    root: Path,
    *,
    documents: dict[str, dict[str, object]] | None = None,
) -> RevisionValueFixture:
    root = create_governed_root(root)
    (root / "requirements.lock").write_bytes(b"synthetic lock\n")
    publish_synthetic_raw_snapshot(root, documents=documents)
    result = build_silver_snapshot(
        synthetic_settings(root),
        RAW_SNAPSHOT_ID,
        code_identity="synthetic-revision-values",
        clock=Clock(),
    )
    manifest_payload = result.snapshot_manifest_path.read_bytes()
    return RevisionValueFixture(
        root=root,
        raw=load_raw_snapshot(root, Path("data/raw/yahoo"), RAW_SNAPSHOT_ID),
        silver=parse_silver_snapshot_manifest(manifest_payload),
        silver_manifest_payload=manifest_payload,
        silver_partition_payload=result.partition_path.read_bytes(),
    )


@pytest.fixture
def revision_fixture(tmp_path: Path) -> RevisionValueFixture:
    return _build_revision_fixture(tmp_path / "project")


def _reconcile(fixture: RevisionValueFixture) -> ReconciledRevisionValues:
    return reconcile_revision_values(
        fixture.raw,
        silver_manifest_payload=fixture.silver_manifest_payload,
        silver_partition_payload=fixture.silver_partition_payload,
        raw_payloads_by_sha256={
            instrument.partition.sha256: (fixture.root / instrument.partition.path).read_bytes()
            for instrument in fixture.raw.instruments
        },
    )


def _raw_payloads(fixture: RevisionValueFixture) -> dict[str, bytes]:
    return {
        instrument.partition.sha256: (fixture.root / instrument.partition.path).read_bytes()
        for instrument in fixture.raw.instruments
    }


def _raw_with_replaced_payload(
    fixture: RevisionValueFixture,
    *,
    symbol: str,
    payload: bytes,
) -> tuple[RawSnapshotEvidence, dict[str, bytes]]:
    instrument = next(item for item in fixture.raw.instruments if item.symbol == symbol)
    digest = hashlib.sha256(payload).hexdigest().upper()
    partition = instrument.partition.model_copy(
        update={"sha256": digest, "byte_count": len(payload)}
    )
    replacement = replace(instrument, partition=partition)
    raw = replace(
        fixture.raw,
        instruments=tuple(
            replacement if item.symbol == symbol else item for item in fixture.raw.instruments
        ),
    )
    payloads = _raw_payloads(fixture)
    payloads.pop(instrument.partition.sha256)
    payloads[digest] = payload
    return raw, payloads


def _synthetic_permit(
    fixture: RevisionValueFixture,
) -> RevisionExecutionPermit:
    policy, policy_sha256 = load_phase4_policy(AUTHORIZED_ROOT)
    later = SnapshotLineage(
        raw_snapshot_id="raw-synthetic-counterpart",
        raw_snapshot_manifest_sha256="F" * 64,
        silver_snapshot_id="silver-synthetic-counterpart",
        silver_snapshot_manifest_sha256="E" * 64,
    )
    prior = SnapshotLineage(
        raw_snapshot_id=fixture.raw.snapshot_id,
        raw_snapshot_manifest_sha256=fixture.raw.manifest_sha256,
        silver_snapshot_id=fixture.silver.snapshot_id,
        silver_snapshot_manifest_sha256=hashlib.sha256(fixture.silver_manifest_payload)
        .hexdigest()
        .upper(),
    )
    contract = build_revision_comparison_contract(
        policy,
        policy_sha256,
        prior_snapshot=prior,
        later_snapshot=later,
        comparison_window=ComparisonWindow(
            first_session=date(2025, 1, 27),
            last_session=date(2026, 8, 28),
            session_count=400,
        ),
        implementation_identity="synthetic-source-only-runtime",
        configuration_fingerprint=revision_configuration_fingerprint(fixture.root),
        dependency_lock_sha256=revision_dependency_lock_sha256(fixture.root),
    )
    authority_path = fixture.root / SYNTHETIC_AUTHORITY_PATH
    authority_path.parent.mkdir(parents=True, exist_ok=True)
    authority_path.write_bytes(
        canonical_synthetic_authority_bytes(root=fixture.root, contract=contract)
    )
    return issue_synthetic_revision_permit(root=fixture.root, contract=contract)


def _tampered_silver_pair(
    fixture: RevisionValueFixture,
    *,
    row_index: int,
    field: str,
    value: object,
) -> tuple[bytes, bytes]:
    rows = read_observation_table(fixture.silver_partition_payload).to_pylist()
    rows[row_index][field] = value
    table = pa.Table.from_pylist(rows, schema=observation_arrow_schema())
    partition_payload = serialize_observation_table(table)
    partition = fixture.silver.partitions[0].model_copy(
        update={
            "sha256": hashlib.sha256(partition_payload).hexdigest().upper(),
            "byte_count": len(partition_payload),
            "record_count": table.num_rows,
        }
    )
    manifest = fixture.silver.model_copy(update={"partitions": (partition,)})
    return canonical_silver_manifest_bytes(manifest), partition_payload


def _silver_pair_for_partition_payload(
    fixture: RevisionValueFixture,
    partition_payload: bytes,
    *,
    record_count: int,
) -> tuple[bytes, bytes]:
    partition = fixture.silver.partitions[0].model_copy(
        update={
            "sha256": hashlib.sha256(partition_payload).hexdigest().upper(),
            "byte_count": len(partition_payload),
            "record_count": record_count,
        }
    )
    manifest = fixture.silver.model_copy(update={"partitions": (partition,)})
    return canonical_silver_manifest_bytes(manifest), partition_payload


def _unsafe_reconciled_copy(
    evidence: ReconciledRevisionValues,
    **changes: object,
) -> ReconciledRevisionValues:
    clone = object.__new__(ReconciledRevisionValues)
    for field in fields(evidence):
        object.__setattr__(clone, field.name, getattr(evidence, field.name))
    for name, value in changes.items():
        object.__setattr__(clone, name, value)
    return clone


def test_reconciles_verified_raw_decimals_to_every_silver_float(
    revision_fixture: RevisionValueFixture,
) -> None:
    evidence = _reconcile(revision_fixture)

    assert len(evidence.values) == 92
    assert evidence.silver_partition_sha256 == revision_fixture.silver.partitions[0].sha256
    assert evidence.snapshot.raw_snapshot_id == RAW_SNAPSHOT_ID
    assert evidence.snapshot.raw_snapshot_manifest_sha256 == revision_fixture.raw.manifest_sha256
    assert evidence.snapshot.silver_snapshot_id == revision_fixture.silver.snapshot_id
    assert (
        evidence.snapshot.silver_snapshot_manifest_sha256
        == hashlib.sha256(revision_fixture.silver_manifest_payload).hexdigest().upper()
    )

    exact = {
        (value.key.instrument_version_id, value.key.session_date, value.key.field_name): value
        for value in evidence.values
    }
    first_open = exact[("XLK:mrie.core19.v1", SESSION_DATES[0], "price.open")]
    first_volume = exact[("XLK:mrie.core19.v1", SESSION_DATES[0], "volume.shares")]
    assert first_open.canonical_decimal == "100"
    assert first_volume.canonical_decimal == "1000000"
    assert all(value.presence_semantics == "REPORTED_VALUE" for value in evidence.values)


def test_rejects_analytical_float_that_no_longer_matches_exact_raw(
    revision_fixture: RevisionValueFixture,
) -> None:
    manifest_payload, partition_payload = _tampered_silver_pair(
        revision_fixture,
        row_index=0,
        field="numeric_value",
        value=100.125,
    )

    with pytest.raises(
        RevisionValueEvidenceError,
        match="analytical value does not reconcile to the exact raw value",
    ):
        reconcile_revision_values(
            revision_fixture.raw,
            silver_manifest_payload=manifest_payload,
            silver_partition_payload=partition_payload,
        )


def test_rejects_silver_identity_that_no_longer_matches_exact_raw(
    revision_fixture: RevisionValueFixture,
) -> None:
    manifest_payload, partition_payload = _tampered_silver_pair(
        revision_fixture,
        row_index=0,
        field="revision_id",
        value="revision-foreign",
    )

    with pytest.raises(
        RevisionValueEvidenceError,
        match="revision_id does not reconcile to exact raw evidence",
    ):
        reconcile_revision_values(
            revision_fixture.raw,
            silver_manifest_payload=manifest_payload,
            silver_partition_payload=partition_payload,
        )


@pytest.mark.parametrize(
    ("field", "value"),
    (
        ("parent_snapshot_id", "snapshot-foreign"),
        ("parent_snapshot_manifest_sha256", "F" * 64),
    ),
)
def test_rejects_foreign_raw_parent_or_parent_hash(
    revision_fixture: RevisionValueFixture,
    field: str,
    value: str,
) -> None:
    foreign = revision_fixture.silver.model_copy(update={field: value})

    with pytest.raises(
        RevisionValueEvidenceError,
        match="Silver snapshot lineage does not match the raw parent",
    ):
        reconcile_revision_values(
            revision_fixture.raw,
            silver_manifest_payload=canonical_silver_manifest_bytes(foreign),
            silver_partition_payload=revision_fixture.silver_partition_payload,
        )


def test_rejects_silver_partition_hash_or_size_mismatch(
    revision_fixture: RevisionValueFixture,
) -> None:
    with pytest.raises(
        RevisionValueEvidenceError,
        match="Silver partition bytes do not match the manifest",
    ):
        reconcile_revision_values(
            revision_fixture.raw,
            silver_manifest_payload=revision_fixture.silver_manifest_payload,
            silver_partition_payload=revision_fixture.silver_partition_payload + b"tamper",
        )


def test_sparse_events_are_reported_only_when_present_and_never_zero_filled(
    revision_fixture: RevisionValueFixture,
) -> None:
    evidence = _reconcile(revision_fixture)
    sparse_values = tuple(
        value
        for value in evidence.values
        if value.key.field_name in {"distribution.cash_per_share", "corporate_action.split_factor"}
    )
    sparse = {
        (
            value.key.instrument_version_id,
            value.key.session_date,
            value.key.field_name,
            value.canonical_decimal,
        )
        for value in sparse_values
    }

    assert sparse == {
        (
            "XLK:mrie.core19.v1",
            SESSION_DATES[-1],
            "distribution.cash_per_share",
            "0.25",
        ),
        (
            "XLF:mrie.core19.v1",
            SESSION_DATES[1],
            "corporate_action.split_factor",
            "2",
        ),
    }
    assert len(sparse_values) == 2
    assert all(value.canonical_decimal != "0" for value in sparse_values)
    assert evidence.incomplete_fields == ()
    assert evidence.sparse_presence_verified is True


def test_multiple_same_session_sparse_events_reconcile_to_exact_aggregate(
    tmp_path: Path,
) -> None:
    document = chart_document("XLK", SESSION_DATES)
    stamp = _bar_timestamp(SESSION_DATES[-1])
    result = document["chart"]["result"][0]  # type: ignore[index]
    result["events"] = {
        "dividends": {
            str(stamp): {"amount": 0.25, "date": stamp},
            str(stamp + 60): {"amount": 0.125, "date": stamp + 60},
        },
        "capitalGains": {
            str(stamp): {"amount": 0.5, "date": stamp},
            str(stamp + 60): {"amount": 0.125, "date": stamp + 60},
        },
    }
    fixture = _build_revision_fixture(
        tmp_path / "multi-event-project",
        documents={"XLK": document},
    )

    evidence = _reconcile(fixture)
    dividends = tuple(
        value
        for value in evidence.values
        if value.key.instrument_version_id == "XLK:mrie.core19.v1"
        and value.key.session_date == SESSION_DATES[-1]
        and value.key.field_name == "distribution.cash_per_share"
    )
    assert len(dividends) == 1
    assert dividends[0].canonical_decimal == "0.375"
    xlk = next(item for item in fixture.raw.instruments if item.symbol == "XLK")
    exact_sparse = _raw_sparse_event_values(fixture.raw, _raw_payloads(fixture))
    assert exact_sparse[(xlk.partition.sha256, SESSION_DATES[-1], "capital_gains.raw")] == "0.625"
    assert evidence.capital_gains_evidence_count == 2


def test_high_magnitude_capital_gain_aggregation_is_context_independent(
    tmp_path: Path,
) -> None:
    document = chart_document("XLK", SESSION_DATES)
    stamp = _bar_timestamp(SESSION_DATES[-1])
    result = document["chart"]["result"][0]  # type: ignore[index]
    result["events"] = {
        "capitalGains": {
            str(stamp): {"amount": 10**30, "date": stamp},
            str(stamp + 60): {"amount": 0.125, "date": stamp + 60},
        }
    }
    fixture = _build_revision_fixture(
        tmp_path / "large-capital-gain-project",
        documents={"XLK": document},
    )

    with localcontext() as context:
        context.prec = 2
        context.Emax = 9
        context.Emin = -9
        exact_sparse = _raw_sparse_event_values(fixture.raw, _raw_payloads(fixture))
    xlk = next(item for item in fixture.raw.instruments if item.symbol == "XLK")
    assert (
        exact_sparse[(xlk.partition.sha256, SESSION_DATES[-1], "capital_gains.raw")]
        == "1000000000000000000000000000000.125"
    )
    evidence = _reconcile(fixture)
    assert evidence.capital_gains_evidence_count == 2


def test_nonterminating_exact_split_aggregate_fails_closed(tmp_path: Path) -> None:
    document = chart_document("XLF", SESSION_DATES)
    stamp = _bar_timestamp(SESSION_DATES[1])
    result = document["chart"]["result"][0]  # type: ignore[index]
    result["events"] = {
        "splits": {
            str(stamp): {
                "date": stamp,
                "numerator": 1,
                "denominator": 3,
                "splitRatio": "1:3",
            }
        }
    }
    with pytest.raises(SilverEvidenceError, match="no finite decimal"):
        _build_revision_fixture(
            tmp_path / "repeating-split-project",
            documents={"XLF": document},
        )


def test_sparse_presence_without_exact_raw_event_maps_fails_closed_as_incomplete(
    revision_fixture: RevisionValueFixture,
) -> None:
    evidence = reconcile_revision_values(
        revision_fixture.raw,
        silver_manifest_payload=revision_fixture.silver_manifest_payload,
        silver_partition_payload=revision_fixture.silver_partition_payload,
    )

    assert evidence.incomplete_fields == (
        "corporate_action.split_factor",
        "distribution.cash_per_share",
    )
    assert evidence.sparse_presence_verified is False


def test_explicit_zero_distribution_is_preserved_but_absence_is_not_filled(
    tmp_path: Path,
) -> None:
    stamp = _bar_timestamp(SESSION_DATES[-1])
    reported_document = chart_document("XLK", SESSION_DATES)
    reported_result = reported_document["chart"]["result"][0]  # type: ignore[index]
    reported_result["events"] = {"dividends": {str(stamp): {"amount": 0, "date": stamp}}}
    reported_fixture = _build_revision_fixture(
        tmp_path / "reported-zero-project",
        documents={"XLK": reported_document},
    )
    reported_evidence = _reconcile(reported_fixture)
    reported_value = next(
        value
        for value in reported_evidence.values
        if value.key.instrument_version_id == "XLK:mrie.core19.v1"
        and value.key.session_date == SESSION_DATES[-1]
        and value.key.field_name == "distribution.cash_per_share"
    )
    reported_instrument = next(
        item for item in reported_fixture.raw.instruments if item.symbol == "XLK"
    )
    reported_sparse = _raw_sparse_event_values(
        reported_fixture.raw,
        _raw_payloads(reported_fixture),
    )

    assert reported_value.canonical_decimal == "0"
    assert reported_value.presence_semantics == "REPORTED_VALUE"
    assert reported_value.silver_identity_state is SilverIdentityState.RAW_ONLY_REPORTED_ZERO
    assert reported_value.observation_id is None
    assert reported_value.revision_id is None
    assert reported_value.comparison_eligible is False
    assert reported_value.ineligibility_reason == "RAW_REPORTED_ZERO_WITHOUT_SILVER_OBSERVATION"
    assert (
        reported_sparse[
            (
                reported_instrument.partition.sha256,
                SESSION_DATES[-1],
                "distribution.cash_per_share",
            )
        ]
        == "0"
    )

    absent_document = chart_document("XLK", SESSION_DATES)
    absent_fixture = _build_revision_fixture(
        tmp_path / "absent-project",
        documents={"XLK": absent_document},
    )
    absent_evidence = _reconcile(absent_fixture)
    assert not any(
        value.key.instrument_version_id == "XLK:mrie.core19.v1"
        and value.key.session_date == SESSION_DATES[-1]
        and value.key.field_name == "distribution.cash_per_share"
        for value in absent_evidence.values
    )
    absent_instrument = next(
        item for item in absent_fixture.raw.instruments if item.symbol == "XLK"
    )
    absent_sparse = _raw_sparse_event_values(absent_fixture.raw, _raw_payloads(absent_fixture))
    assert (
        absent_instrument.partition.sha256,
        SESSION_DATES[-1],
        "distribution.cash_per_share",
    ) not in absent_sparse


def test_exact_sparse_extractor_rejects_negative_dividend(
    revision_fixture: RevisionValueFixture,
) -> None:
    instrument = next(item for item in revision_fixture.raw.instruments if item.symbol == "XLK")
    document = json.loads((revision_fixture.root / instrument.partition.path).read_bytes())
    events = document["chart"]["result"][0]["events"]
    dividend = next(iter(events["dividends"].values()))
    dividend["amount"] = -0.01
    mutated_payload = json.dumps(document, sort_keys=True, separators=(",", ":")).encode()
    mutated_sha256 = hashlib.sha256(mutated_payload).hexdigest().upper()
    mutated_partition = instrument.partition.model_copy(
        update={"sha256": mutated_sha256, "byte_count": len(mutated_payload)}
    )
    mutated_instrument = replace(instrument, partition=mutated_partition)
    mutated_raw = replace(
        revision_fixture.raw,
        instruments=tuple(
            mutated_instrument if item.symbol == "XLK" else item
            for item in revision_fixture.raw.instruments
        ),
    )
    payloads = _raw_payloads(revision_fixture)
    payloads.pop(instrument.partition.sha256)
    payloads[mutated_sha256] = mutated_payload

    with pytest.raises(RevisionValueEvidenceError, match="must be nonnegative"):
        _raw_sparse_event_values(mutated_raw, payloads)


def test_canonical_bundle_bytes_are_deterministic_and_self_describing(
    revision_fixture: RevisionValueFixture,
) -> None:
    evidence = _reconcile(revision_fixture)
    duplicate = ReconciledRevisionValues(
        snapshot=evidence.snapshot,
        silver_partition_sha256=evidence.silver_partition_sha256,
        values=tuple(evidence.values),
        capital_gains_evidence_count=evidence.capital_gains_evidence_count,
        capital_gains_state=evidence.capital_gains_state,
        instrument_symbols=evidence.instrument_symbols,
        session_dates=evidence.session_dates,
        source_manifest_ids=evidence.source_manifest_ids,
        incomplete_fields=evidence.incomplete_fields,
        sparse_presence_verified=evidence.sparse_presence_verified,
    )

    first = canonical_revision_value_bundle(evidence, created_at=BUNDLE_CREATED)
    second = canonical_revision_value_bundle(duplicate, created_at=BUNDLE_CREATED)
    later = canonical_revision_value_bundle(
        evidence,
        created_at=datetime(2026, 9, 7, 12, 0, 1, tzinfo=UTC),
    )
    parsed = json.loads(first)

    assert first == second
    assert later != first
    assert first == json.dumps(
        parsed,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    assert parsed["record_count"] == len(evidence.values)
    assert parsed["created_at"] == BUNDLE_CREATED.isoformat()
    assert parsed["values"][0]["revision_value_id"] == evidence.values[0].revision_value_id


def test_publication_derives_content_and_lineage_bound_gold_path_create_once(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        contract_module,
        "require_revision_source_only_runtime",
        lambda root: "test-source-only-runtime",
    )
    evidence = _reconcile(revision_fixture)
    permit = _synthetic_permit(revision_fixture)
    expected_payload = canonical_revision_value_bundle(
        evidence,
        created_at=revision_fixture.silver.decision_eligible_at,
    )

    published = publish_revision_value_bundle(
        root=revision_fixture.root,
        lineage=evidence.snapshot,
        permit=permit,
    )
    assert published.path.read_bytes() == expected_payload
    assert published.content_sha256 == hashlib.sha256(expected_payload).hexdigest().upper()
    assert published.byte_count == len(expected_payload)
    assert published.record_count == len(evidence.values)
    assert published.path.parent.parent == revision_fixture.root / REVISION_VALUE_BUNDLE_ROOT
    assert published.path.parent.name.startswith("revision-value-bundle-")
    assert published.path.name == f"revision-values-{published.content_sha256}.json"
    assert published.path.relative_to(revision_fixture.root).parts[:4] == (
        "data",
        "gold",
        "revision-evidence",
        "revision-values",
    )

    repeated = publish_revision_value_bundle(
        root=revision_fixture.root,
        lineage=evidence.snapshot,
        permit=permit,
    )
    assert repeated == published


def test_publication_api_cannot_accept_caller_constructed_evidence(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    evidence = _reconcile(revision_fixture)
    runtime_reached = False

    def forbidden_runtime(_root: Path) -> str:
        nonlocal runtime_reached
        runtime_reached = True
        raise AssertionError("invalid path argument reached publication runtime")

    monkeypatch.setattr(
        contract_module,
        "require_revision_source_only_runtime",
        forbidden_runtime,
    )
    parameters = inspect.signature(publish_revision_value_bundle).parameters
    assert {
        "evidence",
        "path",
        "destination",
        "raw_path",
        "silver_path",
        "created_at",
    }.isdisjoint(parameters)
    assert {"raw_path", "silver_path"}.isdisjoint(
        inspect.signature(load_reconciled_revision_values).parameters
    )
    unsafe_publish = cast(Any, publish_revision_value_bundle)
    with pytest.raises(TypeError):
        unsafe_publish(
            evidence,
            root=revision_fixture.root,
            lineage=evidence.snapshot,
        )
    with pytest.raises(TypeError):
        unsafe_publish(
            evidence=evidence,
            root=revision_fixture.root,
            lineage=evidence.snapshot,
        )
    forbidden_destinations = (
        Path("data/raw/yahoo/forged.json"),
        Path("data/private/forged.json"),
        Path("src/mrie/forged.py"),
        Path("config/forged.yaml"),
    )
    for forbidden in forbidden_destinations:
        with pytest.raises(TypeError):
            unsafe_publish(
                root=revision_fixture.root,
                lineage=evidence.snapshot,
                destination=forbidden,
            )
        assert not (revision_fixture.root / forbidden).exists()
    unsafe_load = cast(Any, load_reconciled_revision_values)
    for name, forbidden in (
        ("raw_path", Path("data/private")),
        ("silver_path", Path("src/mrie")),
    ):
        with pytest.raises(TypeError):
            unsafe_load(
                root=revision_fixture.root,
                lineage=evidence.snapshot,
                **{name: forbidden},
            )
    assert runtime_reached is False


def test_publication_time_is_parent_derived_and_caller_timestamp_is_rejected(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        contract_module,
        "require_revision_source_only_runtime",
        lambda root: "test-source-only-runtime",
    )
    evidence = _reconcile(revision_fixture)
    permit = _synthetic_permit(revision_fixture)
    published = publish_revision_value_bundle(
        root=revision_fixture.root,
        lineage=evidence.snapshot,
        permit=permit,
    )
    assert published.created_at == revision_fixture.silver.decision_eligible_at
    unsafe_publish = cast(Any, publish_revision_value_bundle)
    with pytest.raises(TypeError):
        unsafe_publish(
            root=revision_fixture.root,
            lineage=evidence.snapshot,
            permit=permit,
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )


def test_publication_refuses_forged_permit_before_input_access(
    tmp_path: Path,
) -> None:
    root = create_governed_root(tmp_path / "project")
    lineage = SnapshotLineage(
        raw_snapshot_id="raw-test",
        raw_snapshot_manifest_sha256="A" * 64,
        silver_snapshot_id="silver-test",
        silver_snapshot_manifest_sha256="B" * 64,
    )
    forged = RevisionExecutionPermit(
        root=root,
        contract_id="forged-contract",
        lineages=(lineage, lineage),
        mode="IR_I1_SYNTHETIC",
        authority_sha256="C" * 64,
        _seal=object(),
    )

    with pytest.raises(RevisionAuthorityError, match="permit"):
        publish_revision_value_bundle(
            root=root,
            lineage=lineage,
            permit=forged,
        )
    assert not (root / REVISION_VALUE_BUNDLE_ROOT).exists()


def test_capital_gains_context_is_explicitly_data_insufficient(
    revision_fixture: RevisionValueFixture,
) -> None:
    evidence = _reconcile(revision_fixture)
    payload = json.loads(canonical_revision_value_bundle(evidence, created_at=BUNDLE_CREATED))

    assert evidence.capital_gains_evidence_count == 1
    assert evidence.capital_gains_state == "DATA_INSUFFICIENT"
    assert payload["capital_gains_evidence_count"] == 1
    assert payload["capital_gains_state"] == "DATA_INSUFFICIENT"
    assert all("capital_gain" not in value.key.field_name for value in evidence.values)


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("empty", "cannot be empty"),
        ("unordered", "not ordered"),
        ("duplicate_key", "repeats a canonical key"),
        ("foreign_lineage", "mixes snapshot lineage"),
        ("session_order", "session dates"),
        ("instrument_duplicate", "instrument symbols"),
        ("manifest_duplicate", "source manifests"),
        ("incomplete_order", "Incomplete fields"),
        ("unsupported_incomplete", "Only sparse"),
        ("non_boolean_sparse", "verification state"),
        ("verified_incomplete", "Verified sparse presence"),
        ("unverified_partial", "every sparse field"),
        ("negative_capital_gains", "Capital-gains evidence"),
        ("invalid_capital_gains_state", "Capital-gains evidence"),
    ),
)
def test_reconciled_revision_values_reject_inconsistent_aggregate_metadata(
    revision_fixture: RevisionValueFixture,
    case: str,
    message: str,
) -> None:
    evidence = _reconcile(revision_fixture)
    changes: dict[str, object]
    if case == "empty":
        changes = {"values": ()}
    elif case == "unordered":
        changes = {"values": tuple(reversed(evidence.values))}
    elif case == "duplicate_key":
        changes = {"values": (evidence.values[0], evidence.values[0])}
    elif case == "foreign_lineage":
        foreign = SnapshotLineage(
            raw_snapshot_id="raw-foreign",
            raw_snapshot_manifest_sha256="E" * 64,
            silver_snapshot_id="silver-foreign",
            silver_snapshot_manifest_sha256="F" * 64,
        )
        changes = {"values": (evidence.values[0].model_copy(update={"snapshot": foreign}),)}
    elif case == "session_order":
        changes = {"session_dates": tuple(reversed(evidence.session_dates))}
    elif case == "instrument_duplicate":
        changes = {"instrument_symbols": ("XLK", "XLK")}
    elif case == "manifest_duplicate":
        changes = {"source_manifest_ids": ("source-one", "source-one")}
    elif case == "incomplete_order":
        changes = {
            "incomplete_fields": (
                "distribution.cash_per_share",
                "corporate_action.split_factor",
                "distribution.cash_per_share",
            ),
            "sparse_presence_verified": False,
        }
    elif case == "unsupported_incomplete":
        changes = {"incomplete_fields": ("price.close",), "sparse_presence_verified": False}
    elif case == "non_boolean_sparse":
        changes = {"sparse_presence_verified": cast(Any, 1)}
    elif case == "verified_incomplete":
        changes = {
            "incomplete_fields": ("distribution.cash_per_share",),
            "sparse_presence_verified": True,
        }
    elif case == "unverified_partial":
        changes = {
            "incomplete_fields": ("distribution.cash_per_share",),
            "sparse_presence_verified": False,
        }
    elif case == "negative_capital_gains":
        changes = {"capital_gains_evidence_count": -1}
    elif case == "invalid_capital_gains_state":
        changes = {"capital_gains_state": "COMPLETE"}
    else:
        raise AssertionError(case)

    with pytest.raises(RevisionValueEvidenceError, match=message):
        cast(Any, replace)(evidence, **changes)


@pytest.mark.parametrize(
    ("operation", "message"),
    (
        (lambda: values_module._exact_value(1.0, attribute="close"), "exact Decimal"),
        (
            lambda: values_module._utc(datetime(2026, 9, 7), field="availability"),
            "timezone-aware",
        ),
        (
            lambda: values_module._raw_number_fraction("1", field="amount"),
            "is invalid",
        ),
        (lambda: values_module._split_ratio_fraction(2), "split ratio is invalid"),
        (
            lambda: values_module._split_ratio_fraction("invalid:1"),
            "split ratio is invalid",
        ),
        (lambda: values_module._split_ratio_fraction("0:1"), "split ratio is invalid"),
    ),
)
def test_exact_value_helpers_reject_inexact_or_ambiguous_inputs(
    operation: Callable[[], object],
    message: str,
) -> None:
    with pytest.raises(RevisionValueEvidenceError, match=message):
        operation()


def _canonical_test_document(document: object) -> bytes:
    return json.dumps(
        document,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("wrong_schema", "content is invalid"),
        ("wrong_version", "content is invalid"),
        ("creation_type", "content is invalid"),
        ("creation_not_canonical", "content is invalid"),
        ("values_type", "content is invalid"),
        ("record_count_type", "content is invalid"),
        ("record_count", "content is invalid"),
        ("bundle_id", "content is invalid"),
        ("noncanonical_bytes", "not canonical"),
    ),
)
def test_revision_value_bundle_parser_rejects_schema_identity_and_byte_drift(
    revision_fixture: RevisionValueFixture,
    case: str,
    message: str,
) -> None:
    evidence = _reconcile(revision_fixture)
    canonical = canonical_revision_value_bundle(evidence, created_at=BUNDLE_CREATED)
    document = json.loads(canonical)
    if case == "wrong_schema":
        document["unexpected"] = True
    elif case == "wrong_version":
        document["schema_version"] = "mrie.revision_value_bundle.v0"
    elif case == "creation_type":
        document["created_at"] = 1
    elif case == "creation_not_canonical":
        document["created_at"] = BUNDLE_CREATED.isoformat().replace("+00:00", "Z")
    elif case == "values_type":
        document["values"] = {}
    elif case == "record_count_type":
        document["record_count"] = True
    elif case == "record_count":
        document["record_count"] += 1
    elif case == "bundle_id":
        document["bundle_id"] = "revision-value-bundle-forged"
    elif case == "noncanonical_bytes":
        payload = json.dumps(document, indent=2, sort_keys=True).encode("utf-8")
        with pytest.raises(RevisionValueEvidenceError, match=message):
            parse_revision_value_bundle(payload)
        return
    else:
        raise AssertionError(case)

    with pytest.raises(RevisionValueEvidenceError, match=message):
        parse_revision_value_bundle(_canonical_test_document(document))


@pytest.mark.parametrize(
    "payload",
    (
        b"",
        b"not-json",
        b'{"schema_version":"x","schema_version":"y"}',
        b'{"schema_version":NaN}',
        "not-bytes",
    ),
)
def test_revision_value_bundle_parser_rejects_nonbytes_duplicate_and_nonfinite_json(
    payload: object,
) -> None:
    with pytest.raises(RevisionValueEvidenceError):
        parse_revision_value_bundle(cast(bytes, payload))


@pytest.mark.parametrize(
    ("case", "symbol", "message"),
    (
        ("partition_set", "XLK", "complete snapshot partition set"),
        ("payload_mismatch", "XLK", "does not match its partition"),
        ("invalid_envelope", "XLK", "invalid Yahoo envelope"),
        ("events_not_object", "XLK", "events are not an object"),
        ("collection_not_object", "XLK", "collection is not an object"),
        ("event_identity", "XLK", "sparse-event identity is invalid"),
        ("split_disagreement", "XLF", "split representations disagree"),
        ("nonterminating_split", "XLF", "no finite decimal representation"),
    ),
)
def test_exact_sparse_extractor_rejects_byte_and_event_contract_drift(
    revision_fixture: RevisionValueFixture,
    case: str,
    symbol: str,
    message: str,
) -> None:
    instrument = next(item for item in revision_fixture.raw.instruments if item.symbol == symbol)
    raw = revision_fixture.raw
    payloads = _raw_payloads(revision_fixture)
    if case == "partition_set":
        payloads.pop(instrument.partition.sha256)
    elif case == "payload_mismatch":
        payloads[instrument.partition.sha256] += b"tamper"
    elif case == "invalid_envelope":
        raw, payloads = _raw_with_replaced_payload(
            revision_fixture,
            symbol=symbol,
            payload=b"not-json",
        )
    else:
        document = json.loads((revision_fixture.root / instrument.partition.path).read_bytes())
        result = document["chart"]["result"][0]
        if case == "events_not_object":
            result["events"] = []
        elif case == "collection_not_object":
            result["events"]["dividends"] = []
        elif case == "event_identity":
            event = next(iter(result["events"]["dividends"].values()))
            event["date"] += 1
        elif case == "split_disagreement":
            event = next(iter(result["events"]["splits"].values()))
            event["splitRatio"] = "3:2"
        elif case == "nonterminating_split":
            event = next(iter(result["events"]["splits"].values()))
            event.update({"numerator": 1, "denominator": 3, "splitRatio": "1:3"})
        else:
            raise AssertionError(case)
        raw, payloads = _raw_with_replaced_payload(
            revision_fixture,
            symbol=symbol,
            payload=_canonical_test_document(document),
        )

    with pytest.raises(RevisionValueEvidenceError, match=message):
        _raw_sparse_event_values(raw, payloads)


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("nonbytes", "exact silver bytes"),
        ("manifest", "manifest is invalid"),
        ("partition_count", "requires one verified silver partition"),
        ("unreadable_partition", "partition cannot be read"),
        ("schema", "schema is not exact"),
        ("record_count", "count does not match"),
    ),
)
def test_verified_silver_reader_rejects_manifest_partition_and_schema_drift(
    revision_fixture: RevisionValueFixture,
    case: str,
    message: str,
) -> None:
    manifest_payload = revision_fixture.silver_manifest_payload
    partition_payload = revision_fixture.silver_partition_payload
    if case == "nonbytes":
        manifest_payload = cast(bytes, bytearray(manifest_payload))
    elif case == "manifest":
        manifest_payload = b"{}"
    elif case == "partition_count":
        partition = revision_fixture.silver.partitions[0]
        second = partition.model_copy(
            update={"path": partition.path.replace(".parquet", "-second.parquet")}
        )
        manifest = revision_fixture.silver.model_copy(update={"partitions": (partition, second)})
        manifest_payload = canonical_silver_manifest_bytes(manifest)
    elif case == "unreadable_partition":
        partition_payload = b"not-parquet"
        manifest_payload, partition_payload = _silver_pair_for_partition_payload(
            revision_fixture,
            partition_payload,
            record_count=revision_fixture.silver.partitions[0].record_count,
        )
    elif case == "schema":
        table = read_observation_table(partition_payload).remove_column(0)
        partition_payload = serialize_observation_table(table)
        manifest_payload, partition_payload = _silver_pair_for_partition_payload(
            revision_fixture,
            partition_payload,
            record_count=table.num_rows,
        )
    elif case == "record_count":
        manifest_payload, partition_payload = _silver_pair_for_partition_payload(
            revision_fixture,
            partition_payload,
            record_count=revision_fixture.silver.partitions[0].record_count + 1,
        )
    else:
        raise AssertionError(case)

    with pytest.raises(RevisionValueEvidenceError, match=message):
        values_module._read_verified_silver(manifest_payload, partition_payload)


@pytest.mark.parametrize(
    ("case", "field_name", "message"),
    (
        (
            "missing",
            "capital_gains.raw",
            "capital-gains presence disagrees",
        ),
        (
            "mismatch",
            "capital_gains.raw",
            "capital-gains aggregate disagrees",
        ),
        (
            "missing",
            "distribution.cash_per_share",
            "sparse-event presence disagrees",
        ),
        (
            "mismatch",
            "corporate_action.split_factor",
            "sparse-event aggregate disagrees",
        ),
    ),
)
def test_reconciliation_rejects_exact_sparse_presence_or_value_disagreement(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    field_name: str,
    message: str,
) -> None:
    sparse_values = _raw_sparse_event_values(
        revision_fixture.raw,
        _raw_payloads(revision_fixture),
    )
    target = next(key for key in sparse_values if key[2] == field_name)
    if case == "missing":
        sparse_values.pop(target)
    elif case == "mismatch":
        sparse_values[target] = "999"
    else:
        raise AssertionError(case)
    monkeypatch.setattr(
        values_module,
        "_raw_sparse_event_values",
        lambda *_args: sparse_values,
    )

    with pytest.raises(RevisionValueEvidenceError, match=message):
        reconcile_revision_values(
            revision_fixture.raw,
            silver_manifest_payload=revision_fixture.silver_manifest_payload,
            silver_partition_payload=revision_fixture.silver_partition_payload,
            raw_payloads_by_sha256={},
        )


def test_reconciliation_rejects_unconsumed_exact_sparse_event(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sparse_values = _raw_sparse_event_values(
        revision_fixture.raw,
        _raw_payloads(revision_fixture),
    )
    sparse_values[
        (
            revision_fixture.raw.instruments[0].partition.sha256,
            date(2025, 1, 1),
            "distribution.cash_per_share",
        )
    ] = "1"
    monkeypatch.setattr(
        values_module,
        "_raw_sparse_event_values",
        lambda *_args: sparse_values,
    )

    with pytest.raises(
        RevisionValueEvidenceError,
        match="aggregates do not reconcile to parsed history",
    ):
        reconcile_revision_values(
            revision_fixture.raw,
            silver_manifest_payload=revision_fixture.silver_manifest_payload,
            silver_partition_payload=revision_fixture.silver_partition_payload,
            raw_payloads_by_sha256={},
        )


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("raw_type", "verified raw snapshot evidence"),
        ("materialization", "cannot be materialized"),
        ("row_type", "not exact records"),
        ("duplicate_observation", "identities are missing or repeated"),
        ("calendar", "outside the verified calendar"),
        ("negative_sparse", "contains a negative value"),
        ("omitted_observation", "omits an exact raw observation"),
        ("processing_time", "times do not reconcile"),
        ("extra_observation", "extra, duplicate, or unrecognized observation"),
        ("record_count", "do not reconcile by record count"),
    ),
)
def test_reconciliation_rejects_materialization_identity_and_count_drift(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    message: str,
) -> None:
    raw = revision_fixture.raw
    manifest_payload = revision_fixture.silver_manifest_payload
    partition_payload = revision_fixture.silver_partition_payload
    raw_payloads = _raw_payloads(revision_fixture)
    if case == "raw_type":
        raw = cast(Any, object())
    elif case in {"materialization", "row_type", "record_count"}:
        rows = read_observation_table(partition_payload).to_pylist()

        class SyntheticTable:
            def __init__(self, *, row_payload: object, num_rows: int) -> None:
                self.row_payload = row_payload
                self.num_rows = num_rows

            def to_pylist(self) -> object:
                if isinstance(self.row_payload, BaseException):
                    raise self.row_payload
                return self.row_payload

        if case == "materialization":
            table = SyntheticTable(row_payload=RuntimeError("synthetic"), num_rows=0)
        elif case == "row_type":
            table = SyntheticTable(row_payload=[object()], num_rows=1)
        else:
            table = SyntheticTable(row_payload=rows, num_rows=len(rows) - 1)
        silver_digest = hashlib.sha256(manifest_payload).hexdigest().upper()
        monkeypatch.setattr(
            values_module,
            "_read_verified_silver",
            lambda *_args: (revision_fixture.silver, silver_digest, cast(Any, table)),
        )
    elif case == "duplicate_observation":
        rows = read_observation_table(partition_payload).to_pylist()
        rows[1]["observation_id"] = rows[0]["observation_id"]
        table = pa.Table.from_pylist(rows, schema=observation_arrow_schema())
        partition_payload = serialize_observation_table(table)
        manifest_payload, partition_payload = _silver_pair_for_partition_payload(
            revision_fixture,
            partition_payload,
            record_count=table.num_rows,
        )
    elif case == "calendar":
        first_session = raw.session_dates[0]
        raw = replace(
            raw,
            sessions=tuple(
                session for session in raw.sessions if session.session_date != first_session
            ),
        )
    elif case == "negative_sparse":
        instrument = raw.instruments[0]
        record = instrument.parsed.records[0].model_copy(
            update={"cash_distribution": Decimal("-0.01")}
        )
        parsed = instrument.parsed.model_copy(
            update={"records": (record, *instrument.parsed.records[1:])}
        )
        replacement = replace(instrument, parsed=parsed)
        raw = replace(
            raw,
            instruments=(replacement, *raw.instruments[1:]),
        )
    elif case == "omitted_observation":
        rows = read_observation_table(partition_payload).to_pylist()[1:]
        table = pa.Table.from_pylist(rows, schema=observation_arrow_schema())
        partition_payload = serialize_observation_table(table)
        manifest_payload, partition_payload = _silver_pair_for_partition_payload(
            revision_fixture,
            partition_payload,
            record_count=table.num_rows,
        )
    elif case == "processing_time":
        rows = read_observation_table(partition_payload).to_pylist()
        created_at = rows[0]["created_at"]
        assert isinstance(created_at, datetime)
        manifest_payload, partition_payload = _tampered_silver_pair(
            revision_fixture,
            row_index=0,
            field="created_at",
            value=created_at + timedelta(seconds=1),
        )
    elif case == "extra_observation":
        rows = read_observation_table(partition_payload).to_pylist()
        extra = dict(rows[0])
        extra["observation_id"] = "obs-synthetic-extra"
        rows.append(extra)
        table = pa.Table.from_pylist(rows, schema=observation_arrow_schema())
        partition_payload = serialize_observation_table(table)
        manifest_payload, partition_payload = _silver_pair_for_partition_payload(
            revision_fixture,
            partition_payload,
            record_count=table.num_rows,
        )
    else:
        raise AssertionError(case)

    with pytest.raises(RevisionValueEvidenceError, match=message):
        reconcile_revision_values(
            raw,
            silver_manifest_payload=manifest_payload,
            silver_partition_payload=partition_payload,
            raw_payloads_by_sha256=raw_payloads,
        )


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("raw_lineage", "Raw evidence does not match"),
        ("verification", "failed exact snapshot verification"),
        ("silver_lineage", "Silver evidence does not match"),
        ("partition_count", "require one exact silver partition"),
        ("reconciled_lineage", "do not match requested lineage"),
        ("invalid_lineage", "could not be reloaded safely"),
    ),
)
def test_governed_revision_value_loader_rejects_parent_and_reload_drift(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    message: str,
) -> None:
    evidence = _reconcile(revision_fixture)
    lineage = evidence.snapshot
    if case == "raw_lineage":
        lineage = lineage.model_copy(update={"raw_snapshot_manifest_sha256": "F" * 64})
    elif case == "verification":
        monkeypatch.setattr(
            silver_publish_module,
            "verify_silver_snapshot",
            lambda *_args: SimpleNamespace(status="FAIL"),
        )
    elif case == "silver_lineage":
        lineage = lineage.model_copy(update={"silver_snapshot_manifest_sha256": "E" * 64})
    elif case == "partition_count":
        partition = revision_fixture.silver.partitions[0]
        second = partition.model_copy(
            update={"path": partition.path.replace(".parquet", "-second.parquet")}
        )
        two_partitions = revision_fixture.silver.model_copy(
            update={"partitions": (partition, second)}
        )
        manifest_sha256 = (
            hashlib.sha256(revision_fixture.silver_manifest_payload).hexdigest().upper()
        )
        monkeypatch.setattr(
            silver_manifests_module,
            "load_silver_snapshot_manifest",
            lambda *_args: (two_partitions, manifest_sha256),
        )
    elif case == "reconciled_lineage":
        foreign = lineage.model_copy(update={"silver_snapshot_id": "silver-foreign"})
        foreign_values = tuple(
            value.model_copy(update={"snapshot": foreign}) for value in evidence.values
        )
        foreign_evidence = replace(
            evidence,
            snapshot=foreign,
            values=foreign_values,
        )
        monkeypatch.setattr(
            values_module,
            "reconcile_revision_values",
            lambda *_args, **_kwargs: foreign_evidence,
        )
    elif case == "invalid_lineage":
        lineage = cast(Any, object())
    else:
        raise AssertionError(case)

    with pytest.raises(RevisionValueEvidenceError, match=message):
        load_reconciled_revision_values(
            root=revision_fixture.root,
            lineage=lineage,
        )


def test_canonical_bundle_rechecks_type_time_order_and_lineage_guards(
    revision_fixture: RevisionValueFixture,
) -> None:
    semantics = values_module.canonical_revision_field_semantics()
    assert "price.close" in semantics
    semantics.clear()
    assert "price.close" in values_module.canonical_revision_field_semantics()

    evidence = _reconcile(revision_fixture)
    with pytest.raises(RevisionValueEvidenceError, match="empty or invalid"):
        canonical_revision_value_bundle(cast(Any, object()), created_at=BUNDLE_CREATED)
    with pytest.raises(RevisionValueEvidenceError, match="timezone-aware"):
        canonical_revision_value_bundle(
            evidence,
            created_at=BUNDLE_CREATED.replace(tzinfo=None),
        )

    unordered = _unsafe_reconciled_copy(
        evidence,
        values=tuple(reversed(evidence.values)),
    )
    with pytest.raises(RevisionValueEvidenceError, match="deterministically ordered"):
        canonical_revision_value_bundle(unordered, created_at=BUNDLE_CREATED)

    foreign = evidence.snapshot.model_copy(update={"silver_snapshot_id": "silver-foreign"})
    mixed = _unsafe_reconciled_copy(
        evidence,
        values=(
            evidence.values[0].model_copy(update={"snapshot": foreign}),
            *evidence.values[1:],
        ),
    )
    with pytest.raises(RevisionValueEvidenceError, match="mixes snapshot lineage"):
        canonical_revision_value_bundle(mixed, created_at=BUNDLE_CREATED)


@pytest.mark.parametrize(
    ("case", "message"),
    (
        ("ambiguous", "ambiguous artifacts"),
        ("conflict", "conflicts with retained canonical bytes"),
        ("race_same", ""),
        ("race_conflict", "conflicts with retained canonical bytes"),
        ("final_ambiguous", "ambiguous artifacts"),
        ("changed", "changed during verification"),
        ("parsed_mismatch", "does not reconcile to verified parents"),
        ("io_failure", "cannot be published safely"),
    ),
)
def test_publication_rejects_ambiguous_conflicting_and_changed_artifacts(
    revision_fixture: RevisionValueFixture,
    monkeypatch: pytest.MonkeyPatch,
    case: str,
    message: str,
) -> None:
    monkeypatch.setattr(
        contract_module,
        "require_revision_source_only_runtime",
        lambda root: "test-source-only-runtime",
    )
    evidence = _reconcile(revision_fixture)
    permit = _synthetic_permit(revision_fixture)
    payload = canonical_revision_value_bundle(
        evidence,
        created_at=revision_fixture.silver.decision_eligible_at,
    )
    content_sha256 = hashlib.sha256(payload).hexdigest().upper()
    relative_path = values_module.revision_value_bundle_relative_path(
        evidence.snapshot,
        content_sha256,
    )
    expected_path = revision_fixture.root / relative_path
    if case == "ambiguous":
        expected_path.parent.mkdir(parents=True)
        (expected_path.parent / "unexpected.json").write_bytes(b"unexpected")
    elif case == "conflict":
        expected_path.parent.mkdir(parents=True)
        expected_path.write_bytes(b"conflict")
    elif case in {"race_same", "race_conflict"}:

        def racing_write(path: str | Path, attempted: bytes, root: Path) -> Path:
            del root
            governed_path = Path(path)
            governed_path.write_bytes(attempted if case == "race_same" else b"conflict")
            raise FileExistsError

        monkeypatch.setattr(values_module, "safe_write_new_bytes", racing_write)
    elif case == "final_ambiguous":

        def read_then_add_artifact(
            path: str | Path,
            root: Path,
        ) -> bytes:
            result = safe_read_bytes(path, root)
            if Path(path) == expected_path:
                (expected_path.parent / "unexpected.json").write_bytes(b"unexpected")
            return result

        monkeypatch.setattr(values_module, "safe_read_bytes", read_then_add_artifact)
    elif case == "changed":
        alternate = canonical_revision_value_bundle(
            evidence,
            created_at=revision_fixture.silver.decision_eligible_at + timedelta(seconds=1),
        )

        def read_changed_bytes(
            path: str | Path,
            root: Path,
        ) -> bytes:
            result = safe_read_bytes(path, root)
            return alternate if Path(path) == expected_path else result

        monkeypatch.setattr(values_module, "safe_read_bytes", read_changed_bytes)
    elif case == "parsed_mismatch":
        original_parse = values_module.parse_revision_value_bundle

        def parse_with_changed_time(payload: bytes) -> object:
            parsed = original_parse(payload)
            return replace(
                parsed,
                created_at=parsed.created_at + timedelta(seconds=1),
            )

        monkeypatch.setattr(
            values_module,
            "parse_revision_value_bundle",
            parse_with_changed_time,
        )
    elif case == "io_failure":

        def fail_directory_creation(path: str | Path, root: Path) -> Path:
            del path, root
            raise OSError("synthetic publication failure")

        monkeypatch.setattr(
            values_module,
            "ensure_governed_directory",
            fail_directory_creation,
        )
    else:
        raise AssertionError(case)

    if case == "race_same":
        published = publish_revision_value_bundle(
            root=revision_fixture.root,
            lineage=evidence.snapshot,
            permit=permit,
        )
        assert published.path.read_bytes() == payload
    else:
        with pytest.raises(RevisionValueEvidenceError, match=message):
            publish_revision_value_bundle(
                root=revision_fixture.root,
                lineage=evidence.snapshot,
                permit=permit,
            )
