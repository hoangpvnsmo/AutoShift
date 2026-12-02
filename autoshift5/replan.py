"""Capture trial inputs and atomically accept a new V0 manifest; never touch V1/V2."""
from copy import deepcopy
from dataclasses import replace
from datetime import date,timedelta
from uuid import uuid4
from pydantic import Field
from typing import Literal
from sqlalchemy import select,update,delete
from core.data.models import Employee
from core.data.calendar_utils import month_days
from core.data.effective_staff import employee_on
from . import models as m
from .schemas import StrictModel,Revision
from .db import bump,revision,audit
from .domain import Conflict,now,deserialize,history_length,LOCAL_TZ
from .repository import require, load_month, codes_for, snapshot
from .version_service import save_version
from .serialization import row_dict
from .cascade_model import CascadeFrame,previous_with
from .schedule_sources import current_recovery
from .cascade import inspect_candidate
from .repair import RepairOptions
from datetime import datetime
from .validation import validate_month,boundary_report


class StaffChange(StrictModel):
    employee_id:int=Field(gt=0)
    name:str|None=None
    group:Literal['SHIFT','ADMIN','INACTIVE']
    is_leader:bool=False
    allowed_shifts:list[Literal[1,2,3]]=Field(default_factory=list)
    previous_codes:list[Literal['1','2','3','OFF','CT','DT','T','BKD']]=Field(default_factory=list,max_length=31)


class ReplanInput(Revision):
    effective_date:date
    reason:str=Field(min_length=1,max_length=2000)
    changes:list[StaffChange]=Field(default_factory=list,max_length=100)
    demand:dict[Literal['1','2','3'],int]=Field(default_factory=dict)
    budget:float=Field(default=120,ge=1,le=3600)


def months_for(s,plan_id):
    return list(s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.annual_plan_id==plan_id).order_by(m.PlanningMonth.month)))


def manifest(s,plan_id):
    return {str(x.id):x.baseline_version_id for x in months_for(s,plan_id)}


def latest(s,plan_id):
    return s.scalar(select(m.AnnualRevision).where(m.AnnualRevision.plan_id==plan_id).order_by(m.AnnualRevision.number.desc()))


def record_initial(s,plan):
    old=latest(s,plan.id)
    current=manifest(s,plan.id)
    if old and old.versions==current:return old
    row=m.AnnualRevision(plan_id=plan.id,number=old.number+1 if old else 0,source_id=old.id if old else None,versions=current,
        effective_date=date(plan.year,1,1),reason='Lập lại kế hoạch năm' if old else 'Kế hoạch năm ban đầu')
    s.add(row);s.flush();return row


