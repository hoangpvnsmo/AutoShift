"""Capture an existing year's immutable inputs for draft-only rebalancing."""
from datetime import date,timedelta
from uuid import uuid4
from sqlalchemy import select,update
from . import models as m
from .db import revision,audit
from .repository import require,snapshot
from .domain import Conflict,now


def enqueue_balance(service,payload):
    from .serialization import row_dict
    with service.sessions.begin() as s:
        s.execute(update(m.State).where(m.State.id==1).values(revision=m.State.revision))
        if revision(s)!=payload.revision:raise Conflict('Đầu vào đã đổi; tải lại trước khi cân năm.')
        if s.scalar(select(m.SolverRun.id).where(m.SolverRun.status.in_(['QUEUED','RUNNING','CANCELLING']))):
            raise Conflict('Đang có Solver trên workspace.')
        plan=require(s,m.AnnualPlan,payload.annual_plan_id)
        months=s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.annual_plan_id==plan.id).order_by(m.PlanningMonth.month)).all()
        if not months or any(not month.current_version_id for month in months):
            raise ValueError('Cân năm cần lịch đã áp dụng của mọi tháng trong kế hoạch. Lập và duyệt V0 trước.')
        if [month.month for month in months]!=list(range(months[0].month,months[-1].month+1)):
            raise ValueError('Các tháng cân năm phải liên tiếp.')
        if s.scalar(select(m.Request.id).where(m.Request.status=='APPROVED',m.Request.day.between(date(plan.year,months[0].month,1),date(plan.year+1,1,1)-timedelta(days=1))).limit(1)):
            raise Conflict('Còn yêu cầu đã duyệt chưa áp dụng. Dùng REPAIR áp dụng yêu cầu trước khi cân năm.')
        job_id=str(uuid4());snapshots=[];specs=[];frozen=[]
        neighbor=s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==plan.year+1,m.PlanningMonth.month==1)) if months[-1].month==12 else s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==plan.year,m.PlanningMonth.month==months[-1].month+1))
        frontier=neighbor if neighbor and neighbor.current_version_id else None
        for month in months+([frontier] if frontier else []):
            locks=[dict(employee_id=l.employee_id,day=str(l.day)) for l in s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id==month.id))]
            context=dict(current_version=month.current_version_id,baseline=month.current_version_id,request_ids=[],
                locks=locks,cascade_job_id=job_id,frontier=month is frontier,options=payload.model_dump(mode='json'))
            from .overtime import current_policy,attach
            from .repository import codes_for
            if month is not frontier:
                from .schedule_sources import current_recovery as reopened
                if reopened(s,month.id):raise Conflict('Hoàn tất V1 đang mở lại trước khi cân năm.')
                row=s.get(m.BusinessSchedule,month.id)
                context['baseline']=row.v1_id if row and row.approved_at else (month.baseline_version_id if current_policy(s)['enabled'] else month.current_version_id)
                if not context['baseline']:raise Conflict('Thiếu V0 hiện hành cho phần kế hoạch năm.')
                if row and row.approved_at:
                    from .domain import deserialize
                    from .schedule_sources import operational_codes
                    source=require(s,m.InputSnapshot,require(s,m.ScheduleVersion,row.v1_id).snapshot_id)
                    data,prefs=deserialize(source.payload);data=attach(s,data)
                    context['hard_baseline']=[[i,str(d),c] for (i,d),c in operational_codes(s,month.id).items()]
                    frozen.append(month.id)
                    specs.append((month,data,prefs,source.work_policy,context));continue
            from .input_data import load_month
            data,prefs=load_month(s,month.id)
            specs.append((month,data,prefs,require(s,m.RuleProfile,month.rule_profile_id).work_policy,context))
        from .input_dependencies import KEY,capture
        dependencies=capture(s,[x[0].id for x in specs],include_year=True,frozen_months=frozen,
            prepared={mo.id:(data,prefs,policy) for mo,data,prefs,policy,_ in specs})
        for month,data,prefs,policy,context in specs:
            context[KEY]=dependencies
            snapshots.append(snapshot(s,month.id,data=data,prefs=prefs,context=context,work_policy=policy).id)
        first_allowed=date(plan.year,payload.balance_from_month,1)
        if payload.allowed_from:first_allowed=max(first_allowed,payload.allowed_from)
        options={**payload.model_dump(mode='json'),'cascade':True,'as_of':(payload.as_of or now()).isoformat(),
            'allowed_from':str(first_allowed),'allowed_until':str(payload.allowed_until) if payload.allowed_until else None,
            'baseline_version_id':months[0].current_version_id,'cascade_job_id':job_id,KEY:dependencies}
        run=m.SolverRun(id=job_id,scope_key='workspace',month_id=months[0].id,annual_plan_id=plan.id,
            mode='BALANCE',status='QUEUED',revision=revision(s),options=options,snapshots=snapshots)
        s.add(run);s.flush();audit(s,'YEAR_BALANCE_QUEUED',job_id,options)
        return row_dict(run)
