"""Business V0/V1/V2 lifecycle. No optimizer or model expressions in swap validation."""
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from uuid import uuid4
from sqlalchemy import select, delete
from core.data.calendar_utils import month_days, standard_credit
from core.data.effective_staff import employee_on
from validator.quality import validate_quality
from . import models as m
from .db import bump, revision, audit
from .domain import Conflict, deserialize, changed_cells, now, history_length
from .repository import require, codes_for
from .validation import boundary_report

SHIFT = ('1', '2', '3')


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


def lifecycle(s, month_id):
    month = require(s, m.PlanningMonth, month_id)
    row = s.get(m.BusinessSchedule, month_id)
    if row is None:
        row = m.BusinessSchedule(month_id=month_id, v0_id=month.baseline_version_id)
        s.add(row)
        s.flush()
    if row.v0_id is None and month.baseline_version_id:
        row.v0_id = month.baseline_version_id
    return row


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


def approved_guard(s, month_id):
    row = s.get(m.BusinessSchedule, month_id)
    if row and row.approved_at:
        raise Conflict('V1 đã chốt. Dùng Lập V1 / REPAIR trên lịch để xác nhận mở lại trước khi lập lại.')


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


def rejection_message(result):
    findings=result.get('findings',[])
    details='; '.join(f"{f['rule_id']} {f.get('day') or ''} ID {f.get('employee_id') or ''}: {f['message']}" for f in findings[:8])
    pending=', '.join(result['report']['hard_pending'])
    return details or result.get('boundary_error') or ('Chưa kiểm tra đủ: '+pending)


def draft_saved(s, version):
    if version.source not in ('REPAIR', 'MANUAL', 'RESTORE', 'RESUME', 'FRESH'):
        return
    approved_guard(s, version.month_id)
    row = lifecycle(s, version.month_id)
    row.v1_id = version.id
    row.updated_at = now()


def frame(s, row, kind, *, version_id=None):
    vid = version_id or (row.v0_id if kind == 'V0' else row.v1_id)
    if not vid or (kind == 'V2' and not row.approved_at):
        raise ValueError(f'Chưa có lịch {kind}.')
    version = require(s, m.ScheduleVersion, vid)
    snap = require(s, m.InputSnapshot, version.snapshot_id)
    data, prefs = deserialize(snap.payload)
    # Current operational edits must honor current rights; the saved snapshot
    # remains unchanged for historical validation/export.
    from .admin_support import attach
    data=attach(s,data)
    codes = operational_codes(s, row.month_id) if kind == 'V2' else codes_for(s, vid)
    # A policy snapshot is immutable, but boundary assignments must follow current V2.
    first = date(data.year, data.month, 1)
    prior = first - timedelta(days=1)
    month = s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year == prior.year, m.PlanningMonth.month == prior.month))
    if month:
        history = boundary_history(s, month, data)
        prev = dict(data.previous)
        for e in data.employees:
            for k in range(1, history_length(data) + 1):
                key = e.id, first - timedelta(days=k)
                if key in history:
                    prev[key] = history[key]
                elif history:
                    prev.pop(key, None)
        data = replace(data, previous=prev)
    return data, prefs, codes, snap


