"""Reopen from official V1, with an archived V2 and compare-and-swap protection."""
from uuid import uuid4
from sqlalchemy import select, update
from . import models as m
from .db import audit, bump, revision
from .domain import Conflict, now
from .repository import require, codes_for, save_version, validation_for


def current(s, month_id):
    return s.scalar(select(m.V1Reopen).where(m.V1Reopen.month_id == month_id,
        m.V1Reopen.finalized_at.is_(None)))


def preview(service, month_id):
    from .schedule_sources import read_lifecycle, operational_codes
    with service.sessions() as s:
        row = read_lifecycle(s, month_id)
        if not row.approved_at:
            raise Conflict('V1 chưa chốt; bạn có thể REPAIR trực tiếp.')
        original = codes_for(s, row.v1_id)
        operational = operational_codes(s, month_id)
        return dict(revision=revision(s), expected_v1_id=row.v1_id,
            operational_revision=row.revision,
            changed_cells=sum(original.get(key) != value for key, value in operational.items()),
            approved_at=row.approved_at, approved_by=row.approved_by)


def reopen(service, month_id, payload):
    from .business import lifecycle, operational_codes
    with service.sessions.begin() as s:
        # Reserve the writer before reading pointers, including idempotent retries.
        s.execute(update(m.State).where(m.State.id == 1).values(revision=m.State.revision))
        row = lifecycle(s, month_id)
        recovery = current(s, month_id)
        if recovery and recovery.source_version_id == payload.expected_v1_id and recovery.old_operational_revision == payload.operational_revision:
            return dict(revision=revision(s), draft_version_id=row.v1_id, already_reopened=True)
        if not row.approved_at or row.v1_id != payload.expected_v1_id or row.revision != payload.operational_revision:
            raise Conflict('V1 hoặc V2 đã đổi; tải lại và xác nhận trên lịch mới nhất.')
        bump(s, payload.revision)
        if s.scalar(select(m.SolverRun.id).where(m.SolverRun.status.in_(['QUEUED','RUNNING','CANCELLING'])).limit(1)):
            raise Conflict('Đợi tiến trình lập lịch hoàn tất trước khi mở lại V1.')
        original = require(s, m.ScheduleVersion, row.v1_id)
        old_snap = require(s, m.InputSnapshot, original.snapshot_id)
        # Copy the recorded policy and inputs exactly. Actual REPAIR refreshes current inputs.
        snap = m.InputSnapshot(id=str(uuid4()), month_id=month_id, revision=revision(s),
            digest=old_snap.digest, payload=old_snap.payload, source_hashes=old_snap.source_hashes,
            work_policy=old_snap.work_policy)
        s.add(snap); s.flush()
        draft = save_version(s, month_id, snap, codes_for(s, original.id), validation_for(s, original.id),
            source='REOPEN_BASE', parent=original.id, proof={'requires_repair': True})
        recovery = m.V1Reopen(id=str(uuid4()), month_id=month_id, source_version_id=original.id,
            draft_version_id=draft.id, source_approved_at=row.approved_at, source_approved_by=row.approved_by,
            old_operational_revision=row.revision,
            operational_snapshot=[[i, str(d), c] for (i, d), c in sorted(operational_codes(s, month_id).items())])
        s.add(recovery); s.flush()
        row.v1_id = draft.id
        row.approved_at = row.approved_by = None
        row.revision += 1; row.updated_at = now()
        audit(s, 'REOPEN_V1_REPLACE_V2_ON_FINALIZATION', month_id,
            dict(recovery_id=recovery.id, source_version_id=original.id, draft_version_id=draft.id))
        return dict(revision=revision(s), draft_version_id=draft.id, operational_revision=row.revision)
