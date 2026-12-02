"""Provisional V1 releases are immutable references, never final approvals."""
from uuid import uuid4
from sqlalchemy import select,update
from . import models as m
from .db import revision,audit
from .domain import Conflict
from .repository import require


def latest(s,month_id):
    return s.scalar(select(m.V1Publication).where(m.V1Publication.month_id==month_id).order_by(m.V1Publication.published_at.desc()))


def selected_version(s,row,kind,published=False):
    if kind=='V0':return row.v0_id
    if kind=='V1' and published:
        publication=latest(s,row.month_id)
        if not publication:raise ValueError('Chưa có V1 công bố dự kiến.')
        return publication.version_id
    return row.v1_id


def publish(service,month_id,payload):
    from .business import lifecycle,frame,check_grid
    from .serialization import row_dict
    with service.sessions.begin() as s:
        # Publishing is metadata only; do not invalidate a still-current draft
        # by incrementing its input revision just for making it visible.
        s.execute(update(m.State).where(m.State.id==1).values(revision=m.State.revision))
        if revision(s)!=payload.revision:raise Conflict('Dữ liệu đã đổi; tải lại trước khi công bố dự kiến.')
        if s.scalar(select(m.SolverRun.id).where(m.SolverRun.status.in_(['QUEUED','RUNNING','CANCELLING'])).limit(1)):
            raise Conflict('Đợi REPAIR hoàn tất trước khi công bố dự kiến.')
        row=lifecycle(s,month_id)
        if row.approved_at:raise Conflict('V1 đã chốt. Công bố dự kiến chỉ dùng trước khi chốt V1.')
        if not row.v1_id:raise ValueError('Chạy REPAIR tạo V1 trước khi công bố dự kiến.')
        version=require(s,m.ScheduleVersion,row.v1_id)
        if version.proof.get('requires_repair'):raise Conflict('Chạy REPAIR sau khi mở lại V1 trước khi công bố.')
        if version.status!='DRAFT':raise Conflict('Cần bản V1 nháp hiện hành để công bố dự kiến.')
        if version.input_revision!=payload.revision:raise Conflict('Đầu vào đã đổi sau khi lập V1; chạy REPAIR trước khi công bố bản cập nhật.')
        data,prefs,codes,snap=frame(s,row,'V1')
        checked=check_grid(data,codes,prefs,snap.work_policy)
        if checked['report']['errors']:raise Conflict('V1 còn lỗi cứng; kiểm tra và REPAIR trước khi công bố dự kiến.')
        publication=s.scalar(select(m.V1Publication).where(m.V1Publication.month_id==month_id,m.V1Publication.version_id==version.id))
        if publication:return dict(revision=revision(s),publication=row_dict(publication),already_published=True)
        publication=m.V1Publication(id=str(uuid4()),month_id=month_id,version_id=version.id,input_revision=payload.revision)
        s.add(publication);s.flush()
        audit(s,'PUBLISH_V1_PRELIMINARY',month_id,dict(publication_id=publication.id,version_id=version.id,
            status='PRELIMINARY_NOT_FINAL',validation=checked['report']['verdict']))
        return dict(revision=revision(s),publication=row_dict(publication),validation=checked['report'])