def prepare(s,plan_id,payload):
    from .schedule_sources import boundary_codes,boundary_history
    plan=require(s,m.AnnualPlan,plan_id);months=months_for(s,plan_id)
    if not plan.baseline_frozen or not months or any(not x.baseline_version_id for x in months):
        raise Conflict('Cần kế hoạch V0 đã xác nhận, đầy đủ các tháng trước khi REPLAN.')
    if [x.month for x in months]!=list(range(months[0].month,13)):
        raise ValueError('REPLAN cần kế hoạch liên tiếp đến hết tháng 12.')
    if payload.effective_date.year!=plan.year or payload.effective_date.month<months[0].month:
        raise ValueError('Ngày hiệu lực phải thuộc kế hoạch năm.')
    if payload.effective_date<now().astimezone(LOCAL_TZ).date():
        raise Conflict('Không REPLAN có hiệu lực trong quá khứ.')
    from .overtime import current_policy
    from .admin_support import configured
    if not payload.reason.strip() or not(payload.changes or payload.demand or current_policy(s)['enabled'] or configured(s)):
        raise ValueError('Cần lý do và biến động nhân sự/định biên, cấu hình quyền hỗ trợ ADMIN hoặc bật cân bằng công quy đổi.')
    ids=[c.employee_id for c in payload.changes]
    if len(ids)!=len(set(ids)):raise ValueError('Nhân sự bị khai báo trùng.')
    for c in payload.changes:
        if len(c.allowed_shifts)!=len(set(c.allowed_shifts)):raise ValueError('Quyền ca bị trùng.')
        if c.group=='SHIFT' and not c.allowed_shifts:raise ValueError('SHIFT cần ít nhất một quyền ca.')
        if c.group=='ADMIN' and (c.is_leader or 1 in c.allowed_shifts):raise ValueError('ADMIN không làm ĐĐPT hoặc ca đêm.')
        if c.group=='INACTIVE' and (c.is_leader or c.allowed_shifts):raise ValueError('Rút khỏi lịch phải bỏ quyền ca và ĐĐPT.')
    out=[];skipped=[]
    for month in months:
        row=s.get(m.BusinessSchedule,month.id)
        source=month.baseline_version_id
        if month.month<payload.effective_date.month:
            vid=row.v1_id if row and row.approved_at else source
            v=require(s,m.ScheduleVersion,vid);snap=require(s,m.InputSnapshot,v.snapshot_id)
            data,prefs=deserialize(snap.payload)
            from .overtime import attach
            data=attach(s,data)
            out.append(dict(month=month,role='LEDGER',data=data,prefs=prefs,version_id=vid,policy=snap.work_policy,locks=[],prefix=[]))
            continue
        if current_recovery(s,month.id):
            raise Conflict(f'Tháng {month.month}/{plan.year} đang mở lại V1; hoàn tất trước khi REPLAN.')
        data,prefs=load_month(s,month.id);rules=deepcopy(data.rules);people={e.id:e for e in data.employees}
        days=month_days(plan.year,month.month);previous=dict(data.previous)
        for c in payload.changes:
            if c.employee_id not in people:
                if not c.name or c.group=='INACTIVE':raise ValueError('Nhân sự mới cần tên và nhóm tham gia.')
                n=history_length(data)
                if len(c.previous_codes)!=n:raise ValueError(f'Nhân sự mới {c.employee_id}: khai báo đúng {n} mã lịch sử trước tháng hiệu lực, cũ nhất trước.')
                people[c.employee_id]=Employee(c.employee_id,c.name,'SHIFT' if c.group=='SHIFT' else 'ADMIN',c.is_leader,tuple(c.allowed_shifts))
                # Known pre-entry inactivity inside this month; external history is explicit.
                rules.setdefault('staff_changes',{})
                rules['staff_changes'][str(c.employee_id)]=[{'from':'1900-01-01','group':'INACTIVE','is_leader':False,'allowed_shifts':[]}]
                for k,code in enumerate(reversed(c.previous_codes),1):previous[c.employee_id,days[0]-timedelta(days=k)]=code
            e=people[c.employee_id]
            # Union in the static month envelope; exact rights are resolved per date.
            people[c.employee_id]=replace(e,group='SHIFT' if 'SHIFT' in (e.group,c.group) else 'ADMIN',
                allowed_shifts=tuple(sorted(set(e.allowed_shifts)|set(c.allowed_shifts))),is_leader=e.is_leader or c.is_leader)
            if people[c.employee_id].group=='ADMIN':people[c.employee_id]=replace(people[c.employee_id],is_leader=False)
            changes=rules.setdefault('staff_changes',{}).setdefault(str(c.employee_id),[])
            changes[:]=[r for r in changes if r['from']!=str(payload.effective_date)]
            changes.append({'from':str(payload.effective_date),'group':c.group,'is_leader':c.is_leader,'allowed_shifts':c.allowed_shifts})
            changes.sort(key=lambda r:r['from'])
        for shift,count in payload.demand.items():
            cfg=rules['staff_per_shift'][shift]
            if type(count)is not int or count<cfg['min']:raise ValueError('Định biên mới không được thấp hơn mức tối thiểu nghiệp vụ.')
            cfg['max']=max(cfg['max'],count)
            for d in days:
                if d>=payload.effective_date:rules.setdefault('credit_policy',{}).setdefault('daily_demand',{}).setdefault(str(d),{})[shift]=count
        data=replace(data,employees=tuple(people.values()),rules=rules,previous=previous)
        envelope=[]
        for e in data.employees:
            roles=[employee_on(data,e,d) for d in days]
            first=roles[0]
            if first.group!='INACTIVE' and all((p.group,p.is_leader,p.allowed_shifts)==(first.group,first.is_leader,first.allowed_shifts) for p in roles):
                e=replace(e,group=first.group,is_leader=first.is_leader,allowed_shifts=first.allowed_shifts)
            envelope.append(e)
        data=replace(data,employees=tuple(envelope))
        from validator.hard_rules import config_result
        from validator.result import Status
        checked=config_result(data,prefs)
        if checked.status!=Status.PASS:raise ValueError('; '.join(f.message for f in checked.findings))
        # Preserve authoritative history: hard tail V2, older E05 context V1.
        if month.month==payload.effective_date.month:
            prefix_codes,_=boundary_codes(s,month)
            prefix=[(i,str(d),code) for (i,d),code in prefix_codes.items() if d<payload.effective_date]
        else:prefix=[]
        fair_prefix=[]
        if row and row.approved_at and month.month==payload.effective_date.month:
            fair_prefix=[(i,str(d),code) for (i,d),code in codes_for(s,row.v1_id).items() if d<payload.effective_date]
        locks=[(l.employee_id,str(l.day)) for l in s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id==month.id))]
        policy=require(s,m.RuleProfile,month.rule_profile_id).work_policy
        out.append(dict(month=month,role='TARGET',data=data,prefs=prefs,version_id=source,policy=policy,locks=locks,prefix=prefix,fair_prefix=fair_prefix))
    last=months[-1];nextday=date(plan.year+1,1,1)
    other=s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==nextday.year,m.PlanningMonth.month==1))
    if other and other.current_version_id:
        row=s.get(m.BusinessSchedule,other.id);vid=row.v1_id if row and row.approved_at else other.current_version_id
        snap=require(s,m.InputSnapshot,require(s,m.ScheduleVersion,vid).snapshot_id);data,prefs=deserialize(snap.payload)
        codes,_=boundary_codes(s,other)
        out.append(dict(month=other,role='FRONTIER',data=data,prefs=prefs,version_id=vid,policy=snap.work_policy,locks=[],prefix=[(i,str(d),c) for (i,d),c in codes.items()]))
    return plan,out