def check_grid(data, codes, prefs, policy):
    """Nine aligned rows: status comes from the independent Validator's findings."""
    from core.validation.credit_checks import demand_requirements
    report = validate_quality(data, codes, prefs=prefs, work_policy=policy)
    raw = report.to_dict()
    errors = [f for rule in raw['rules'] for f in rule['findings'] if f['severity'] == 'ERROR']
    demands = demand_requirements(data)
    rows = []
    days = month_days(data.year, data.month)
    for family, ids, label in [('staff', ('A01','A02','A04','C_DEMAND'), 'Số người'), ('leader', ('A03',), 'ĐĐPT'), ('carry', ('A07',), 'Gối ca')]:
        for shift in (1, 2, 3):
            cells = []
            for d in days:
                staff = [e for e in data.employees if codes.get((e.id,d)) == str(shift)]
                members = [e.id for e in staff]
                required = demands[d,shift] if family == 'staff' else data.rules['min_leaders_per_shift' if family == 'leader' else 'min_previous_day_staff']
                known = True
                if family == 'leader':
                    members = [e.id for e in staff if employee_on(data,e,d).group == 'SHIFT' and employee_on(data,e,d).is_leader]
                elif family == 'carry':
                    prev = d-timedelta(days=1)
                    source = data.previous if d == days[0] else codes
                    known = all((e.id,prev) in source for e in data.employees)
                    members = [e.id for e in staff if source.get((e.id,prev)) in SHIFT]
                findings = [f for f in errors if f['rule_id'] in ids and str(f.get('day')) == str(d) and f.get('shift') == shift]
                status = 'NA' if not known or not codes else ('FAIL' if findings else 'PASS')
                cells.append(dict(rule_id=ids[-1], date=str(d), shift=shift, employee_ids=members, actual_value=len(members), required_value=required, status=status, message='; '.join(f['message'] for f in findings) or ('Chưa đủ lịch sử' if not known else 'Đạt')))
            rows.append(dict(label=f'{label} ca {shift}', cells=cells))
    return dict(report=raw, checks=rows, findings=errors)


def validate_proposal(s, row, codes):
    data, prefs, _, snap = frame(s, row, 'V2' if row.approved_at else 'V1')
    result = check_grid(data, codes, prefs, snap.work_policy)
    last = month_days(data.year, data.month)[-1]
    next_day = last + timedelta(days=1)
    nxt = s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==next_day.year, m.PlanningMonth.month==next_day.month))
    next_row = s.get(m.BusinessSchedule, nxt.id) if nxt else None
    result['next_month_recheck'] = bool(nxt and not (next_row and next_row.approved_at))
    if nxt:
        other_codes, _ = boundary_codes(s, nxt)
        # Legacy published months are protected as well.
        legacy = s.get(m.ScheduleVersion, nxt.current_version_id) if nxt.current_version_id else None
        if other_codes and ((next_row and next_row.approved_at) or (legacy and legacy.status in ('PUBLISHED','ACTUAL'))):
            vid = next_row.v1_id if next_row and next_row.approved_at else nxt.current_version_id
            ns = require(s,m.InputSnapshot,require(s,m.ScheduleVersion,vid).snapshot_id)
            nd,np = deserialize(ns.payload)
            boundary = boundary_report(data,codes,nd,other_codes,prefs=np,work_policy=ns.work_policy)
            result['boundary'] = boundary
            if boundary['errors'] or boundary['hard_pending']:
                result['boundary_error'] = 'Phương án làm vi phạm hoặc chưa kiểm tra đủ lịch tháng sau đã công bố.'
    result['valid'] = not result['report']['errors'] and not result['report']['hard_pending'] and not result.get('boundary_error')
    return result


