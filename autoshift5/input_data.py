"""Assemble current month inputs from authoritative tables; no application workflows."""
from copy import deepcopy
from dataclasses import replace
from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session
from core.data.models import MonthData,Employee as DomainEmployee,Request as DomainRequest
from core.data.calendar_utils import month_days
from core.data.effective_staff import employee_on
from core.data.overtime import DEFAULT_POLICY
from core.objectives.preference_checks import Preference as DomainPreference,validate_preferences
from core.validation.credit_checks import demand_requirements
from validator.hard_rules import config_result
from validator.result import Status
from . import models as m
from .schedule_sources import require,codes_for


def admin_support_available(s):
    # Workers launched before the additive migration keep the established rules.
    return bool(s.connection().exec_driver_sql("SELECT 1 FROM sqlite_master WHERE type='table' AND name='admin_support_defaults'").scalar())


def admin_support_configured(s):
    return admin_support_available(s) and bool(s.scalar(select(m.AdminSupportDefault.employee_id).limit(1))
        or s.scalar(select(m.AdminSupportException.id).limit(1)))


def attach_admin_support(s,data):
    if not admin_support_available(s):return data
    ids=[e.id for e in data.employees];days=month_days(data.year,data.month)
    defaults={str(r.employee_id):r.allowed for r in s.scalars(select(m.AdminSupportDefault).where(m.AdminSupportDefault.employee_id.in_(ids)))}
    exceptions=[dict(id=r.id,employee_id=r.employee_id,**{'from':str(r.valid_from),'until':str(r.valid_until)},allowed=r.allowed)
        for r in s.scalars(select(m.AdminSupportException).where(m.AdminSupportException.employee_id.in_(ids),
            m.AdminSupportException.valid_from<=days[-1],m.AdminSupportException.valid_until>=days[0]).order_by(m.AdminSupportException.id))]
    rules={k:v for k,v in data.rules.items() if k!='admin_support_permissions'}
    if defaults or exceptions:rules['admin_support_permissions']=dict(defaults=defaults,exceptions=exceptions)
    return replace(data,rules=rules) if rules!=data.rules else data


def current_overtime_policy(s):
    # Existing workers can finish safely while an additive upgrade is prepared.
    if not s.connection().exec_driver_sql("SELECT 1 FROM sqlite_master WHERE type='table' AND name='overtime_policy'").scalar():return deepcopy(DEFAULT_POLICY)
    row=s.get(m.OvertimePolicy,1)
    return deepcopy(row.payload if row else DEFAULT_POLICY)


def captured_overtime_entries(s,year):
    rows=s.scalars(select(m.OvertimeEntry).where(m.OvertimeEntry.status=='CONFIRMED',m.OvertimeEntry.day.between(date(year,1,1),date(year,12,31))).order_by(m.OvertimeEntry.id))
    return [dict(id=r.id,employee_id=r.employee_id,day=str(r.day),minutes=r.minutes,revision=r.revision) for r in rows]


def attach_overtime(s,data):
    p=current_overtime_policy(s)
    if not p['enabled']:
        return replace(data,rules={k:v for k,v in data.rules.items() if k!='overtime'}) if 'overtime' in data.rules else data
    rules={**data.rules,'overtime':dict(policy=p,entries=captured_overtime_entries(s,data.year) if p['enabled'] else [])}
    return replace(data,rules=rules)