def enqueue(service,plan_id,payload,trial=True):
    with service.sessions.begin() as s:
        s.execute(update(m.State).where(m.State.id==1).values(revision=m.State.revision))
        if revision(s)!=payload.revision:raise Conflict('Đầu vào đã đổi; tải lại trước khi REPLAN.')
        if s.scalar(select(m.SolverRun.id).where(m.SolverRun.status.in_(['QUEUED','RUNNING','CANCELLING'])).limit(1)):raise Conflict('Đang có Solver chạy.')
        plan,specs=prepare(s,plan_id,payload)
        if not trial:
            summary=[]
            for x in specs:
                if x['role']=='FRONTIER':continue
                point=max(date(plan.year,x['month'].month,1),payload.effective_date) if x['role']=='TARGET' else date(plan.year,x['month'].month,1)
                before,_=deserialize(require(s,m.InputSnapshot,require(s,m.ScheduleVersion,x['version_id']).snapshot_id).payload)
                summary.append(dict(month=x['month'].month,role=x['role'],people=len(x['data'].employees),
                    shift_before=sum(employee_on(before,e,point).group=='SHIFT' for e in before.employees),
                    shift_after=sum(employee_on(x['data'],e,point).group=='SHIFT' for e in x['data'].employees)))
            return dict(year=plan.year,effective_date=str(payload.effective_date),months=summary,
            source_revision=latest(s,plan.id).number if latest(s,plan.id) else 0,
            fairness_source='V1 đã duyệt; V0 cho phần kế hoạch chưa chốt. Không lấy V2 tính công bằng.',
            boundary_source='V2 hiện hành cho đuôi hard rules, giữ phần trước ngày hiệu lực.')
        from .input_dependencies import KEY,capture
        # Capture existing inputs, never the proposed changes being trialled.
        dependencies=capture(s,[x['month'].id for x in specs if x['role']!='LEDGER'],include_year=True)
        ids=[]
        for spec in specs:
            context={k:spec[k] for k in ('role','version_id','locks','prefix')}
            context['fair_prefix']=spec.get('fair_prefix',[])
            context[KEY]=dependencies
            snap=snapshot(s,spec['month'].id,data=spec['data'],prefs=spec['prefs'],context=context,work_policy=spec['policy'])
            ids.append(snap.id)
        options={**payload.model_dump(mode='json'),'replan_plan_id':plan.id,'source_manifest':manifest(s,plan.id),'as_of':now().isoformat(),KEY:dependencies}
        run=m.SolverRun(id=str(uuid4()),scope_key='workspace',annual_plan_id=plan.id,mode='REPLAN',status='QUEUED',revision=revision(s),options=options,snapshots=ids)
        s.add(run);s.flush();audit(s,'REPLAN_QUEUED',run.id,options)
        return row_dict(run)