def approve(service, month_id, payload):
    with service.sessions.begin() as s:
        row = lifecycle(s, month_id)
        if row.approved_at:
            return dict(revision=revision(s), operational_revision=row.revision, already_approved=True)
        bump(s,payload.revision)
        if not payload.actor.strip(): raise ValueError('Cần ghi người phê duyệt.')
        if not row.v1_id: raise ValueError('Chưa có V1 DRAFT; chạy REPAIR hoặc chọn bản nháp trước.')
        version = require(s,m.ScheduleVersion,row.v1_id)
        if version.proof.get('requires_repair'):
            raise Conflict('V1 vừa mở lại. Chạy REPAIR theo đầu vào hiện tại trước khi chốt.')
        if version.input_revision != payload.revision:
            raise Conflict('Đầu vào đã đổi sau khi lập V1. Chạy lại REPAIR trước khi phê duyệt.')
        data,prefs,codes,snap = frame(s,row,'V1')
        result = validate_proposal(s,row,codes)
        if not result['valid']: raise Conflict('Không phê duyệt: '+rejection_message(result))
        from .reopening import current
        recovery = current(s,month_id)
        if recovery:
            s.execute(delete(m.OperationalAssignment).where(m.OperationalAssignment.month_id==month_id))
        elif operational_codes(s,month_id):
            raise Conflict('V2 đã tồn tại ngoài quy trình mở lại V1; tải lại và kiểm tra.')
        # Replacement is atomic with finalization; the prior V2 is archived by recovery.
        s.add_all(m.OperationalAssignment(month_id=month_id,employee_id=i,day=d,code=c) for (i,d),c in codes.items())
        row.approved_at,row.approved_by,row.revision,row.updated_at = now(),payload.actor.strip(),row.revision+1,now()
        if recovery:
            recovery.finalized_version_id=version.id
            recovery.finalized_at=row.approved_at
        month = require(s,m.PlanningMonth,month_id)
        month.current_version_id = version.id
        if version.status == 'DRAFT': version.status,version.confirmed_at = 'PUBLISHED',now()
        for req in s.scalars(select(m.Request).where(m.Request.day.between(date(data.year,data.month,1),month_days(data.year,data.month)[-1]),m.Request.status=='APPROVED')):
            if codes.get((req.employee_id,req.day))==req.code:
                req.status='APPLIED';req.revision+=1
                s.add(m.RequestRevision(request_id=req.id,revision=req.revision,payload={'status':'APPLIED','version_id':version.id}))
        row.boundary_dirty=False
        audit(s,'REFINALIZE_V1_REPLACE_V2' if recovery else 'APPROVE_V1_CREATE_V2',month_id,
            dict(actor=payload.actor,version_id=version.id,recovery_id=recovery.id if recovery else None))
        return dict(revision=revision(s),operational_revision=row.revision,validation=result)


def swap(service, month_id, payload, commit=False):
    with service.sessions.begin() as s:
        row = lifecycle(s,month_id)
        if not row.approved_at: raise Conflict('Chỉ đổi ca trên V2 sau khi V1 được phê duyệt.')
        if payload.operational_revision != row.revision: raise Conflict('V2 đã đổi; tải lịch mới trước khi thao tác.')
        if payload.revision != revision(s): raise Conflict('Dữ liệu đã đổi; tải lại lịch.')
        if commit: bump(s,payload.revision)  # global compare-and-swap acquires the SQLite writer lock
        data,prefs,before,snap = frame(s,row,'V2')
        codes = dict(before); seen=set()
        locks={(l.employee_id,l.day) for l in s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id==month_id))}
        from .validation import shift_start
        for edit in payload.edits:
            key=edit.employee_id,edit.day
            if key in seen or key not in codes: raise ValueError('Ô ngoài lịch hoặc bị khai báo trùng.')
            seen.add(key)
            if codes[key]!=edit.code:
                if key in locks: raise Conflict('Không thay đổi ô đã khóa.')
                if min(shift_start(data,edit.day,codes[key]),shift_start(data,edit.day,edit.code))<=now(): raise Conflict('Không đổi ca/ngày đã bắt đầu.')
                codes[key]=edit.code
        changes=changed_cells(before,codes)
        if not changes: raise ValueError('Phương án chưa có thay đổi.')
        affected={c['employee_id'] for c in changes}
        if not payload.actor.strip():raise ValueError('Thiếu thông tin người thực hiện.')
        if not payload.direct_edit and not affected<=set(payload.consent):raise ValueError('Cần ghi sự đồng thuận của đủ nhân sự bị ảnh hưởng.')
        # Newly approved fixed requests must also be respected, without changing the frozen policy.
        for req in s.scalars(select(m.Request).where(m.Request.day.between(date(data.year,data.month,1),month_days(data.year,data.month)[-1]),m.Request.status.in_(['APPROVED','APPLIED']))):
            if (req.employee_id,req.day) in codes and codes[req.employee_id,req.day]!=req.code: raise Conflict('Xung đột đăng ký cố định: '+str(req.day))
        result=validate_proposal(s,row,codes)
        result['changes']=changes
        result['metrics']=metrics(data,codes,metric_context(s,data.year,'V2'))
        if commit:
            if not result['valid']: raise Conflict('Không lưu: '+rejection_message(result))
            for change in changes:
                require(s,m.OperationalAssignment,(month_id,change['employee_id'],date.fromisoformat(change['day']))).code=change['after']
            sid=str(uuid4())
            s.add(m.SwapLog(id=sid,month_id=month_id,actor=payload.actor.strip(),consent=sorted(affected&set(payload.consent)),reason=payload.reason,changes=changes,before_revision=row.revision,after_revision=row.revision+1))
            row.revision+=1;row.updated_at=now()
            if result['next_month_recheck']:
                nxt_day=month_days(data.year,data.month)[-1]+timedelta(days=1)
                nxt=s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==nxt_day.year,m.PlanningMonth.month==nxt_day.month))
                lifecycle(s,nxt.id).boundary_dirty=True
            audit(s,'SWAP_V2',month_id,dict(swap_id=sid,changes=changes,direct_edit=payload.direct_edit))
        return dict(revision=revision(s),operational_revision=row.revision,validation=result,committed=commit)


