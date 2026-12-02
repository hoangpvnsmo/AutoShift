"""Compact immutable workload ledger captured with a repair's input revision."""
from collections import Counter
from fractions import Fraction
from sqlalchemy import select
from core.data.calendar_utils import month_days,standard_credit
from core.validation.credit_checks import request_map,target_credit
from . import models as m
from .repository import load_month,codes_for
from core.data.effective_staff import employee_on
from core.data.overtime import policy,enabled,cell_minutes


def month_record(data,codes,month_id=None,version_id=None):
    days=month_days(data.year,data.month);requests=request_map(data);standard=standard_credit(data)
    people=[]
    for e in data.employees:
        active=[d for d in days if employee_on(data,e,d).group=='SHIFT']
        if not active:continue
        counts=Counter(codes[e.id,d] for d in active)
        eligible=sum(requests.get((e.id,d)) not in ('OFF','CT','DT','BKD') for d in active)
        weight=round(1000*eligible*(Fraction(target_credit(data,e),standard) if standard else 1))
        night_eligible=any(1 in employee_on(data,e,d).allowed_shifts for d in active)
        people.append(dict(id=e.id,name=e.name,shifts=sum(counts[c] for c in ('1','2','3')),night=counts['1'],
            weight=weight,night_weight=weight if night_eligible else 0,night_eligible=night_eligible,
            work_weight=Fraction(len(active)*target_credit(data,e),standard or 1).__str__(),
            converted=sum(cell_minutes(data,codes[e.id,d]) for d in active),fixed_minutes=sum(requests.get((e.id,d)) in ('CT','DT') for d in active)*policy(data)['minutes_per_credit']))
    return dict(year=data.year,month=data.month,month_id=month_id,version_id=version_id,days=len(days),employees=people,
        overtime=data.rules.get('overtime'))


def capture_context(s,months):
    years={month.year for month in months};records=[]
    from .schedule_sources import ledger_versions
    if any(s.get(m.BusinessSchedule,month.id) for month in months):
        for year in years:
            active=min(x.month for x in months if x.year==year)
            for month,vid in ledger_versions(s,year,active):
                from .domain import deserialize
                data,_=deserialize(s.get(m.InputSnapshot,s.get(m.ScheduleVersion,vid).snapshot_id).payload)
                from .overtime import attach
                data=attach(s,data)
                records.append(month_record(data,codes_for(s,vid),month.id,vid))
        return compact(records,'Approved prior V1 + future V0 only; V2 and unapproved history excluded.')
    for month in s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.year.in_(years)).order_by(m.PlanningMonth.year,m.PlanningMonth.month)):
        if not month.current_version_id:continue
        data,_=load_month(s,month.id)
        records.append(month_record(data,codes_for(s,month.current_version_id),month.id,month.current_version_id))
    return compact(records,'Known confirmed months only; missing months are not OFF.')


def compact(records,policy_text):
    """Keep existing context fields; new credit totals are rebuilt from version refs."""
    return dict(months=[{**{k:v for k,v in r.items() if k!='overtime'},'employees':[
        {k:v for k,v in e.items() if k not in ('converted','work_weight','fixed_minutes')} for e in r['employees']]} for r in records],policy=policy_text)


def hydrate(s,context,datas):
    from dataclasses import replace
    from .domain import deserialize
    policy_by_year={data.year:data.rules.get('overtime') for data in datas}
    if not any(enabled(data) for data in datas):return context
    records=[]
    for row in (context or {}).get('months',[]):
        if not row.get('version_id'):records.append(row);continue
        version=s.get(m.ScheduleVersion,row['version_id']);data,_=deserialize(s.get(m.InputSnapshot,version.snapshot_id).payload)
        data=replace(data,rules={**data.rules,'overtime':policy_by_year[data.year]})
        records.append(month_record(data,codes_for(s,version.id),row['month_id'],version.id))
    return {**(context or {}),'months':records}


def right_frame(s,data):
    from datetime import timedelta
    from .domain import deserialize
    from .cascade_model import CascadeFrame
    day=month_days(data.year,data.month)[-1]+timedelta(days=1)
    month=s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==day.year,m.PlanningMonth.month==day.month))
    if not month or not month.current_version_id:return None
    v=s.get(m.ScheduleVersion,month.current_version_id);snap=s.get(m.InputSnapshot,v.snapshot_id);fd,fp=deserialize(snap.payload)
    from .schedule_sources import boundary_codes
    boundary,_=boundary_codes(s,month)
    return CascadeFrame(month.id,fd,fp,boundary,v.id,status=v.status,fixed_data=fd,fixed_prefs=fp,fixed_policy=snap.work_policy)