def frames_for(s,job):
    ledger=[];frames=[];frontier=None;original={}
    for sid in job.snapshots:
        snap=require(s,m.InputSnapshot,sid);data,prefs=deserialize(snap.payload);ctx=snap.payload['_context']
        raw=codes_for(s,ctx['version_id']);original.update(raw)
        baseline={(e.id,d):raw.get((e.id,d),'OFF') for e in data.employees for d in month_days(data.year,data.month)}
        baseline.update({(i,date.fromisoformat(d)):c for i,d,c in ctx['prefix']})
        locks=tuple((i,date.fromisoformat(d)) for i,d in ctx['locks'])
        f=CascadeFrame(snap.month_id,data,prefs,baseline,ctx['version_id'],locks=locks,work_policy=snap.work_policy,
            fixed_data=data,fixed_prefs=prefs,fixed_policy=snap.work_policy,snapshot_id=sid)
        if ctx['role']=='LEDGER':ledger.append(f)
        elif ctx['role']=='FRONTIER':frontier=f
        else:frames.append(f)
    return ledger,frames,frontier,original


def result_codes(s,job):
    out={}
    for r in (job.result or {}).get('candidates',[]):
        if 'version_id' in r:out.update(codes_for(s,r['version_id']))
        else:out.update({(i,date.fromisoformat(d)):c for i,d,c in r['cells']})
    return out


