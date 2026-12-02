"""Separate input validity from the workspace compare-and-swap counter."""
from datetime import date,timedelta
from sqlalchemy import select
from core.data.calendar_utils import month_days
from . import models as m
from .domain import serialize,deserialize,digest,Conflict
from .db import revision
from .input_data import load_month,attach_overtime,current_overtime_policy
from .schedule_sources import require,boundary_codes,operational_codes
from .provenance import application_sources


KEY='input_dependencies'


def _data(s,month,prepared,frozen=False):
    row=s.get(m.BusinessSchedule,month.id)
    if frozen and row and row.approved_at:
        snap=require(s,m.InputSnapshot,require(s,m.ScheduleVersion,row.v1_id).snapshot_id)
        data,prefs=deserialize(snap.payload)
        return attach_overtime(s,data),prefs,snap.work_policy
    if month.id in prepared:return prepared[month.id]
    data,prefs=load_month(s,month.id)
    return data,prefs,require(s,m.RuleProfile,month.rule_profile_id).work_policy


def _hash_data(data,prefs,policy,*,history=True):
    raw=serialize(data,prefs)
    if not history:raw.pop('previous',None)
    return digest(dict(inputs=raw,work_policy=policy))


def capture(s,month_ids,*,include_year=False,frozen_months=(),prepared=None):
    ids=sorted(set(month_ids));prepared=prepared or {};frozen=set(frozen_months);components={};years=set()
    for mid in ids:
        month=require(s,m.PlanningMonth,mid);years.add(month.year);row=s.get(m.BusinessSchedule,mid)
        data,prefs,policy=_data(s,month,prepared,mid in frozen)
        locks=sorted((r.employee_id,str(r.day)) for r in s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id==mid)))
        components['month:'+str(mid)]=digest(dict(data=_hash_data(data,prefs,policy),locks=locks,
            baseline=month.baseline_version_id,current=month.current_version_id,
            approved_v1=row.v1_id if row and row.approved_at else None))
        if mid in frozen:
            components['physical:'+str(mid)]=digest([[i,str(d),c] for (i,d),c in sorted(operational_codes(s,mid).items())])
        days=month_days(month.year,month.month)
        for day in (days[0]-timedelta(days=1),days[-1]+timedelta(days=1)):
            other=s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==day.year,m.PlanningMonth.month==day.month))
            if not other or other.id in ids:continue
            codes,kind=boundary_codes(s,other)
            if not codes:continue
            state=s.get(m.BusinessSchedule,other.id)
            vid=state.v1_id if state and state.approved_at else other.current_version_id
            snap=require(s,m.InputSnapshot,require(s,m.ScheduleVersion,vid).snapshot_id)
            components['boundary:'+str(other.id)]=digest(dict(kind=kind,version_id=vid,
                codes=[[i,str(d),c] for (i,d),c in sorted(codes.items())],rules=snap.payload['rules'],work_policy=snap.work_policy))
    if include_year:
        for month in s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.year.in_(years)).order_by(m.PlanningMonth.year,m.PlanningMonth.month)):
            row=s.get(m.BusinessSchedule,month.id);official=bool(row and row.approved_at)
            vid=row.v1_id if official else month.baseline_version_id
            if not vid:continue
            data,prefs,policy=_data(s,month,prepared,official)
            # Physical V2 history never becomes a year-fairness dependency.
            components['ledger:'+str(month.id)]=digest(dict(version_id=vid,approved=official,
                data=_hash_data(data,prefs,policy,history=False)))
    components['source']=digest(application_sources())
    return dict(schema=1,months=ids,year_balance=include_year,frozen_months=sorted(frozen),components=components)


def for_snapshot(s,mid,context):
    options=context.get('options',{});mode=options.get('mode')
    year=mode in ('ANNUAL','BALANCE','REPLAN') or mode=='REPAIR' and options.get('repair_balance',True)
    year=bool(year or mode=='FRESH' and current_overtime_policy(s)['enabled'])
    row=s.get(m.BusinessSchedule,mid)
    frozen=[mid] if mode=='BALANCE' and row and row.approved_at else []
    return capture(s,[mid],include_year=year,frozen_months=frozen)


def assert_current(s,manifest):
    if manifest.get('schema')!=1:raise Conflict('Không nhận diện được dấu vết đầu vào; chạy lại kết quả.')
    try:actual=capture(s,manifest['months'],include_year=manifest['year_balance'],frozen_months=manifest['frozen_months'])
    except (ValueError,KeyError) as exc:raise Conflict('Đầu vào hiện tại không còn hợp lệ; kiểm tra và chạy lại.') from exc
    # A newly created neighbor was not an input of this solve. Acceptance still
    # validates its boundary under the write reservation; existing dependencies
    # changing or disappearing must invalidate the captured result.
    keys=set(manifest['components'])|{key for key in actual['components'] if not key.startswith('boundary:')}
    changed=[key for key in keys if actual['components'].get(key)!=manifest['components'].get(key)]
    if changed:raise Conflict('Đầu vào/phụ thuộc đã đổi; cần chạy lại: '+', '.join(sorted(changed)))


def assert_job_current(s,job,expected_revision=None):
    manifest=job.options.get(KEY)
    if manifest:return assert_current(s,manifest)
    # Pre-refactor jobs have no captured dependency proof; preserve the old guard.
    if job.revision!=(revision(s) if expected_revision is None else expected_revision):
        raise Conflict('Đầu vào đã đổi; chạy lại job cũ để chụp đầy đủ phụ thuộc.')


def assert_versions_current(s,versions,expected_revision):
    seen=set()
    for version in versions:
        snap=require(s,m.InputSnapshot,version.snapshot_id);manifest=snap.payload.get('_context',{}).get(KEY)
        if manifest:
            key=digest(manifest)
            if key not in seen:assert_current(s,manifest);seen.add(key)
        elif version.input_revision!=expected_revision:
            raise Conflict('Đầu vào đã đổi; chạy lại bản nháp cũ để chụp đầy đủ phụ thuộc.')