def load_month(s: Session, month_id: int) -> tuple[MonthData, tuple]:
    month = require(s, m.PlanningMonth, month_id)
    first, *_, last = month_days(month.year, month.month)
    settings = s.scalars(select(m.MonthlySetting).where(m.MonthlySetting.month_id == month_id).order_by(m.MonthlySetting.position)).all()
    perms = s.scalars(select(m.Permission).where(m.Permission.valid_from <= last,
                        (m.Permission.valid_until.is_(None)) | (m.Permission.valid_until >= first))).all()
    people = []
    dated={}
    for e in settings:
        ep = [p for p in perms if p.employee_id == e.employee_id]
        if any(p.valid_from > first or (p.valid_until and p.valid_until < last) for p in ep):
            dated[str(e.employee_id)]=[dict(shift=p.shift,**{'from':str(max(first,p.valid_from)),
                'until':str(min(last,p.valid_until or last))}) for p in ep]
        allowed = tuple(sorted({p.shift for p in ep}))
        people.append(DomainEmployee(e.employee_id, e.name, e.group, e.is_leader, allowed, e.target_credit))
    ids = {e.id for e in people}
    req = tuple(DomainRequest(r.employee_id, r.day, r.code, r.reason) for r in s.scalars(
        select(m.Request).where(m.Request.day.between(first, last), m.Request.employee_id.in_(ids),
                                m.Request.status.in_(['APPROVED', 'APPLIED'])).order_by(m.Request.employee_id, m.Request.day)))
    holidays = frozenset(s.scalars(select(m.Holiday.day).where(m.Holiday.month_id == month_id)))
    previous = {(p.employee_id, p.day): p.code for p in s.scalars(select(m.HistoricalAssignment).where(m.HistoricalAssignment.month_id == month_id))}
    rules = deepcopy(require(s, m.RuleProfile, month.rule_profile_id).rules)
    rules.pop('dated_shift_permissions',None)
    if dated:rules['dated_shift_permissions']=dated
    data = MonthData(month.year, month.month, holidays, tuple(people), req, previous, rules)
    if rules.get('staff_changes'):
        envelope=[]
        for e in data.employees:
            allowed=tuple(sorted({k for d in month_days(month.year,month.month) for k in employee_on(data,e,d).allowed_shifts}))
            # An inactive month retains its static envelope for historical identity;
            # date-effective eligibility still forbids every shift on inactive days.
            envelope.append(replace(e,allowed_shifts=allowed or e.allowed_shifts))
        data=replace(data,employees=tuple(envelope))
    data=attach_admin_support(s,data)
    rules=data.rules
    expected = demand_requirements(data)
    for v in s.scalars(select(m.Demand).where(m.Demand.month_id == month_id)):
        if expected.get((v.day, v.shift)) != v.count:
            rules.setdefault('credit_policy', {}).setdefault('daily_demand', {}).setdefault(str(v.day), {})[str(v.shift)] = v.count
    prefs = tuple(DomainPreference(p.employee_id, p.day, p.kind, p.shift, p.weight) for p in s.scalars(
        select(m.Preference).where(m.Preference.day.between(first, last), m.Preference.employee_id.in_(ids)).order_by(m.Preference.employee_id, m.Preference.day)))
    result = config_result(data, prefs)
    if result.status != Status.PASS:
        raise ValueError('; '.join(f.message for f in result.findings))
    # The nearest confirmed month wins over stale imported history. Snapshots
    # already saved remain immutable and are never loaded through this path.
    from datetime import timedelta
    from .domain import history_length
    previous_date=first-timedelta(days=1)
    prior_month=s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==previous_date.year,
                                                      m.PlanningMonth.month==previous_date.month))
    if prior_month and prior_month.current_version_id:
        from .schedule_sources import boundary_history
        confirmed=boundary_history(s,prior_month,data)
        for e in data.employees:
            for k in range(1,history_length(data)+1):
                key=e.id,first-timedelta(days=k)
                if key in confirmed:previous[key]=confirmed[key]
    return attach_overtime(s,data), validate_preferences(data, prefs)


def align_reference(data,codes,as_of):
    """Add empty comparison slots for explicitly declared future entrants only.

    This does not invent historical actual assignments or modify old versions.
    """
    expected={(e.id,d) for e in data.employees for d in month_days(data.year,data.month)}
    if set(codes)==expected:return codes
    if set(codes)-expected:raise ValueError('Lịch tham chiếu có nhân sự ngoài phạm vi mới.')
    from .validation import shift_start
    people={e.id:e for e in data.employees};aligned=dict(codes)
    for key in expected-set(codes):
        i,d=key
        if str(i) not in data.rules.get('staff_changes',{}):raise ValueError('Thiếu ô tham chiếu chưa có khai báo nhân sự mới.')
        if employee_on(data,people[i],d).group!='INACTIVE' and shift_start(data,d,'OFF')<=as_of:
            raise ValueError('Nhân sự mới đã có ngày bắt đầu nhưng thiếu lịch thực tế; cần khai báo lịch sử trước khi REPAIR.')
        aligned[key]='OFF'
    return aligned
