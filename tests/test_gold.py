"""Phase 4 price/volume-only baseline tests (policy mrie.phase4_baseline.v1)."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
import yaml  # type: ignore[import-untyped]
from typer.testing import CliRunner

import tests.test_silver as silver_test_module
from mrie.cli import app
from mrie.doctor import CheckStatus, collect_checks
from mrie.errors import MrieError
from mrie.gold import compute as compute_module
from mrie.gold import measures as measures_module
from mrie.gold.compute import compute_baseline, decision_timestamp
from mrie.gold.inputs import GoldInputError, load_gold_inputs
from mrie.gold.manifests import (
    GoldArtifact,
    GoldManifestError,
    GoldRunManifest,
    canonical_gold_manifest_bytes,
    load_gold_manifest,
    parse_gold_manifest,
)
from mrie.gold.policy import (
    PHASE4_POLICY_V1_SHA256,
    POLICY_RELATIVE_PATH,
    Phase4Policy,
    PolicyError,
    load_phase4_policy,
)
from mrie.gold.publish import (
    GoldPublicationError,
    GoldVerification,
    build_gold_run,
    read_table,
    verify_gold_run,
)
from mrie.gold.states import (
    CO_LEADING,
    EMERGING,
    EXITED,
    LEADING,
    NEUTRAL,
    NOT_EVALUATED,
    WEAKENING,
    SessionInput,
    evaluate_states,
)
from mrie.paths import AUTHORIZED_ROOT
from mrie.silver.manifests import (
    MANIFEST_DIRECTORY_NAME as SILVER_MANIFEST_DIRECTORY_NAME,
)
from mrie.silver.manifests import (
    SNAPSHOT_MANIFEST_NAME as SILVER_SNAPSHOT_MANIFEST_NAME,
)
from mrie.silver.manifests import (
    canonical_silver_manifest_bytes,
    load_silver_snapshot_manifest,
)
from mrie.silver.publish import build_silver_snapshot
from mrie.sources.calendar import xnys_sessions
from mrie.sources.universe import CORE_UNIVERSE_SYMBOLS
from mrie.warehouse import migrate_database
from tests.support import create_governed_root
from tests.test_silver import (
    RAW_SNAPSHOT_ID,
    Clock,
    chart_document,
    publish_synthetic_raw_snapshot,
    synthetic_settings,
)

RUNNER = CliRunner()
SECTORS = ("XLK", "XLF", "XLI", "XLE", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC")
GROWTH = {
    "XLK": 0.004,
    "XLF": 0.003,
    "XLI": 0.0025,
    "XLE": -0.002,
    "XLV": 0.0005,
    "XLY": 0.001,
    "XLP": 0.0,
    "XLU": -0.0005,
    "XLB": 0.0015,
    "XLRE": -0.001,
    "XLC": 0.002,
    "SPY": 0.001,
    "QQQ": 0.002,
    "IWM": 0.0,
    "GDX": 0.003,
    "GLD": 0.001,
    "TLT": -0.001,
    "HYG": 0.0,
    "UUP": 0.0,
}


def real_policy() -> Phase4Policy:
    policy, digest = load_phase4_policy(AUTHORIZED_ROOT)
    assert digest == PHASE4_POLICY_V1_SHA256
    return policy


def _session_window() -> tuple[date, ...]:
    return tuple(
        session.session_date for session in xnys_sessions(date(2026, 2, 2), date(2026, 8, 28))
    )


def _write_synthetic_policy(root: Path, session_dates: tuple[date, ...]) -> None:
    from mrie.silver.reader import manifest_identity_path

    snapshot_path = manifest_identity_path(root / "data/raw/yahoo", "snapshots", RAW_SNAPSHOT_ID)
    parent_sha = hashlib.sha256(snapshot_path.read_bytes()).hexdigest().upper()
    document = yaml.safe_load((AUTHORIZED_ROOT / POLICY_RELATIVE_PATH).read_bytes())
    document["inputs"]["raw_snapshot_id"] = RAW_SNAPSHOT_ID
    document["inputs"]["raw_snapshot_manifest_sha256"] = parent_sha
    document["calendar"]["first_session"] = session_dates[0].isoformat()
    document["calendar"]["last_session"] = session_dates[-1].isoformat()
    document["calendar"]["session_count"] = len(session_dates)
    target = root / POLICY_RELATIVE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")


@pytest.fixture(scope="module")
def synthetic_root(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, str]:
    """A synthetic raw snapshot for all 19 instruments normalized once to silver."""
    root = create_governed_root(tmp_path_factory.mktemp("gold") / "project")
    (root / "requirements.lock").write_bytes(b"synthetic lock\n")
    session_dates = _session_window()
    documents = {
        symbol: chart_document(symbol, session_dates, growth=GROWTH[symbol])
        for symbol in CORE_UNIVERSE_SYMBOLS
    }
    publish_synthetic_raw_snapshot(
        root, symbols=CORE_UNIVERSE_SYMBOLS, session_dates=session_dates, documents=documents
    )
    _write_synthetic_policy(root, session_dates)
    result = build_silver_snapshot(
        synthetic_settings(root), RAW_SNAPSHOT_ID, code_identity="synthetic", clock=Clock()
    )
    return root, result.snapshot_id


def test_real_policy_loads_and_matches_its_registered_identity() -> None:
    policy = real_policy()
    assert policy.policy.id == "mrie.phase4_baseline.v1"
    assert policy.measures.lookbacks_sessions == (20, 60, 120)
    assert policy.all_symbols == CORE_UNIVERSE_SYMBOLS
    assert policy.universe.ranked_sectors == SECTORS


def test_policy_refuses_drift_and_changed_binding_values(tmp_path: Path) -> None:
    root = create_governed_root(tmp_path / "project")
    target = root / POLICY_RELATIVE_PATH
    target.parent.mkdir(parents=True)
    original = (AUTHORIZED_ROOT / POLICY_RELATIVE_PATH).read_bytes()
    target.write_bytes(original + b"\n# drift\n")
    with pytest.raises(PolicyError, match="differ from the pre-registered"):
        load_phase4_policy(root)
    policy, _ = load_phase4_policy(root, expected_sha256=None)
    assert policy.leadership.persistence_sessions == 5
    document = yaml.safe_load(original)
    document["leadership"]["persistence_sessions"] = 3
    target.write_text(yaml.safe_dump(document), encoding="utf-8")
    with pytest.raises(PolicyError, match="persistence must be 5"):
        load_phase4_policy(root, expected_sha256=None)
    target.write_text("policy: [", encoding="utf-8")
    with pytest.raises(PolicyError, match="invalid"):
        load_phase4_policy(root, expected_sha256=None)
    target.unlink()
    with pytest.raises(PolicyError, match="could not be read"):
        load_phase4_policy(root, expected_sha256=None)


def test_policy_model_rejects_inconsistent_universes() -> None:
    document = yaml.safe_load((AUTHORIZED_ROOT / POLICY_RELATIVE_PATH).read_bytes())
    document["universe"]["context_instruments"] = ["SPY"]
    with pytest.raises(ValueError, match="disjoint"):
        Phase4Policy.model_validate(document)
    document = yaml.safe_load((AUTHORIZED_ROOT / POLICY_RELATIVE_PATH).read_bytes())
    document["measures"]["composite"]["weights"] = [1, 2, 1]
    with pytest.raises(ValueError, match="equal-weighted"):
        Phase4Policy.model_validate(document)


def test_policy_binding_validator_rejects_every_frozen_semantic_drift() -> None:
    policy = real_policy()
    candidates = (
        (
            policy.model_copy(
                update={
                    "measures": policy.measures.model_copy(
                        update={"lookbacks_sessions": (10, 60, 120)}
                    )
                }
            ),
            "lookbacks",
        ),
        (
            policy.model_copy(
                update={"leadership": policy.leadership.model_copy(update={"entry_rank_max": 2})}
            ),
            "entry and exit ranks",
        ),
        (
            policy.model_copy(
                update={
                    "leadership": policy.leadership.model_copy(
                        update={"co_leadership_band_standard_deviations": 0.5}
                    )
                }
            ),
            "co-leadership band",
        ),
        (
            policy.model_copy(
                update={
                    "measures": policy.measures.model_copy(
                        update={
                            "volume_participation": (
                                policy.measures.volume_participation.model_copy(
                                    update={"numerator_sessions": 10}
                                )
                            )
                        }
                    )
                }
            ),
            "volume participation",
        ),
        (
            policy.model_copy(
                update={
                    "measures": policy.measures.model_copy(
                        update={
                            "warm_up": policy.measures.warm_up.model_copy(
                                update={"first_evaluable_session_index": 60}
                            )
                        }
                    )
                }
            ),
            "warm-up",
        ),
        (
            policy.model_copy(
                update={
                    "leadership": policy.leadership.model_copy(
                        update={"states": tuple(reversed(policy.leadership.states))}
                    )
                }
            ),
            "state vocabulary",
        ),
        (
            policy.model_copy(
                update={
                    "measures": policy.measures.model_copy(
                        update={
                            "composite": policy.measures.composite.model_copy(
                                update={"weights": (1, 1)}
                            )
                        }
                    )
                }
            ),
            "equal-weighted",
        ),
        (
            policy.model_copy(
                update={
                    "universe": policy.universe.model_copy(
                        update={
                            "ranked_sectors": (
                                *policy.universe.ranked_sectors,
                                policy.universe.benchmark,
                            )
                        }
                    )
                }
            ),
            "benchmark cannot be",
        ),
        (
            policy.model_copy(
                update={
                    "universe": policy.universe.model_copy(
                        update={
                            "context_instruments": (
                                policy.universe.ranked_sectors[0],
                                *policy.universe.context_instruments,
                            )
                        }
                    )
                }
            ),
            "must be disjoint",
        ),
        (
            policy.model_copy(
                update={
                    "missing_data": policy.missing_data.model_copy(
                        update={"required_valid_sectors_for_ranking": 1}
                    )
                }
            ),
            "requires every ranked sector",
        ),
    )

    for candidate, message in candidates:
        with pytest.raises(ValueError, match=message):
            Phase4Policy.model_validate(candidate.model_dump(mode="python"))


def test_measures_known_answers() -> None:
    prices = [100.0, 110.0, 121.0, 133.1]
    assert measures_module.log_return(prices, 3, 1).value == pytest.approx(math.log(1.1))
    assert measures_module.log_return(prices, 3, 3).value == pytest.approx(3 * math.log(1.1))
    assert measures_module.log_return(prices, 2, 3).status == "DATA_INSUFFICIENT"
    assert measures_module.log_return([100.0, None, 121.0], 2, 1).status == "DATA_INSUFFICIENT"
    benchmark = [100.0, 105.0, 110.25, 115.7625]
    strength = measures_module.relative_strength(prices, benchmark, 3, 3)
    assert strength.value == pytest.approx(3 * (math.log(1.1) - math.log(1.05)))
    assert measures_module.relative_strength(prices, benchmark, 1, 3).status == "DATA_INSUFFICIENT"
    volumes = [1.0] * 118 + [2.0, 4.0]
    participation = measures_module.volume_participation(
        volumes, 119, numerator_sessions=2, denominator_sessions=120
    )
    assert participation.value == pytest.approx(3.0)
    assert (
        measures_module.volume_participation(
            volumes, 118, numerator_sessions=2, denominator_sessions=120
        ).status
        == "DATA_INSUFFICIENT"
    )
    zeros = [0.0] * 120
    assert (
        measures_module.volume_participation(
            zeros, 119, numerator_sessions=20, denominator_sessions=120
        ).status
        == "DATA_INSUFFICIENT"
    )
    assert (
        measures_module.volume_participation(
            [1.0] * 119 + [None], 119, numerator_sessions=20, denominator_sessions=120
        ).status
        == "DATA_INSUFFICIENT"
    )
    assert measures_module.sample_standard_deviation([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]) == (
        pytest.approx(2.138089935)
    )
    assert measures_module.sample_standard_deviation([1.0]) == 0.0
    assert measures_module.cross_sectional_z([1.0, 1.0, 1.0]) == (0.0, 0.0, 0.0)
    assert measures_module.cross_sectional_z(()) == ()
    z = measures_module.cross_sectional_z([1.0, 2.0, 3.0])
    assert z == pytest.approx((-1.0, 0.0, 1.0))
    assert measures_module.composite([1.0, 2.0, 3.0], [1, 1, 1]) == pytest.approx(2.0)
    with pytest.raises(ValueError, match="one weight"):
        measures_module.composite([1.0], [1, 1])
    with pytest.raises(ValueError, match="positive"):
        measures_module.composite([1.0], [0])
    ranks = measures_module.rank_descending(
        [("XLF", 1.0), ("XLK", 1.0), ("XLE", 2.0)], ("XLK", "XLF", "XLE")
    )
    assert ranks == {"XLE": 1, "XLK": 2, "XLF": 3}


def _session(
    index: int,
    ranks: dict[str, int] | None,
    composites: dict[str, float] | None = None,
) -> SessionInput:
    return SessionInput(
        index,
        date(2026, 1, 1) + timedelta(days=index),
        ranks,
        composites or {symbol: float(-rank) for symbol, rank in (ranks or {}).items()},
    )


def _ranks(leader_ranks: dict[str, int], index: int = 0) -> dict[str, int]:
    """Assign the given ranks; rotate the remaining ranks so no filler sector persists."""
    taken = set(leader_ranks.values())
    free_ranks = [rank for rank in range(1, 12) if rank not in taken]
    free_sectors = [symbol for symbol in SECTORS if symbol not in leader_ranks]
    shift = index % len(free_sectors)
    rotated = [*free_sectors[shift:], *free_sectors[:shift]]
    ranks = dict(leader_ranks)
    ranks.update(dict(zip(rotated, free_ranks, strict=True)))
    return {symbol: ranks[symbol] for symbol in SECTORS}


def test_state_machine_entry_reset_hysteresis_exit_and_cutoff() -> None:
    policy = real_policy()
    sessions = [_session(index, _ranks({"XLK": 1}, index)) for index in range(4)]
    evaluation = evaluate_states(sessions, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert [state.underlying_state for state in xlk_states] == [EMERGING] * 4
    assert [state.run_length for state in xlk_states] == [1, 2, 3, 4]
    assert evaluation.episodes == ()
    others = [state for state in evaluation.states if state.symbol != "XLK"]
    assert all(state.underlying_state in {NEUTRAL, EMERGING} for state in others)

    sessions.append(_session(4, _ranks({"XLK": 1}, 4)))
    evaluation = evaluate_states(sessions, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert xlk_states[-1].underlying_state == LEADING
    assert xlk_states[-1].reported_state == LEADING
    assert xlk_states[-1].confirmed_session_date == date(2026, 1, 5)
    assert xlk_states[-1].first_observed_session_date == date(2026, 1, 1)
    assert len(evaluation.episodes) == 1
    episode = evaluation.episodes[0]
    assert episode.symbol == "XLK"
    assert episode.termination_reason == "OPEN_AT_CUTOFF"
    assert episode.confirmed_index == 4 and episode.first_observed_index == 0
    assert episode.duration_sessions == 1
    assert episode.episode_id == "ep-mrie.phase4_baseline.v1-XLK-2026-01-05"

    # A single failing session while EMERGING resets to NEUTRAL.
    broken = [_session(index, _ranks({"XLK": 1}, index)) for index in range(3)]
    broken.append(_session(3, _ranks({"XLK": 4}, 3)))
    broken.append(_session(4, _ranks({"XLK": 1}, 4)))
    evaluation = evaluate_states(broken, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert [state.underlying_state for state in xlk_states] == [
        EMERGING,
        EMERGING,
        EMERGING,
        NEUTRAL,
        EMERGING,
    ]
    assert xlk_states[-1].run_length == 1

    # Hysteresis: ranks 4 and 5 keep a leader leading; ranks >= 6 for five sessions exit.
    leading = [_session(index, _ranks({"XLK": 1}, index)) for index in range(5)]
    leading += [_session(5, _ranks({"XLK": 4}, 5)), _session(6, _ranks({"XLK": 5}, 6))]
    leading += [_session(7 + offset, _ranks({"XLK": 6}, 7 + offset)) for offset in range(4)]
    evaluation = evaluate_states(leading, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert [state.underlying_state for state in xlk_states[5:]] == [LEADING, LEADING] + [
        WEAKENING
    ] * 4
    assert evaluation.episodes[0].termination_reason == "OPEN_AT_CUTOFF"
    leading.append(_session(11, _ranks({"XLK": 7}, 11)))
    evaluation = evaluate_states(leading, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert xlk_states[-1].underlying_state == EXITED
    assert xlk_states[-1].episode_id is None
    episode = evaluation.episodes[0]
    assert episode.symbol == "XLK"
    assert episode.termination_reason == "EXIT_RULE_SUSTAINED"
    assert episode.end_index == 11 and episode.weakening_onset_index == 7
    assert episode.duration_sessions == 8
    assert len(episode.states) == episode.duration_sessions
    assert episode.states[-1][1] == EXITED
    # A weakening run interrupted by a non-exit rank returns to LEADING.
    recovered = [*leading[:9], _session(9, _ranks({"XLK": 2}, 9))]
    evaluation = evaluate_states(recovered, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert xlk_states[-1].underlying_state == LEADING and xlk_states[-1].run_length == 0
    # The session after EXITED is evaluated from NEUTRAL.
    reentry = [*leading, _session(12, _ranks({"XLK": 1}, 12))]
    evaluation = evaluate_states(reentry, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert xlk_states[-1].underlying_state == EMERGING and xlk_states[-1].run_length == 1


def test_state_machine_gap_reset_co_leadership_and_handoffs() -> None:
    policy = real_policy()
    gapped = [_session(index, _ranks({"XLK": 1}, index)) for index in range(3)]
    gapped.append(_session(3, None))
    gapped.append(_session(4, _ranks({"XLK": 1}, 4)))
    evaluation = evaluate_states(gapped, policy)
    xlk_states = [state for state in evaluation.states if state.symbol == "XLK"]
    assert xlk_states[3].reported_state == NOT_EVALUATED
    assert xlk_states[3].underlying_state == NEUTRAL
    assert xlk_states[4].underlying_state == EMERGING and xlk_states[4].run_length == 1

    gapped_neutral = [_session(index, _ranks({"XLK": 1}, index)) for index in range(3)]
    gapped_neutral.append(_session(3, None))
    gapped_neutral.append(_session(4, _ranks({"XLK": 4}, 4)))
    evaluation = evaluate_states(gapped_neutral, policy)
    xlk_after_gap = [state for state in evaluation.states if state.symbol == "XLK"][-1]
    assert xlk_after_gap.underlying_state == NEUTRAL
    assert xlk_after_gap.first_observed_session_date is None

    # Two leaders inside the band are CO_LEADING; a leader outside stays LEADING.
    close_composites = {symbol: 0.0 for symbol in SECTORS}
    close_composites.update({"XLK": 3.0, "XLF": 2.95, "XLI": 1.0})
    sessions = [
        _session(index, _ranks({"XLK": 1, "XLF": 2, "XLI": 3}, index), close_composites)
        for index in range(5)
    ]
    evaluation = evaluate_states(sessions, policy)
    last = {state.symbol: state for state in evaluation.states if state.session_index == 4}
    assert last["XLK"].reported_state == CO_LEADING
    assert last["XLF"].reported_state == CO_LEADING
    assert last["XLI"].reported_state == LEADING
    assert all(state.underlying_state == LEADING for state in (last["XLK"], last["XLF"]))
    assert {episode.symbol for episode in evaluation.episodes} == {"XLK", "XLF", "XLI"}
    xlk_episode = next(episode for episode in evaluation.episodes if episode.symbol == "XLK")
    assert xlk_episode.states[-1][1] == CO_LEADING
    # With an open leader that later weakens, a gap must never close the episode.
    weakening = [
        *sessions,
        _session(5, _ranks({"XLK": 9, "XLF": 1, "XLI": 2}, 5), close_composites),
        _session(6, None),
    ]
    evaluation = evaluate_states(weakening, policy)
    xlk_last = [state for state in evaluation.states if state.symbol == "XLK"][-1]
    assert xlk_last.underlying_state == LEADING and xlk_last.episode_id is not None
    xlk_episode = next(episode for episode in evaluation.episodes if episode.symbol == "XLK")
    assert len(xlk_episode.states) == xlk_episode.duration_sessions
    assert xlk_episode.states[-1][1] == NOT_EVALUATED

    # Handoffs: XLK exits while XLE emerges and confirms within the window.
    sequence: list[SessionInput] = []
    for index in range(5):
        sequence.append(_session(index, _ranks({"XLK": 1}, index)))
    for index in range(5, 10):
        sequence.append(_session(index, _ranks({"XLK": 8, "XLE": 1}, index)))
    evaluation = evaluate_states(sequence, policy)
    episodes = {episode.symbol: episode for episode in evaluation.episodes}
    assert set(episodes) == {"XLK", "XLE"}
    assert episodes["XLK"].termination_reason == "EXIT_RULE_SUSTAINED"
    assert episodes["XLK"].end_index == 9 and episodes["XLE"].confirmed_index == 9
    assert len(evaluation.handoffs) == 1
    handoff = evaluation.handoffs[0]
    assert handoff.predecessor_symbol == "XLK" and handoff.successor_symbol == "XLE"
    assert handoff.lag_sessions == 0 and handoff.overlap_sessions == 0
    assert handoff.predecessor_reference == "EXIT_CONFIRMED"
    handoff_rows = compute_module._handoff_rows(evaluation, {}, policy)
    assert len(handoff_rows) == 1
    assert handoff_rows[0]["admission_labels"] == list(policy.inputs.admission_labels)
    assert handoff_rows[0]["availability_basis"] == "REVISED_HISTORY_SIMULATION"
    assert handoff_rows[0]["claim_label"] == "INFERRED"
    with pytest.raises(ValueError, match="strictly increasing"):
        evaluate_states([_session(1, _ranks({})), _session(1, _ranks({}))], policy)


@pytest.mark.parametrize("invalid_volume_symbol", ["XLK", "SPY"])
def test_ranking_abstains_when_required_volume_is_insufficient(
    synthetic_root: tuple[Path, str], invalid_volume_symbol: str
) -> None:
    root, silver_id = synthetic_root
    policy, _ = load_phase4_policy(root, expected_sha256=None)
    inputs = load_gold_inputs(root, Path("data/silver"), silver_id, policy)
    volumes = dict(inputs.volumes)
    volumes[invalid_volume_symbol] = tuple(0.0 for _ in volumes[invalid_volume_symbol])

    baseline = compute_baseline(replace(inputs, volumes=volumes), policy)
    first_evaluable = policy.measures.warm_up.first_evaluable_session_index
    ranks = [row for row in baseline.ranks if row["session_index"] == first_evaluable]
    states = [row for row in baseline.states if row["session_index"] == first_evaluable]
    participation = next(
        row
        for row in baseline.measures
        if row["session_index"] == first_evaluable
        and row["symbol"] == invalid_volume_symbol
        and row["measure"] == "volume.participation"
    )

    assert participation["status"] == "DATA_INSUFFICIENT"
    assert {row["status"] for row in ranks} == {"DATA_INSUFFICIENT"}
    assert all(row["rank"] is None for row in ranks)
    assert {row["reported_state"] for row in states} == {NOT_EVALUATED}


def test_build_gold_run_publishes_verifiable_deterministic_artifacts(
    synthetic_root: tuple[Path, str],
) -> None:
    root, silver_id = synthetic_root
    settings = synthetic_settings(root)
    first = build_gold_run(
        settings, silver_id, code_identity="synthetic", clock=Clock(), policy_sha256=None
    )
    assert first.run_id.startswith("gold-exp-phase4-baseline-v1-20260906t120000z")
    session_count = len(_session_window())
    assert first.session_count == session_count
    assert first.evaluable_session_count == session_count - 120
    assert first.episode_count >= 1
    manifest, digest = load_gold_manifest(first.manifest_path, root)
    assert digest == first.manifest_sha256
    assert manifest.silver_snapshot_id == silver_id
    assert manifest.claim_ceiling == "INFERRED"
    assert {artifact.kind for artifact in manifest.artifacts} == {
        "measures",
        "ranks",
        "states",
        "episodes",
        "handoffs",
    }
    verification = verify_gold_run(root, Path("data/gold"), first.run_id)
    assert verification.status == "PASS" and verification.artifact_count == 5
    expected_admission_labels = list(manifest.admission_labels)

    states = read_table((first.directory / "states.parquet").read_bytes()).to_pylist()
    warm_up = [row for row in states if row["session_index"] < 120]
    assert {row["reported_state"] for row in warm_up} == {NOT_EVALUATED}
    assert {row["underlying_state"] for row in warm_up} == {NEUTRAL}
    evaluated = [row for row in states if row["session_index"] >= 120]
    assert all(row["rank"] is not None for row in evaluated)
    assert {row["availability_basis"] for row in states} == {"REVISED_HISTORY_SIMULATION"}
    assert {row["claim_label"] for row in states} == {"INFERRED"}
    assert all(row["admission_labels"] == expected_admission_labels for row in states)
    xlk_final = [row for row in evaluated if row["symbol"] == "XLK"][-1]
    assert xlk_final["reported_state"] in {LEADING, CO_LEADING}
    xle_final = [row for row in evaluated if row["symbol"] == "XLE"][-1]
    assert xle_final["reported_state"] == NEUTRAL
    ranks = read_table((first.directory / "ranks.parquet").read_bytes()).to_pylist()
    assert {row["availability_basis"] for row in ranks} == {"REVISED_HISTORY_SIMULATION"}
    assert {row["claim_label"] for row in ranks} == {"INFERRED"}
    assert all(row["admission_labels"] == expected_admission_labels for row in ranks)
    last_ranks = {
        row["symbol"]: row["rank"] for row in ranks if row["session_index"] == session_count - 1
    }
    assert last_ranks["XLK"] == 1 and last_ranks["XLE"] == 11
    measures = read_table((first.directory / "measures.parquet").read_bytes()).to_pylist()
    assert {row["availability_basis"] for row in measures} == {"REVISED_HISTORY_SIMULATION"}
    assert {row["claim_label"] for row in measures} == {"INFERRED"}
    assert all(row["admission_labels"] == expected_admission_labels for row in measures)
    kinds = {row["measure"] for row in measures}
    assert kinds == {
        "return.log",
        "relative_strength.log",
        "relative_strength.z",
        "composite.rs",
        "volume.participation",
        "volume.participation_confirms",
    }
    assert not any(
        row["measure"] == "relative_strength.log" for row in measures if row["symbol"] == "SPY"
    )
    assert not any(row["measure"] == "composite.rs" for row in measures if row["symbol"] == "QQQ")
    early = [
        row for row in measures if row["session_index"] == 0 and row["measure"] == "return.log"
    ]
    assert {row["status"] for row in early} == {"DATA_INSUFFICIENT"}
    warm = [
        row for row in measures if row["session_index"] == 119 and row["measure"] == "composite.rs"
    ]
    assert {row["status"] for row in warm} == {NOT_EVALUATED}
    episodes = json.loads((first.directory / "episodes.json").read_text("utf-8"))
    assert episodes and episodes[0]["observed_flow"] == "DATA_INSUFFICIENT"
    assert episodes[0]["breadth"] == "DATA_INSUFFICIENT"
    assert episodes[0]["regime_context"] == "NOT_EVALUATED"
    assert episodes[0]["admission_labels"][0] == "UNSEALED_HISTORICAL_EVIDENCE"
    assert all(item["admission_labels"] == expected_admission_labels for item in episodes)
    assert {item["availability_basis"] for item in episodes} == {"REVISED_HISTORY_SIMULATION"}
    assert {item["claim_label"] for item in episodes} == {"INFERRED"}
    assert episodes[0]["confirmed_decision_time"].endswith("+00:00")
    handoffs = json.loads((first.directory / "handoffs.json").read_text("utf-8"))
    assert all(item["dollar_movement_claim"].startswith("NONE") for item in handoffs)
    assert all(item["admission_labels"] == expected_admission_labels for item in handoffs)
    assert all(item["availability_basis"] == "REVISED_HISTORY_SIMULATION" for item in handoffs)
    assert all(item["claim_label"] == "INFERRED" for item in handoffs)

    second = build_gold_run(
        settings,
        silver_id,
        code_identity="synthetic",
        clock=Clock(datetime(2026, 9, 7, tzinfo=UTC)),
        policy_sha256=None,
    )
    assert second.run_id != first.run_id
    assert second.artifact_sha256 == first.artifact_sha256
    with pytest.raises(GoldPublicationError, match="already exists"):
        build_gold_run(
            settings, silver_id, code_identity="synthetic", clock=Clock(), policy_sha256=None
        )
    with pytest.raises(GoldPublicationError, match="code identity"):
        build_gold_run(settings, silver_id, code_identity="", policy_sha256=None)
    with pytest.raises(PolicyError, match="differ from the pre-registered"):
        build_gold_run(
            settings,
            silver_id,
            code_identity="synthetic",
            clock=Clock(datetime(2026, 9, 8, tzinfo=UTC)),
        )
    shutil.rmtree(second.directory)


def test_temporal_integrity_future_bars_do_not_change_the_past(
    synthetic_root: tuple[Path, str],
) -> None:
    root, silver_id = synthetic_root
    policy, _ = load_phase4_policy(root, expected_sha256=None)
    inputs = load_gold_inputs(root, Path("data/silver"), silver_id, policy)
    baseline = compute_baseline(inputs, policy)
    cutoff = 130
    perturbed_prices = {
        symbol: tuple(
            value * (3.0 if index > cutoff else 1.0) for index, value in enumerate(series)
        )
        for symbol, series in inputs.prices.items()
    }
    perturbed_volumes = {
        symbol: tuple(
            value * (7.0 if index > cutoff else 1.0) for index, value in enumerate(series)
        )
        for symbol, series in inputs.volumes.items()
    }
    perturbed = compute_baseline(
        replace(inputs, prices=perturbed_prices, volumes=perturbed_volumes), policy
    )
    for table_name in ("measures", "ranks", "states"):
        before = [row for row in getattr(baseline, table_name) if row["session_index"] <= cutoff]
        after = [row for row in getattr(perturbed, table_name) if row["session_index"] <= cutoff]
        assert before == after, table_name
    assert baseline.measures != perturbed.measures
    assert decision_timestamp(date(2026, 8, 28), policy) == datetime(2026, 8, 29, 1, 0, tzinfo=UTC)
    assert decision_timestamp(date(2026, 1, 15), policy) == datetime(2026, 1, 16, 2, 0, tzinfo=UTC)


def test_inputs_reject_policy_mismatch_and_broken_silver(
    synthetic_root: tuple[Path, str], tmp_path: Path
) -> None:
    root, silver_id = synthetic_root
    policy, _ = load_phase4_policy(root, expected_sha256=None)
    with pytest.raises(GoldInputError, match="failed verification"):
        load_gold_inputs(root, Path("data/silver"), "silver-absent", policy)
    document = policy.model_dump(mode="python")
    document["inputs"]["raw_snapshot_id"] = "snapshot-other"
    with pytest.raises(GoldInputError, match="parent is not"):
        load_gold_inputs(
            root, Path("data/silver"), silver_id, Phase4Policy.model_validate(document)
        )
    document = policy.model_dump(mode="python")
    document["inputs"]["raw_snapshot_manifest_sha256"] = "0" * 64
    with pytest.raises(GoldInputError, match="parent manifest hash"):
        load_gold_inputs(
            root, Path("data/silver"), silver_id, Phase4Policy.model_validate(document)
        )
    document = policy.model_dump(mode="python")
    document["calendar"]["session_count"] = 5
    with pytest.raises(GoldInputError, match="fixes 5"):
        load_gold_inputs(
            root, Path("data/silver"), silver_id, Phase4Policy.model_validate(document)
        )
    document = policy.model_dump(mode="python")
    document["calendar"]["last_session"] = "2026-08-27"
    with pytest.raises(GoldInputError, match="session window"):
        load_gold_inputs(
            root, Path("data/silver"), silver_id, Phase4Policy.model_validate(document)
        )
    document = policy.model_dump(mode="python")
    document["inputs"]["admission_labels"] = ["LATEST_REVISED_HISTORY"]
    with pytest.raises(GoldInputError, match="admission labels differ"):
        load_gold_inputs(
            root, Path("data/silver"), silver_id, Phase4Policy.model_validate(document)
        )


def test_original_baseline_rejects_later_snapshot_and_forged_extension_lineage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A later 401-session vintage can never enter the frozen 400-session baseline."""
    root = create_governed_root(tmp_path / "project")
    (root / "requirements.lock").write_bytes(b"synthetic lock\n")
    policy_path = root / POLICY_RELATIVE_PATH
    policy_path.parent.mkdir(parents=True, exist_ok=True)
    policy_path.write_bytes((AUTHORIZED_ROOT / POLICY_RELATIVE_PATH).read_bytes())

    sessions = tuple(
        session.session_date for session in xnys_sessions(date(2025, 1, 27), date(2026, 8, 31))
    )
    assert len(sessions) == 401
    later_retrieval_started = datetime(2026, 9, 1, 1, 0, tzinfo=UTC)
    later_retrieval = datetime(2026, 9, 1, 1, 1, tzinfo=UTC)
    later_evaluated = datetime(2026, 9, 1, 1, 2, tzinfo=UTC)
    monkeypatch.setattr(silver_test_module, "RETRIEVAL_STARTED", later_retrieval_started)
    monkeypatch.setattr(silver_test_module, "RETRIEVAL_TIME", later_retrieval)
    monkeypatch.setattr(silver_test_module, "EVALUATED_AT", later_evaluated)
    documents = {
        symbol: chart_document(symbol, sessions, growth=GROWTH[symbol])
        for symbol in CORE_UNIVERSE_SYMBOLS
    }
    publish_synthetic_raw_snapshot(
        root,
        symbols=CORE_UNIVERSE_SYMBOLS,
        session_dates=sessions,
        documents=documents,
    )
    settings = synthetic_settings(root)
    silver = build_silver_snapshot(
        settings,
        RAW_SNAPSHOT_ID,
        code_identity="synthetic-later-vintage",
        clock=Clock(datetime(2026, 9, 8, tzinfo=UTC)),
    )

    gold_root = root / "data/gold"
    before = tuple(gold_root.iterdir()) if gold_root.exists() else ()
    with pytest.raises(GoldInputError, match="parent is not the policy's raw snapshot"):
        build_gold_run(
            settings,
            silver.snapshot_id,
            code_identity="synthetic-gold",
            clock=Clock(datetime(2026, 9, 8, 1, tzinfo=UTC)),
        )
    assert (tuple(gold_root.iterdir()) if gold_root.exists() else ()) == before

    # Even a forged manifest that copies the original lineage cannot smuggle the
    # later session into the frozen baseline; the independently fixed calendar
    # boundary rejects it before any gold artifact is created.
    manifest_path = (
        silver.directory / SILVER_MANIFEST_DIRECTORY_NAME / SILVER_SNAPSHOT_MANIFEST_NAME
    )
    manifest, _ = load_silver_snapshot_manifest(manifest_path, root)
    frozen_policy = real_policy()
    forged = manifest.model_copy(
        update={
            "parent_snapshot_id": frozen_policy.inputs.raw_snapshot_id,
            "parent_snapshot_manifest_sha256": (frozen_policy.inputs.raw_snapshot_manifest_sha256),
        }
    )
    manifest_path.write_bytes(canonical_silver_manifest_bytes(forged))
    with pytest.raises(GoldInputError, match="has 401 sessions; the policy fixes 400"):
        build_gold_run(
            settings,
            silver.snapshot_id,
            code_identity="synthetic-gold",
            clock=Clock(datetime(2026, 9, 8, 2, tzinfo=UTC)),
        )
    assert (tuple(gold_root.iterdir()) if gold_root.exists() else ()) == before


