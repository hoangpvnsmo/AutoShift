"""Authoritative read-only schedule selection. No application-service imports."""
from datetime import date,timedelta
from sqlalchemy import select,and_,or_
from sqlalchemy.orm import Session
from . import models as m


def read_lifecycle(s, month_id):
    """Do not create business state just because someone views a month."""
    month=require(s,m.PlanningMonth,month_id)
    return s.get(m.BusinessSchedule,month_id) or m.BusinessSchedule(
        month_id=month_id,planning_month=month,revision=0,boundary_dirty=False)


def require(s: Session, model, key):
    obj = s.get(model, key)
    if obj is None:
        raise ValueError(f'Không tìm thấy {model.__tablename__}: {key}')
    return obj


def codes_for(s: Session, version_id: str) -> dict:
    require(s, m.ScheduleVersion, version_id)
    return {(a.employee_id, a.day): a.code for a in s.scalars(select(m.Assignment).where(m.Assignment.version_id == version_id))}


def version_frames(s,version_ids):
    """Read immutable versions, snapshots and grids in two queries."""
    ids=set(version_ids)-{None}
    if not ids:return {}
    rows=list(s.execute(select(m.ScheduleVersion,m.InputSnapshot).join(m.InputSnapshot,
        m.ScheduleVersion.snapshot_id==m.InputSnapshot.id).where(m.ScheduleVersion.id.in_(ids))))
    out={v.id:(v,snap,{}) for v,snap in rows}
    if set(out)!=ids:raise ValueError('Không tìm thấy đầy đủ phiên bản lịch được tham chiếu.')
    for a in s.scalars(select(m.Assignment).where(m.Assignment.version_id.in_(ids))):out[a.version_id][2][a.employee_id,a.day]=a.code
    return out


def hard_history_days(data):
    """Five days under current hard rules; the E05 quality window may need six."""
    from core.validation.transition_checks import transition_config
    return max(data.rules['max_consecutive_night_shifts'],data.rules['max_consecutive_shift_days'],transition_config(data).lookback)


def boundary_history(s, month, data):
    codes,source=boundary_codes(s,month)
    if source=='V2':
        row=require(s,m.BusinessSchedule,month.id)
        approved=codes_for(s,row.v1_id)
        first=date(data.year,data.month,1)
        # Older E05 context is official V1. Only the hard-rule tail is operational V2.
        return {key:(value if (first-key[1]).days<=hard_history_days(data) else approved.get(key,value)) for key,value in codes.items()}
    return codes


def operational_codes(s, month_id):
    return {(a.employee_id, a.day): a.code for a in s.scalars(select(m.OperationalAssignment).where(m.OperationalAssignment.month_id == month_id))}


def boundary_codes(s, month):
    row = s.get(m.BusinessSchedule, month.id)
    if row and row.approved_at:
        codes=operational_codes(s, month.id)
        return (codes, 'V2') if codes else (codes_for(s,row.v1_id),'V1')
    if row and row.v1_id:
        # Draft V1 is never an authoritative boundary.
        pass
    if month.current_version_id:
        return codes_for(s, month.current_version_id), 'LEGACY_OR_PLAN'
    return {}, 'MISSING'


def repair_reference(s, month):
    """Legacy current schedules remain operational anchors, without guessing V1 approval."""
    row=s.get(m.BusinessSchedule,month.id)
    if row and row.v0_id:
        plan=s.get(m.ScheduleVersion,row.v0_id)
        draft=s.get(m.ScheduleVersion,row.v1_id) if row.v1_id else None
        if plan and plan.source=='REPLAN' and (not draft or draft.input_revision<plan.input_revision):
            return plan.id,'V0_REPLAN'
    if row and row.v1_id:return row.v1_id,'V1_DRAFT'
    if month.current_version_id and month.current_version_id!=month.baseline_version_id:
        return month.current_version_id,'CURRENT_LEGACY'
    return (row.v0_id if row else None) or month.baseline_version_id or month.current_version_id,'V0'


def ledger_versions(s, year, active_month):
    """Approved prior V1 + future V0. Missing approvals are never guessed."""
    for month in s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.year==year).order_by(m.PlanningMonth.month)):
        row=s.get(m.BusinessSchedule,month.id)
        if month.month<active_month:
            vid=row.v1_id if row and row.approved_at else None
        else:
            vid=(row.v0_id if row else None) or month.baseline_version_id
        if vid: yield month,vid


def metric_context(s,year,kind,*,month=None):
    """Neighbor assignments for weekend hours; never mix operational swaps into V1 metrics."""
    kinds=(kind,) if isinstance(kind,str) else kind
    contexts={key:{} for key in kinds}
    query=select(m.PlanningMonth,m.BusinessSchedule).outerjoin(m.BusinessSchedule,m.BusinessSchedule.month_id==m.PlanningMonth.id)
    if month is None:query=query.where(m.PlanningMonth.year.between(year-1,year+1))
    else:
        from core.data.calendar_utils import month_days
        days=month_days(year,month)
        neighbors=(days[0]-timedelta(days=1),days[-1]+timedelta(days=1))
        query=query.where(or_(*(and_(m.PlanningMonth.year==d.year,m.PlanningMonth.month==d.month) for d in neighbors)))
    months=list(s.execute(query))
    ids=[vid for month,row in months for vid in (month.baseline_version_id,row.v1_id if row else None)]
    loaded=version_frames(s,ids)
    for key,known in contexts.items():
        for month,row in months:
            if key=='V2' and row and row.approved_at:
                known.update(operational_codes(s,month.id));continue
            vid=(row.v1_id if row and row.approved_at else None) if key=='APPROVED' else month.baseline_version_id
            if key=='FORECAST' and row and row.approved_at:vid=row.v1_id
            if vid:known.update(loaded[vid][2])
    return contexts[kind] if isinstance(kind,str) else contexts


def current_recovery(s, month_id):
    return s.scalar(select(m.V1Reopen).where(m.V1Reopen.month_id == month_id,
        m.V1Reopen.finalized_at.is_(None)))
