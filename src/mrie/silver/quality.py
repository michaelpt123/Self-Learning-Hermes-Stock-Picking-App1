"""Silver quality manifest carrying the raw admission labels forward."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime

from mrie.silver.manifests import (
    ADMISSION_LABELS,
    OBSERVATION_SCHEMA_VERSION,
    SILVER_TRANSFORMATION_VERSION,
)
from mrie.silver.normalize import FIELD_NAMES, ObservationSummary
from mrie.silver.reader import RawSnapshotEvidence
from mrie.sources.calendar import XNYS_CALENDAR_VERSION_ID
from mrie.sources.manifests import (
    DispositionCounts,
    QualityFlagCount,
    QualityManifest,
    QualityMetric,
    QualityRuleDetails,
    QualityRuleResult,
    QualityScope,
)


def silver_thresholds_fingerprint() -> str:
    """Return the fingerprint of the frozen silver rule set."""
    payload = json.dumps(
        {
            "admission_labels": list(ADMISSION_LABELS),
            "calendar": XNYS_CALENDAR_VERSION_ID,
            "fields": list(FIELD_NAMES),
            "schema_version": OBSERVATION_SCHEMA_VERSION,
            "transformation_version": SILVER_TRANSFORMATION_VERSION,
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest().upper()


def build_silver_quality_manifest(
    evidence: RawSnapshotEvidence,
    summary: ObservationSummary,
    *,
    run_id: str,
    snapshot_id: str,
    evaluated_at: datetime,
) -> QualityManifest:
    """Describe the silver build: every raw rule re-verified, every limitation carried."""
    instruments = summary.instruments
    records = summary.record_count
    parent_state = evidence.quality.final_state
    return QualityManifest(
        quality_manifest_id=f"quality-{run_id}",
        run_id=run_id,
        snapshot_id=snapshot_id,
        evaluated_at=evaluated_at,
        data_cutoff_at=evidence.manifest.data_cutoff_at,
        scope=QualityScope(
            dataset=OBSERVATION_SCHEMA_VERSION,
            fields=FIELD_NAMES,
            instruments=instruments,
            session_dates=summary.session_dates,
        ),
        expected_record_count=records,
        observed_record_count=records,
        disposition_counts=DispositionCounts(
            ACCEPT=0,
            ACCEPT_WITH_WARNING=records,
            QUARANTINE=0,
            REJECT=0,
        ),
        flag_counts=tuple(
            QualityFlagCount(code=label, count=records) for label in ADMISSION_LABELS
        ),
        rule_results=(
            QualityRuleResult(
                rule_id="silver.raw_identity",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary=(
                        "Every raw partition was re-read through the governed reader and "
                        "re-hashed equal to the admitted snapshot manifest."
                    ),
                    metrics=(
                        QualityMetric(name="partition_count", value=len(evidence.instruments)),
                        QualityMetric(
                            name="parent_manifest_sha256", value=evidence.manifest_sha256
                        ),
                    ),
                ),
            ),
            QualityRuleResult(
                rule_id="silver.parse",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary="Every raw payload parsed and revalidated as strict chart-v8 history.",
                    metrics=(QualityMetric(name="instrument_count", value=len(instruments)),),
                ),
            ),
            QualityRuleResult(
                rule_id="silver.session_alignment",
                status="PASS",
                affected_count=0,
                details=QualityRuleDetails(
                    summary=(
                        "Every instrument carries the identical complete XNYS session window "
                        "and its event times equal the official session closes."
                    ),
                    metrics=(
                        QualityMetric(name="session_count", value=len(summary.session_dates)),
                    ),
                ),
            ),
            QualityRuleResult(
                rule_id="parent.quality",
                status="WARN" if parent_state == "PASS" else parent_state,
                affected_count=records,
                details=QualityRuleDetails(
                    summary=(
                        f"The parent raw snapshot's quality state {parent_state} and its "
                        "admission labels are carried on every silver record."
                    ),
                    affected_symbols=instruments,
                ),
            ),
            QualityRuleResult(
                rule_id="availability.inferred",
                status="WARN",
                affected_count=records,
                details=QualityRuleDetails(
                    summary="Availability time equals the single retrieval time (inferred).",
                    affected_symbols=instruments,
                ),
            ),
            QualityRuleResult(
                rule_id="revision.history",
                status="DATA_INSUFFICIENT",
                affected_count=records,
                details=QualityRuleDetails(
                    summary="Only one received vintage exists; revision sensitivity is untested.",
                    affected_symbols=instruments,
                ),
            ),
            QualityRuleResult(
                rule_id="licensing.status",
                status="WARN",
                affected_count=records,
                details=QualityRuleDetails(
                    summary="Provider licensing remains UNKNOWN under ADR 0008.",
                    affected_symbols=instruments,
                ),
            ),
            QualityRuleResult(
                rule_id="capital_gains.mapping",
                status="DATA_INSUFFICIENT",
                affected_count=len(instruments),
                details=QualityRuleDetails(
                    summary=(
                        "Capital-gains values are not emitted as measures; the raw payload "
                        "remains the only record of them."
                    ),
                    affected_symbols=instruments,
                ),
            ),
        ),
        thresholds_fingerprint=silver_thresholds_fingerprint(),
        exceptions=(),
        final_state="WARN",
    )