def test_gold_manifest_model_and_verification_findings(synthetic_root: tuple[Path, str]) -> None:
    root, silver_id = synthetic_root
    settings = synthetic_settings(root)
    result = build_gold_run(
        settings,
        silver_id,
        code_identity="synthetic",
        clock=Clock(datetime(2026, 9, 9, tzinfo=UTC)),
        policy_sha256=None,
    )
    manifest, _ = load_gold_manifest(result.manifest_path, root)
    canonical = canonical_gold_manifest_bytes(manifest)
    assert parse_gold_manifest(canonical) == manifest
    with pytest.raises(GoldManifestError, match="not canonical"):
        parse_gold_manifest(canonical + b" ")
    with pytest.raises(GoldManifestError, match="invalid"):
        parse_gold_manifest(b'{"schema_version": "other"}')
    with pytest.raises(GoldManifestError, match="could not be read"):
        load_gold_manifest(result.directory / "manifests" / "absent.json", root)
    artifact = manifest.artifacts[0]
    with pytest.raises(ValueError, match="every kind"):
        GoldRunManifest.model_validate(
            manifest.model_dump(mode="python") | {"artifacts": (artifact,)}
        )
    doubled = manifest.model_dump(mode="python") | {
        "artifacts": (
            *manifest.artifacts[:4],
            manifest.artifacts[3].model_copy(update={"kind": "handoffs"}),
        )
    }
    with pytest.raises(ValueError, match="unique"):
        GoldRunManifest.model_validate(doubled)
    with pytest.raises(ValueError, match="precedes its start"):
        GoldRunManifest.model_validate(
            manifest.model_dump(mode="python")
            | {"created_at": manifest.started_at - timedelta(days=1)}
        )
    with pytest.raises(ValueError, match="exceed"):
        GoldRunManifest.model_validate(
            manifest.model_dump(mode="python") | {"evaluable_session_count": 999}
        )
    for bad_path in ("data/silver/x/y.parquet", "/abs.parquet", "data/gold/only.parquet"):
        with pytest.raises(ValueError, match="gold artifact"):
            GoldArtifact.model_validate(artifact.model_dump(mode="python") | {"path": bad_path})

    absent = verify_gold_run(root, Path("data/gold"), "gold-absent")
    assert absent.status == "FAIL" and "could not be read" in absent.findings[0]
    foreign = result.directory.parent / "gold-foreign"
    shutil.copytree(result.directory, foreign)
    assert "different run" in verify_gold_run(root, Path("data/gold"), "gold-foreign").findings[0]
    shutil.rmtree(foreign)
    measures_path = result.directory / "measures.parquet"
    original = measures_path.read_bytes()
    measures_path.write_bytes(original + b"\0")
    drift = verify_gold_run(root, Path("data/gold"), result.run_id)
    assert drift.status == "FAIL" and "recorded identity" in drift.findings[0]
    measures_path.unlink()
    missing = verify_gold_run(root, Path("data/gold"), result.run_id)
    assert "could not be read safely" in missing.findings[0]
    assert GoldVerification("r", "PASS", 5, ()).as_dict()["findings"] == []
    shutil.rmtree(result.directory)


