"""REPLAN preview/review, confirmation and immutable annual revision history."""
from dataclasses import asdict
from datetime import date
from uuid import uuid4
from sqlalchemy import select
from .downloads import directory as download_directory,response as download_response
from core.data.calendar_utils import month_days
from . import models as m,replan as r
from .domain import Conflict,changed_cells,deserialize
from .repository import require,codes_for
from .serialization import row_dict
from .schemas import Revision
from .business import check_grid
from core.data.effective_staff import employee_on
from core.validation.admin_checks import admin_policy,admin_allowed
from core.validation.credit_checks import request_map


def mandatory_change(data,change):
    people={e.id:e for e in data.employees};day=date.fromisoformat(change['day'])
    e=employee_on(data,people[change['employee_id']],day);before=change['before']
    if e.group=='INACTIVE':return before!='OFF'
    if before in ('1','2','3'):
        return int(before) not in e.allowed_shifts or (e.group=='ADMIN' and not admin_allowed(e,day,int(before),data,admin_policy(data)))
    if e.group=='SHIFT' and before=='T':return True
    if e.group=='ADMIN' and before=='OFF' and day.weekday()<5 and day not in data.holidays and (e.id,day) not in request_map(data):return True
    return False


def calendar(data,codes):
    return dict(month={'year':data.year,'month':data.month},employees=[asdict(e) for e in data.employees],
        days=[dict(date=str(d),day=d.day,weekday=d.weekday(),holiday=d in data.holidays) for d in month_days(data.year,data.month)],
        assignments=[dict(employee_id=i,day=str(d),code=c) for (i,d),c in codes.items()],requests=[],locks=[],
        work_credit=data.rules['work_credit'],min_leaders_per_shift=data.rules['min_leaders_per_shift'])