def confirm(service,plan_id,job_id,payload):
    from .cascade import inspect_candidate
    with service.sessions.begin() as s:
        s.execute(update(m.State).where(m.State.id==1).values(revision=m.State.revision))
        job=require(s,m.SolverRun,job_id)
        if job.annual_plan_id!=plan_id or job.mode!='REPLAN':raise ValueError('Job không thuộc REPLAN này.')
        if (job.result or {}).get('revision_id'):return dict(revision=revision(s),revision_id=job.result['revision_id'],already_applied=True)
        if job.status!='SUCCEEDED' or job.cancel_requested:raise Conflict('Chỉ áp dụng REPLAN thành công chưa hủy.')
        from .input_dependencies import assert_job_current
        assert_job_current(s,job,expected_revision=payload.revision)
        if revision(s)!=payload.revision or manifest(s,plan_id)!=job.options['source_manifest']:raise Conflict('Đầu vào/V0 đã đổi; chạy lại REPLAN.')
        ledger,frames,frontier,original=frames_for(s,job)
        flat=result_codes(s,job)
        entries,_=inspect(frames,frontier,flat,job.options)
        bump(s,payload.revision)
        plan=require(s,m.AnnualPlan,plan_id);source=record_initial(s,plan);versions=dict(source.versions);candidates=[]
        for entry in entries:
            f=entry['frame'];month=require(s,m.PlanningMonth,f.month_id)
            for e in entry['data'].employees:
                if s.get(m.Employee,e.id) is None:s.add(m.Employee(id=e.id,name=e.name,group=e.group,is_leader=e.is_leader,active_from=date.fromisoformat(job.options['effective_date'])))
            s.flush()
            saved=snapshot(s,month.id,data=entry['data'],prefs=f.prefs,context={'replan_run_id':job.id},work_policy=f.work_policy)
            v=save_version(s,month.id,saved,entry['codes'],entry['report'].to_dict(),source='REPLAN',parent=f.version_id,proof={'status':'FEASIBLE_REPLAN','run_id':job.id},status='PLANNED')
            versions[str(month.id)]=v.id;candidates.append({'snapshot_id':f.snapshot_id,'version_id':v.id})
            old_base=month.baseline_version_id
            month.baseline_version_id=v.id
            if month.current_version_id==old_base:month.current_version_id=v.id
            from .business import lifecycle
            lifecycle(s,month.id)
            # Apply only the captured future inputs. Past roles/snapshots remain immutable.
            old_profile=require(s,m.RuleProfile,month.rule_profile_id)
            profile=m.RuleProfile(name='REPLAN '+job.id+' '+str(month.id),revision=1,rules={k:v for k,v in entry['data'].rules.items() if k not in ('overtime','admin_support_permissions','dated_shift_permissions')},work_policy=f.work_policy)
            s.add(profile);s.flush();month.rule_profile_id=profile.id
            for pos,e in enumerate(entry['data'].employees):
                setting=s.get(m.MonthlySetting,(month.id,e.id))
                if setting is None:
                    setting=m.MonthlySetting(month_id=month.id,employee_id=e.id,position=pos,name=e.name,group=e.group,is_leader=e.is_leader,target_credit=e.target_credit);s.add(setting)
                else:setting.group,setting.is_leader,setting.name=e.group,e.is_leader,e.name
                # Date-specific permissions live in staff_changes; static envelope remains valid.
                existing={p.shift for p in s.scalars(select(m.Permission).where(m.Permission.employee_id==e.id,m.Permission.valid_from<=date(month.year,month.month,1),(m.Permission.valid_until.is_(None))|(m.Permission.valid_until>=month_days(month.year,month.month)[-1])))}
                for shift in set(e.allowed_shifts)-existing:s.add(m.Permission(employee_id=e.id,shift=shift,valid_from=date(month.year,month.month,1),valid_until=month_days(month.year,month.month)[-1]))
            s.execute(delete(m.Demand).where(m.Demand.month_id==month.id))
            from core.validation.credit_checks import demand_requirements
            s.add_all(m.Demand(month_id=month.id,day=d,shift=k,count=n) for (d,k),n in demand_requirements(entry['data']).items())
            s.execute(delete(m.HistoricalAssignment).where(m.HistoricalAssignment.month_id==month.id))
            s.add_all(m.HistoricalAssignment(month_id=month.id,employee_id=i,day=d,code=c) for (i,d),c in entry['data'].previous.items())
        row=m.AnnualRevision(plan_id=plan_id,number=source.number+1,source_id=source.id,run_id=job.id,effective_date=date.fromisoformat(job.options['effective_date']),reason=job.options['reason'],versions=versions)
        s.add(row);s.flush()
        job.result={'candidates':candidates,'revision_id':row.id,'confirmed':True}
        audit(s,'REPLAN_APPLIED',row.id,dict(plan_id=plan_id,source_id=source.id,run_id=job.id))
        return dict(revision=revision(s),revision_id=row.id,number=row.number)


def options_for(raw):
    return RepairOptions(as_of=datetime.fromisoformat(raw['as_of']),budget=raw['budget'],
        allowed_from=date.fromisoformat(raw['effective_date']),mode='OPTIMAL')


def inspect(frames,frontier,codes,raw):
    entries,boundaries,_=inspect_candidate(frames,frontier,codes,options_for(raw))
    if any(e['report'].hard_pending for e in entries) or any(b['hard_pending'] for b in boundaries):
        raise ValueError('REPLAN chưa kiểm tra đủ hard rules; bổ sung lịch sử/chính sách trước khi áp dụng.')
    return entries,boundaries