def test_doctor_admits_only_manifested_gold_artifacts(synthetic_root: tuple[Path, str]) -> None:
    root, silver_id = synthetic_root
    (root / "data/warehouse").mkdir(parents=True, exist_ok=True)
    if not (root / "data/warehouse/mrie.duckdb").exists():
        migrate_database(root / "data/warehouse/mrie.duckdb", root)
    settings = synthetic_settings(root)
    result = build_gold_run(
        settings,
        silver_id,
        code_identity="synthetic",
        clock=Clock(datetime(2026, 9, 10, tzinfo=UTC)),
        policy_sha256=None,
    )

    def scope_status() -> CheckStatus:
        checks = {check.identifier: check for check in collect_checks(root)}
        return checks["data.scope"].status

    assert scope_status() == CheckStatus.PASS
    stray = root / "data/gold/stray.parquet"
    stray.write_bytes(b"stray")
    assert scope_status() == CheckStatus.FAIL
    stray.unlink()
    ranks_path = result.directory / "ranks.parquet"
    original = ranks_path.read_bytes()
    ranks_path.write_bytes(original + b"\0")
    assert scope_status() == CheckStatus.FAIL
    ranks_path.write_bytes(original)
    assert scope_status() == CheckStatus.PASS
    shutil.rmtree(result.directory)