def register(app,service,manager):
    @app.post('/api/annual-plans/{plan_id}/replan-preview')
    def preview(plan_id:int,payload:r.ReplanInput):return r.enqueue(service,plan_id,payload,trial=False)

    @app.post('/api/annual-plans/{plan_id}/replan')
    def run(plan_id:int,payload:r.ReplanInput):
        job=r.enqueue(service,plan_id,payload)
        manager.launch(job['id']);return job

    @app.get('/api/annual-plans/{plan_id}/replan/{job_id}')
    def review(plan_id:int,job_id:str):
        from .replan_objectives import objective_for
        with service.sessions() as s:
            job=require(s,m.SolverRun,job_id)
            if job.annual_plan_id!=plan_id or job.mode!='REPLAN':raise ValueError('Sai job REPLAN.')
            if job.status!='SUCCEEDED':return dict(job=row_dict(job),months=[])
            ledger,frames,frontier,original=r.frames_for(s,job);flat=r.result_codes(s,job)
            objective=objective_for(s,job,ledger,frames,original)
            before={k:c for f in frames for k,c in f.baseline.items()}
            rows=[]
            for f in frames:
                from .cascade_model import previous_with
                codes={k:flat[k] for k in f.baseline};checked=check_grid(previous_with(f.data,flat),codes,f.prefs,f.work_policy)
                changes=changed_cells({k:original.get(k,'OFF') for k in codes},codes)
                direct={c['employee_id'] for c in job.options['changes']}
                rows.append(dict(month_id=f.month_id,calendar=calendar(f.data,codes),checks=checked['checks'],findings=checked['findings'],
                    changes=[{**c,'required_staff_change':mandatory_change(f.data,c),'direct_staff_change':c['employee_id'] in direct} for c in changes],
                    before=[dict(employee_id=i,day=str(d),code=original.get((i,d),'OFF')) for i,d in codes]))
            return dict(job=row_dict(job),months=rows,before=objective.report(before),after=objective.report(flat),
                fairness_source='V1 đã duyệt và V0 cho phần chưa thực hiện; V2 chỉ dùng biên hard rules.',
                optimization=(job.result or {}).get('proof',{}),
                objective_order='Công vượt theo chuẩn tháng → ADMIN → '+('công quy đổi năm → ' if objective.converted.enabled else '')+'tổng ca/công năm theo thời gian tham gia → tổng ca/công từng tháng → loại ca/cuối tuần/lễ → E01–E06 → số ô đổi → người khác bị ảnh hưởng → giữ tháng gần.')

    @app.post('/api/annual-plans/{plan_id}/replan/{job_id}/confirm')
    def confirm(plan_id:int,job_id:str,payload:Revision):return r.confirm(service,plan_id,job_id,payload)

    @app.post('/api/annual-plans/{plan_id}/replan/{job_id}/discard')
    def discard(plan_id:int,job_id:str,payload:Revision):
        with service.sessions.begin() as s:
            job=require(s,m.SolverRun,job_id)
            if job.annual_plan_id!=plan_id or job.mode!='REPLAN':raise ValueError('Sai job REPLAN.')
            if (job.result or {}).get('revision_id'):raise Conflict('REPLAN đã áp dụng; không hủy lịch sử.')
            if job.status in ('QUEUED','RUNNING','CANCELLING'):raise Conflict('Dừng Solver trước khi hủy kết quả.')
            job.cancel_requested=True;job.status='CANCELLED';job.result=None
            return {'discarded':True}

    @app.get('/api/annual-plans/{plan_id}/revisions')
    def history(plan_id:int):
        with service.sessions() as s:
            plan=require(s,m.AnnualPlan,plan_id)
            rows=[row_dict(x) for x in s.scalars(select(m.AnnualRevision).where(m.AnnualRevision.plan_id==plan_id).order_by(m.AnnualRevision.number.desc()))]
            if not rows and plan.baseline_frozen:rows=[dict(id=0,plan_id=plan_id,number=0,versions=r.manifest(s,plan_id),reason='Kế hoạch năm ban đầu',effective_date=f'{plan.year}-01-01')]
            return rows

    @app.get('/api/annual-plans/{plan_id}/revisions/{number}')
    def revision_detail(plan_id:int,number:int,compare_to:int|None=None):
        with service.sessions() as s:
            def resolve(n):
                row=s.scalar(select(m.AnnualRevision).where(m.AnnualRevision.plan_id==plan_id,m.AnnualRevision.number==n))
                if row:return row.versions
                plan=require(s,m.AnnualPlan,plan_id)
                if n==0 and not r.latest(s,plan_id) and plan.baseline_frozen:return r.manifest(s,plan_id)
                raise ValueError('Không có revision kế hoạch.')
            versions=resolve(number);old=resolve(compare_to) if compare_to is not None else versions
            months=[]
            for mid,vid in versions.items():
                version=require(s,m.ScheduleVersion,vid);snap=require(s,m.InputSnapshot,version.snapshot_id);data,prefs=deserialize(snap.payload)
                codes=codes_for(s,vid);checked=check_grid(data,codes,prefs,snap.work_policy)
                old_codes=codes_for(s,old[mid])
                changes=[dict(employee_id=i,day=str(d),before=old_codes.get((i,d)),after=c) for (i,d),c in sorted(codes.items()) if old_codes.get((i,d))!=c]
                months.append(dict(month_id=int(mid),calendar=calendar(data,codes),checks=checked['checks'],findings=checked['findings'],changes=changes))
            return dict(number=number,months=months)

    @app.get('/api/annual-plans/{plan_id}/revisions/{number}/export')
    def export(plan_id:int,number:int):
        from openpyxl import Workbook
        from .db import ROOT
        detail=revision_detail(plan_id,number)
        wb=Workbook();meta=wb.active;meta.title='Revision';meta.append(['Plan',plan_id,'V0-R'+str(number)])
        for row in detail['months']:
            cal=row['calendar'];ws=wb.create_sheet('T'+str(cal['month']['month']));ws.append(['ID','Họ tên']+[d['date'] for d in cal['days']])
            codes={(a['employee_id'],a['day']):a['code'] for a in cal['assignments']}
            for e in cal['employees']:
                ws.append([e['id'],e['name']]+[codes[e['id'],d['date']] for d in cal['days']]);ws.cell(ws.max_row,2).data_type='s'
            ws.freeze_panes='C2';ws.column_dimensions['B'].width=28
        path=download_directory()/f'V0_{plan_id}_R{number}_{uuid4().hex[:8]}.xlsx';wb.save(path);wb.close()
        return download_response(path,filename=f'V0_{plan_id}_R{number}.xlsx')