def ledger_versions(s, year, active_month):
    """Approved prior V1 + future V0. Missing approvals are never guessed."""
    for month in s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.year==year).order_by(m.PlanningMonth.month)):
        row=s.get(m.BusinessSchedule,month.id)
        if month.month<active_month:
            vid=row.v1_id if row and row.approved_at else None
        else:
            vid=(row.v0_id if row else None) or month.baseline_version_id
        if vid: yield month,vid


def metric_context(s,year,kind):
    """Neighbor assignments for weekend hours; never mix operational swaps into V1 metrics."""
    known={}
    for month in s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.year.between(year-1,year+1))):
        row=s.get(m.BusinessSchedule,month.id)
        if kind=='V2' and row and row.approved_at:
            known.update(operational_codes(s,month.id));continue
        vid=(row.v1_id if row and row.approved_at else None) if kind=='APPROVED' else ((row.v0_id if row else None) or month.baseline_version_id)
        if kind=='FORECAST' and row and row.approved_at:vid=row.v1_id
        if vid:known.update(codes_for(s,vid))
    return known


def metrics(data,codes,context=None):
    from .year_metrics import weekend_records
    days=month_days(data.year,data.month);out={}
    for e in data.employees:
        count=Counter(codes.get((e.id,d)) for d in days)
        work=sum(data.rules['work_credit'].get(c,0)*n for c,n in count.items())
        target=standard_credit(data) if e.target_credit is None else e.target_credit
        known={**(data.previous if context is None else context),**codes}
        cell=lambda d:known.get((e.id,d))
        full=pending=0
        for sat,sun,pairs,required in weekend_records(data,known):
            if not all((e.id,d) in known for d in required):pending+=1;continue
            full+=int(cell(sat)=='OFF' and cell(sun)=='OFF' and all(cell(d)!=k for d,k in pairs))
        out[e.id]=dict(shift_1=count['1'],shift_2=count['2'],shift_3=count['3'],total_shifts=sum(count[c] for c in SHIFT),work=work,target=target,overtime=max(0,work-target),weekend=sum(codes.get((e.id,d)) in SHIFT for d in days if d.weekday()>=5),holiday=sum(codes.get((e.id,d)) in SHIFT for d in data.holidays),full_weekends=full,full_weekends_pending=pending,admin_support=sum(count[c] for c in SHIFT) if e.group=='ADMIN' else 0,CT=count['CT'],DT=count['DT'],BKD=count['BKD'],OFF=count['OFF'],T=count['T'])
    from .overtime import breakdown
    for i,extra in breakdown(data,codes).items():out[i].update(extra)
    return out