def test_cli_gold_build_and_verify(
    synthetic_root: tuple[Path, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root, silver_id = synthetic_root
    settings = synthetic_settings(root)
    inspection_modes: list[bool] = []

    def synthetic_loader(
        *,
        explicit: dict[str, object] | None = None,
        inspect_source_storage: bool = True,
    ) -> object:
        inspection_modes.append(inspect_source_storage)
        return settings

    monkeypatch.setattr("mrie.cli.load_settings", synthetic_loader)
    monkeypatch.setattr("mrie.silver.publish.code_identity_from_git", lambda _root: "synthetic")
    monkeypatch.setattr("mrie.gold.publish.PHASE4_POLICY_V1_SHA256", None)
    import mrie.gold.publish as gold_publish

    real_build = gold_publish.build_gold_run

    def unpinned_build(*args: object, **kwargs: object) -> object:
        kwargs["policy_sha256"] = None
        kwargs.setdefault("clock", Clock(datetime(2026, 9, 11, tzinfo=UTC)))
        return real_build(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(gold_publish, "build_gold_run", unpinned_build)
    built = RUNNER.invoke(app, ["gold", "build", "--silver", silver_id])
    assert built.exit_code == 0, built.output
    assert "Gold run complete: run=gold-exp-phase4-baseline-v1-20260911t000000z" in built.stdout
    run_id = "gold-exp-phase4-baseline-v1-20260911t000000z"
    verified = RUNNER.invoke(app, ["gold", "verify", "--run", run_id, "--json"])
    assert verified.exit_code == 0, verified.output
    assert json.loads(verified.stdout)["status"] == "PASS"
    human = RUNNER.invoke(app, ["gold", "verify", "--run", run_id])
    assert human.exit_code == 0 and "MRIE gold verify: PASS" in human.stdout
    missing = RUNNER.invoke(app, ["gold", "verify", "--run", "gold-absent"])
    assert missing.exit_code == 1 and "[FINDING]" in missing.stdout
    again = RUNNER.invoke(app, ["gold", "build", "--silver", silver_id])
    assert again.exit_code == 2 and "already exists" in again.stderr
    assert inspection_modes == [False, False, False, False, False]

    def failing_loader(
        *,
        explicit: dict[str, object] | None = None,
        inspect_source_storage: bool = True,
    ) -> object:
        raise MrieError("injected settings failure")

    monkeypatch.setattr("mrie.cli.load_settings", failing_loader)
    assert RUNNER.invoke(app, ["gold", "verify", "--run", "x"]).exit_code == 2
    assert RUNNER.invoke(app, ["gold", "build", "--silver", "x"]).exit_code == 2
    shutil.rmtree(root / "data/gold" / run_id)
