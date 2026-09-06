"""Synthetic-only tests for identity-bound, non-recursive cleanup planning."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from mrie.sealed_evidence.cleanup import (
    AtomicMutationOutcome,
    AtomicMutationResult,
    AttachmentCleanupTarget,
    CleanupConflictError,
    CleanupExecutionResult,
    CleanupJournalEntry,
    CleanupJournalRecord,
    CleanupJournalWriteOutcome,
    CleanupJournalWriteResult,
    CleanupObservation,
    CleanupObserver,
    CleanupOutcome,
    CleanupPlanDisposition,
    CleanupReason,
    CleanupRequest,
    CleanupStepKind,
    CleanupTarget,
    CleanupTargetObservation,
    DirectoryCleanupTarget,
    DirectoryMember,
    DirectoryMemberKind,
    FileCleanupTarget,
    MountCleanupTarget,
    ProcessCleanupTarget,
    RetainedCleanupObservation,
    RetainedTargetGuard,
    cleanup_journal_record_sha256,
    execute_cleanup,
    observation_sha256,
    plan_cleanup,
    retained_guard_sha256,
)

_RUN_ID = "synthetic-cleanup-run-1"
_ROOT = r"C:\Projects\Market Rotation Intelligence Engine\data\quarantine\sealed-storage-synthetic\synthetic-cleanup-run-1"
_MOUNT_PATH = f"{_ROOT}\\mount"
_IMAGE_PATH = f"{_ROOT}\\image.vhdx"
_LEAF_PATH = f"{_ROOT}\\evidence.txt"
_CREATED_AT = datetime(2026, 9, 1, 12, 30, tzinfo=UTC)
_A = "A" * 64
_B = "B" * 64
_C = "C" * 64
_D = "D" * 64
_E = "E" * 64


class _MemoryJournal:
    def __init__(self) -> None:
        self.records: dict[str, CleanupJournalRecord] = {}

    def read(self, key: str) -> CleanupJournalEntry | None:
        record = self.records.get(key)
        if record is None:
            return None
        return CleanupJournalEntry(
            key=key,
            record=record,
            record_sha256=cleanup_journal_record_sha256(record),
        )

    def create_once(
        self,
        *,
        key: str,
        record: CleanupJournalRecord,
        record_sha256: str,
    ) -> CleanupJournalWriteResult:
        existing = self.records.get(key)
        if existing is None:
            self.records[key] = record
            outcome = CleanupJournalWriteOutcome.CREATED
            observed_sha256 = record_sha256
        else:
            observed_sha256 = cleanup_journal_record_sha256(existing)
            outcome = (
                CleanupJournalWriteOutcome.EXACT_ALREADY_PRESENT
                if existing == record and observed_sha256 == record_sha256
                else CleanupJournalWriteOutcome.CONFLICT
            )
        return CleanupJournalWriteResult(
            key=key,
            requested_sha256=record_sha256,
            observed_sha256=observed_sha256,
            outcome=outcome,
        )


def _scope() -> tuple[CleanupTarget, ...]:
    image = FileCleanupTarget(
        target_id="file-image",
        lexical_root_path=_ROOT,
        lexical_path=_IMAGE_PATH,
        root_identity="volume-1:root-1",
        file_identity="volume-1:file-image-1",
        byte_count=8_388_608,
        sha256=_A,
        owner_sid="S-1-5-21-synthetic-owner",
        dacl_sha256=_B,
    )
    leaf = FileCleanupTarget(
        target_id="file-leaf",
        lexical_root_path=_ROOT,
        lexical_path=_LEAF_PATH,
        root_identity="volume-1:root-1",
        file_identity="volume-1:file-leaf-1",
        byte_count=18,
        sha256=_C,
        owner_sid="S-1-5-21-synthetic-owner",
        dacl_sha256=_B,
    )
    mount_directory = DirectoryCleanupTarget(
        target_id="directory-mount",
        lexical_root_path=_ROOT,
        lexical_path=_MOUNT_PATH,
        root_identity="volume-1:root-1",
        directory_identity="volume-1:directory-mount-1",
        immediate_members=(),
    )
    root = DirectoryCleanupTarget(
        target_id="directory-root",
        lexical_root_path=_ROOT,
        lexical_path=_ROOT,
        root_identity="volume-1:root-1",
        directory_identity="volume-1:root-1",
        immediate_members=(
            DirectoryMember(
                target_id=leaf.target_id,
                name="evidence.txt",
                kind=DirectoryMemberKind.FILE,
                member_identity=leaf.file_identity,
            ),
            DirectoryMember(
                target_id=image.target_id,
                name="image.vhdx",
                kind=DirectoryMemberKind.FILE,
                member_identity=image.file_identity,
            ),
            DirectoryMember(
                target_id=mount_directory.target_id,
                name="mount",
                kind=DirectoryMemberKind.DIRECTORY,
                member_identity=mount_directory.directory_identity,
            ),
        ),
    )
    attachment = AttachmentCleanupTarget(
        target_id="attachment-image",
        image_identity="synthetic-image-1",
        image_file_identity=image.file_identity,
        image_sha256=image.sha256,
        disk_identity="synthetic-disk-1",
        storage_dependency_identities=("storage-controller-1", "storage-device-1"),
    )
    mount = MountCleanupTarget(
        target_id="mount-volume",
        lexical_parent_path=_ROOT,
        lexical_mount_path=_MOUNT_PATH,
        parent_identity=root.directory_identity,
        mount_identity=mount_directory.directory_identity,
        volume_identity="synthetic-volume-guid-1",
        disk_identity=attachment.disk_identity,
        image_identity=attachment.image_identity,
    )
    process = ProcessCleanupTarget(
        target_id="process-child",
        pid=4242,
        creation_time=_CREATED_AT,
        executable_path=r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
        executable_sha256=_D,
        command=("powershell.exe", "-NoProfile", "synthetic-child"),
        run_id=_RUN_ID,
        nonce="synthetic-nonce-1",
    )
    return tuple(
        sorted(
            (attachment, mount_directory, root, image, leaf, mount, process),
            key=lambda target: target.target_id,
        )
    )


class _MemoryHost:
    def __init__(self, targets: tuple[CleanupTarget, ...]) -> None:
        self.run_id = _RUN_ID
        self.actual: dict[str, CleanupTarget | None] = {
            target.target_id: target for target in targets
        }
        self.reparse: set[str] = set()
        self.observe_calls = 0
        self.release_calls = 0

    def observe(self, targets: tuple[CleanupTarget, ...]) -> CleanupObservation:
        self.observe_calls += 1
        return CleanupObservation(
            run_id=self.run_id,
            targets=tuple(
                CleanupTargetObservation(
                    target_id=target.target_id,
                    present=self.actual[target.target_id] is not None,
                    observed_target=self.actual[target.target_id],
                    unexpected_reparse=target.target_id in self.reparse,
                )
                for target in targets
            ),
        )

    def observe_retained(
        self,
        targets: tuple[CleanupTarget, ...],
    ) -> RetainedCleanupObservation:
        observation = self.observe(targets)
        digest = observation_sha256(observation)
        return RetainedCleanupObservation(
            observation=observation,
            guards=tuple(
                RetainedTargetGuard(
                    target_id=item.target_id,
                    target=item.observed_target,
                    observation_sha256=digest,
                    handle_identity=f"retained-handle:{item.target_id}",
                    guard_nonce=f"guard-{self.observe_calls}-{item.target_id}",
                )
                for item in observation.targets
                if item.present and not item.unexpected_reparse and item.observed_target is not None
            ),
        )

    def release_retained(self, retained: RetainedCleanupObservation) -> None:
        assert type(retained) is RetainedCleanupObservation
        self.release_calls += 1

    def remove_exact(self, target: CleanupTarget) -> None:
        assert self.actual[target.target_id] == target
        self.actual[target.target_id] = None
        if isinstance(target, (FileCleanupTarget, DirectoryCleanupTarget)):
            for target_id, actual in tuple(self.actual.items()):
                if type(actual) is DirectoryCleanupTarget:
                    retained = tuple(
                        member
                        for member in actual.immediate_members
                        if member.target_id != target.target_id
                    )
                    self.actual[target_id] = replace(actual, immediate_members=retained)


class _ExactExecutor:
    def __init__(
        self,
        host: _MemoryHost,
        *,
        after_mutation: Callable[[CleanupTarget], None] | None = None,
        fail_on: CleanupStepKind | None = None,
    ) -> None:
        self.host = host
        self.after_mutation = after_mutation
        self.fail_on = fail_on
        self.events: list[tuple[CleanupStepKind, str]] = []
        self.journal = _MemoryJournal()

    def _run(self, kind: CleanupStepKind, target: CleanupTarget) -> None:
        if self.fail_on is kind:
            raise RuntimeError("synthetic executor failure")
        if kind is CleanupStepKind.REMOVE_EMPTY_DIRECTORY:
            assert type(target) is DirectoryCleanupTarget
            assert target.immediate_members == ()
        self.events.append((kind, target.target_id))
        self.host.remove_exact(target)
        if self.after_mutation is not None:
            self.after_mutation(target)

    def _compare(
        self,
        *,
        kind: CleanupStepKind,
        guard: RetainedTargetGuard,
        operation_id: str,
        step_id: str,
        expected_guard_sha256: str,
    ) -> AtomicMutationResult:
        assert retained_guard_sha256(guard) == expected_guard_sha256
        self._run(kind, guard.target)
        return AtomicMutationResult(
            operation_id=operation_id,
            step_id=step_id,
            expected_guard_sha256=expected_guard_sha256,
            outcome=AtomicMutationOutcome.APPLIED,
        )

    def compare_and_stop_process(self, **kwargs: RetainedTargetGuard | str) -> AtomicMutationResult:
        return self._compare(kind=CleanupStepKind.STOP_PROCESS, **kwargs)  # type: ignore[arg-type]

    def compare_and_remove_mount(self, **kwargs: RetainedTargetGuard | str) -> AtomicMutationResult:
        return self._compare(kind=CleanupStepKind.REMOVE_MOUNT, **kwargs)  # type: ignore[arg-type]

    def compare_and_detach_image(self, **kwargs: RetainedTargetGuard | str) -> AtomicMutationResult:
        return self._compare(kind=CleanupStepKind.DETACH_IMAGE, **kwargs)  # type: ignore[arg-type]

    def compare_and_delete_file(self, **kwargs: RetainedTargetGuard | str) -> AtomicMutationResult:
        return self._compare(kind=CleanupStepKind.DELETE_FILE, **kwargs)  # type: ignore[arg-type]

    def compare_and_remove_empty_directory(
        self, **kwargs: RetainedTargetGuard | str
    ) -> AtomicMutationResult:
        return self._compare(
            kind=CleanupStepKind.REMOVE_EMPTY_DIRECTORY,
            **kwargs,  # type: ignore[arg-type]
        )


def _request(
    host: _MemoryHost,
    targets: tuple[CleanupTarget, ...],
    *,
    operation_id: str = "cleanup-operation-1",
) -> CleanupRequest:
    observation = host.observe(targets)
    return CleanupRequest(
        operation_id=operation_id,
        run_id=_RUN_ID,
        targets=targets,
        expected_observation_sha256=observation_sha256(observation),
    )


def _target(
    targets: tuple[CleanupTarget, ...],
    target_id: str,
) -> CleanupTarget:
    return next(target for target in targets if target.target_id == target_id)


def _execute(
    *,
    request: CleanupRequest,
    observer: CleanupObserver,
    executor: _ExactExecutor,
    existing_result: CleanupExecutionResult | None = None,
) -> CleanupExecutionResult:
    return execute_cleanup(
        request=request,
        observer=observer,
        executor=executor,
        journal=executor.journal,
        existing_result=existing_result,
    )


def test_exact_cleanup_orders_every_identity_bound_nonrecursive_primitive() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    executor = _ExactExecutor(host)

    plan = plan_cleanup(request, host.observe(targets))
    result = _execute(request=request, observer=host, executor=executor)

    expected_events = [
        (CleanupStepKind.STOP_PROCESS, "process-child"),
        (CleanupStepKind.REMOVE_MOUNT, "mount-volume"),
        (CleanupStepKind.DETACH_IMAGE, "attachment-image"),
        (CleanupStepKind.DELETE_FILE, "file-leaf"),
        (CleanupStepKind.DELETE_FILE, "file-image"),
        (CleanupStepKind.REMOVE_EMPTY_DIRECTORY, "directory-mount"),
        (CleanupStepKind.REMOVE_EMPTY_DIRECTORY, "directory-root"),
    ]
    assert plan.disposition is CleanupPlanDisposition.READY
    assert [(step.kind, step.target.target_id) for step in plan.steps] == expected_events
    assert executor.events == expected_events
    assert result.outcome is CleanupOutcome.COMPLETED
    assert len(result.completed_step_ids) == len(expected_events)
    assert result.preserved is False
    assert result.quarantine_required is False
    assert all(value is None for value in host.actual.values())
    assert not hasattr(executor, "remove_tree")
    assert not hasattr(executor, "delete_path")
    assert not hasattr(executor, "kill_pid")


def test_request_compares_the_one_expected_observation_digest() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    exact = host.observe(targets)
    request = CleanupRequest(
        operation_id="cleanup-operation-1",
        run_id=_RUN_ID,
        targets=targets,
        expected_observation_sha256=_E,
    )
    executor = _ExactExecutor(host)

    plan = plan_cleanup(request, exact)
    result = _execute(request=request, observer=host, executor=executor)

    assert plan.disposition is CleanupPlanDisposition.PRESERVE_AND_QUARANTINE
    assert plan.reason is CleanupReason.OBSERVATION_DIGEST_MISMATCH
    assert result.outcome is CleanupOutcome.PRESERVED_QUARANTINED
    assert result.reason is CleanupReason.OBSERVATION_DIGEST_MISMATCH
    assert result.completed_step_ids == ()
    assert result.preserved is True
    assert result.quarantine_required is True
    assert executor.events == []


def test_directory_member_drift_preserves_every_target_and_requires_quarantine() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    root = _target(targets, "directory-root")
    assert type(root) is DirectoryCleanupTarget
    host.actual[root.target_id] = replace(root, immediate_members=root.immediate_members[:-1])
    executor = _ExactExecutor(host)

    result = _execute(request=request, observer=host, executor=executor)

    assert result.outcome is CleanupOutcome.PRESERVED_QUARANTINED
    assert result.reason is CleanupReason.MEMBER_DRIFT
    assert result.completed_step_ids == ()
    assert executor.events == []


def test_unexpected_reparse_preserves_every_target_and_requires_quarantine() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    host.reparse.add("file-leaf")
    executor = _ExactExecutor(host)

    result = _execute(request=request, observer=host, executor=executor)

    assert result.reason is CleanupReason.REPARSE_DRIFT
    assert result.completed_step_ids == ()
    assert executor.events == []


def test_pid_reuse_or_process_identity_drift_never_terminates_the_process() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    process = _target(targets, "process-child")
    assert type(process) is ProcessCleanupTarget
    host.actual[process.target_id] = replace(
        process,
        creation_time=datetime(2026, 9, 1, 12, 31, tzinfo=UTC),
        nonce="different-process-nonce",
    )
    executor = _ExactExecutor(host)

    result = _execute(request=request, observer=host, executor=executor)

    assert result.reason is CleanupReason.PROCESS_DRIFT
    assert result.completed_step_ids == ()
    assert executor.events == []


def test_mount_binding_drift_never_removes_the_mount() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    mount = _target(targets, "mount-volume")
    assert type(mount) is MountCleanupTarget
    host.actual[mount.target_id] = replace(mount, volume_identity="different-volume")
    executor = _ExactExecutor(host)

    result = _execute(request=request, observer=host, executor=executor)

    assert result.reason is CleanupReason.MOUNT_DRIFT
    assert result.completed_step_ids == ()
    assert executor.events == []


def test_execution_stops_immediately_when_drift_appears_between_steps() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    mount = _target(targets, "mount-volume")
    assert type(mount) is MountCleanupTarget

    def drift_after_process(target: CleanupTarget) -> None:
        if type(target) is ProcessCleanupTarget:
            host.actual[mount.target_id] = replace(mount, disk_identity="different-disk")

    executor = _ExactExecutor(host, after_mutation=drift_after_process)
    result = _execute(request=request, observer=host, executor=executor)

    assert result.outcome is CleanupOutcome.PRESERVED_QUARANTINED
    assert result.reason is CleanupReason.MOUNT_DRIFT
    # The mutation ran, but unrelated drift appeared before exact post-step
    # reconciliation, so no durable completion may be claimed.
    assert result.completed_step_ids == ()
    assert executor.events == [(CleanupStepKind.STOP_PROCESS, "process-child")]
    assert host.actual["mount-volume"] is not None
    assert result.preserved is True
    assert result.quarantine_required is True


def test_exact_operation_result_is_idempotent_without_repeating_mutation() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    executor = _ExactExecutor(host)
    first = _execute(request=request, observer=host, executor=executor)
    calls = host.observe_calls
    events = tuple(executor.events)

    repeated = _execute(
        request=request,
        observer=host,
        executor=executor,
        existing_result=first,
    )

    assert repeated.idempotent is True
    assert repeated.outcome is CleanupOutcome.COMPLETED
    assert repeated.completed_step_ids == first.completed_step_ids
    assert host.observe_calls == calls + 1
    assert tuple(executor.events) == events


def test_reused_operation_id_with_different_request_bytes_is_a_conflict() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    executor = _ExactExecutor(host)
    first = _execute(request=request, observer=host, executor=executor)
    conflicting = replace(request, expected_observation_sha256=_E)

    with pytest.raises(CleanupConflictError, match="canonical identity"):
        _execute(
            request=conflicting,
            observer=host,
            executor=executor,
            existing_result=first,
        )


def test_unjournaled_quarantine_cannot_be_asserted_as_durable_replay() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    host.reparse.add("file-image")
    executor = _ExactExecutor(host)
    first = _execute(request=request, observer=host, executor=executor)
    assert first.outcome is CleanupOutcome.PRESERVED_QUARANTINED
    assert first.reason is CleanupReason.REPARSE_DRIFT

    with pytest.raises(CleanupConflictError, match="durable terminal record"):
        _execute(
            request=request,
            observer=host,
            executor=executor,
            existing_result=first,
        )
    assert executor.events == []


def test_directory_inventory_cannot_hide_a_target_for_recursive_cleanup() -> None:
    targets = _scope()
    root = _target(targets, "directory-root")
    assert type(root) is DirectoryCleanupTarget
    incomplete_root = replace(
        root,
        immediate_members=tuple(
            member for member in root.immediate_members if member.target_id != "file-leaf"
        ),
    )
    incomplete = tuple(
        sorted(
            (
                incomplete_root if target.target_id == incomplete_root.target_id else target
                for target in targets
            ),
            key=lambda target: target.target_id,
        )
    )

    with pytest.raises(ValueError, match="omitted"):
        CleanupRequest(
            operation_id="cleanup-operation-1",
            run_id=_RUN_ID,
            targets=incomplete,
            expected_observation_sha256=_A,
        )


@pytest.mark.parametrize(
    "invalid_name",
    ("*", "bad?name", "trailing.", "trailing ", "CON", "LPT1.txt"),
)
def test_directory_member_rejects_ambiguous_windows_names(invalid_name: str) -> None:
    targets = _scope()
    root = _target(targets, "directory-root")
    assert type(root) is DirectoryCleanupTarget

    with pytest.raises(ValueError, match="Windows"):
        replace(root.immediate_members[0], name=invalid_name)


def test_directory_member_name_must_bind_the_child_basename() -> None:
    targets = _scope()
    root = _target(targets, "directory-root")
    assert type(root) is DirectoryCleanupTarget
    renamed_member = replace(root.immediate_members[0], name="unrelated.txt")
    changed_root = replace(
        root,
        immediate_members=tuple(
            sorted(
                (renamed_member, *root.immediate_members[1:]),
                key=lambda member: (member.name.casefold(), member.target_id),
            )
        ),
    )
    changed_targets = tuple(
        changed_root if target.target_id == root.target_id else target for target in targets
    )

    with pytest.raises(ValueError, match="target basename"):
        CleanupRequest(
            operation_id="cleanup-operation-1",
            run_id=_RUN_ID,
            targets=changed_targets,
            expected_observation_sha256=_A,
        )


def test_pathname_only_and_pid_only_records_are_rejected() -> None:
    targets = _scope()
    file_target = _target(targets, "file-leaf")
    process = _target(targets, "process-child")
    assert type(file_target) is FileCleanupTarget
    assert type(process) is ProcessCleanupTarget

    with pytest.raises(ValueError, match="root filesystem identity"):
        replace(file_target, root_identity="")
    with pytest.raises(ValueError, match="content digest"):
        replace(file_target, sha256="")
    with pytest.raises(ValueError, match="creation time"):
        replace(process, creation_time=datetime(2026, 9, 1, 12, 30))
    with pytest.raises(ValueError, match="executable digest"):
        replace(process, executable_sha256="")
    with pytest.raises(ValueError, match="process nonce"):
        replace(process, nonce="")


def test_attachment_and_mount_require_complete_read_only_identity_chains() -> None:
    targets = _scope()
    attachment = _target(targets, "attachment-image")
    mount = _target(targets, "mount-volume")
    assert type(attachment) is AttachmentCleanupTarget
    assert type(mount) is MountCleanupTarget

    with pytest.raises(ValueError, match="read-only"):
        replace(attachment, read_only=False)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="dependency chain"):
        replace(attachment, storage_dependency_identities=())
    with pytest.raises(ValueError, match="immediate child"):
        replace(mount, lexical_mount_path=f"{_ROOT}\\other\\mount")


class _UnavailableObserver:
    def observe_retained(self, targets: tuple[CleanupTarget, ...]) -> RetainedCleanupObservation:
        del targets
        raise OSError("synthetic observation unavailable")

    def release_retained(self, retained: RetainedCleanupObservation) -> None:
        del retained


def test_observation_failure_preserves_and_quarantines_without_mutation() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    executor = _ExactExecutor(host)

    result = _execute(
        request=request,
        observer=_UnavailableObserver(),
        executor=executor,
    )

    assert result.reason is CleanupReason.OBSERVATION_UNAVAILABLE
    assert result.completed_step_ids == ()
    assert executor.events == []


def test_executor_failure_stops_before_later_mutations_and_quarantines() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    executor = _ExactExecutor(host, fail_on=CleanupStepKind.REMOVE_MOUNT)

    result = _execute(request=request, observer=host, executor=executor)

    assert result.outcome is CleanupOutcome.PRESERVED_QUARANTINED
    assert result.reason is CleanupReason.EXECUTOR_FAILURE
    assert len(result.completed_step_ids) == 1
    assert executor.events == [(CleanupStepKind.STOP_PROCESS, "process-child")]
    assert host.actual["mount-volume"] is not None


def test_observation_digest_is_deterministic_and_binds_reparse_state() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    first = host.observe(targets)
    second = host.observe(targets)
    assert observation_sha256(first) == observation_sha256(second)

    host.reparse.add("directory-root")
    changed = host.observe(targets)
    assert observation_sha256(first) != observation_sha256(changed)


def test_existing_result_must_belong_to_the_same_operation() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    executor = _ExactExecutor(host)
    first = _execute(request=request, observer=host, executor=executor)
    foreign: CleanupExecutionResult = replace(first, operation_id="another-cleanup-operation")

    with pytest.raises(CleanupConflictError, match="canonical identity"):
        _execute(
            request=request,
            observer=host,
            executor=executor,
            existing_result=foreign,
        )


def test_terminal_record_with_missing_step_evidence_never_repeats_mutation() -> None:
    targets = _scope()
    host = _MemoryHost(targets)
    request = _request(host, targets)
    executor = _ExactExecutor(host)
    first = _execute(request=request, observer=host, executor=executor)
    assert first.outcome is CleanupOutcome.COMPLETED

    for key in tuple(executor.journal.records):
        if "/steps/" in key:
            del executor.journal.records[key]
    host.actual = {target.target_id: target for target in targets}
    executor.events.clear()

    replay = _execute(
        request=request,
        observer=host,
        executor=executor,
        existing_result=first,
    )

    assert replay.outcome is CleanupOutcome.PRESERVED_QUARANTINED
    assert replay.reason is CleanupReason.JOURNAL_CONFLICT
    assert replay.completed_step_ids == ()
    assert executor.events == []
