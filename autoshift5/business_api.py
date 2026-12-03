"""Local-only transport for V0/V1/V2. Actor/consent are declarations, not authentication."""
from collections import defaultdict
from datetime import date
from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from . import business as b, models as m
from .db import bump, revision, audit
from .repository import require
from .serialization import row_dict
from .schemas import CellEdit,Revision
from .domain import Conflict, deserialize
from .downloads import directory as download_directory,response as download_response


class Approval(BaseModel):
    revision: int
    actor: str = Field(min_length=1,max_length=200)


class Swap(BaseModel):
    revision: int
    actor: str = Field(default='Nội bộ (chưa xác thực)',min_length=1,max_length=200)
    operational_revision: int
    edits: list[CellEdit] = Field(min_length=1,max_length=1000)
    consent: list[int] = Field(default_factory=list)
    reason: str = ''
    direct_edit: bool = False


class Draft(BaseModel):
    revision: int
    version_id: str


class Reopen(BaseModel):
    revision: int
    expected_v1_id: str
    operational_revision: int


def register(app: FastAPI, service):
    @app.get('/api/business/months/{month_id}/export')
    def export(month_id:int,kind:Literal['V0','V1','V2']='V0',published:bool=False):
        from fastapi.responses import FileResponse
        from core.reporting.excel_report import write_full_report
        from validator.quality import validate_quality
        from .db import ROOT
        from uuid import uuid4
        with service.sessions.begin() as s:
            from .publications import selected_version
            row=b.read_lifecycle(s,month_id)
            data,prefs,codes,snap=b.frame(s,row,kind,version_id=selected_version(s,row,kind,published),live=kind=='V2')
            path=download_directory()/f'AutoShift_{data.year}_{data.month}_{kind}_{uuid4().hex}.xlsx'
            path.parent.mkdir(parents=True,exist_ok=True)
            write_full_report(path,data,codes,validate_quality(data,codes,prefs=prefs,work_policy=snap.work_policy))
        return download_response(path,filename=f'AutoShift_{data.year}_{data.month}_{kind}.xlsx')

    @app.get('/api/business/months/{month_id}')
    def calendar(month_id:int, kind:Literal['V0','V1','V2']='V0',published:bool=False,include_year:bool=False):
        with service.sessions.begin() as s:
            row=b.read_lifecycle(s,month_id)
            state={**row_dict(row),'v0_id':row.v0_id}
            from .schedule_sources import current_recovery as current
            recovery=current(s,month_id)
            state['reopened']=bool(recovery)
            state['recovery_history']=[{k:v for k,v in row_dict(r).items() if k!='operational_snapshot'} for r in s.scalars(select(m.V1Reopen).where(m.V1Reopen.month_id==month_id).order_by(m.V1Reopen.created_at.desc()))]
            # V2 archives are available for audit through recovery history, not active assignments.
            from .publications import latest,selected_version
            publication=latest(s,month_id)
            state['preliminary_publication']=row_dict(publication) if publication else None
            state['preliminary_outdated']=bool(publication and publication.version_id!=row.v1_id)
            if publication and not row.approved_at and not state['preliminary_outdated']:
                from .input_dependencies import assert_versions_current
                try:assert_versions_current(s,[require(s,m.ScheduleVersion,publication.version_id)],revision(s))
                except Conflict:state['preliminary_outdated']=True
            state['publication_history']=[row_dict(p) for p in s.scalars(select(m.V1Publication).where(m.V1Publication.month_id==month_id).order_by(m.V1Publication.published_at.desc()))]
            state['v1_status']='APPROVED' if row.approved_at else 'PRELIMINARY' if publication and not state['preliminary_outdated'] else 'DRAFT'
            state['access_mode']='LOCAL_ONLY_NO_AUTHENTICATION'
            state['repair_baseline_id'],state['repair_baseline_source']=b.repair_reference(s,require(s,m.PlanningMonth,month_id))
            if not (row.v0_id if kind=='V0' else row.v1_id) or (kind=='V2' and not row.approved_at):
                return dict(lifecycle=state,calendar=None)
            vid=selected_version(s,row,kind,published)
            state['view_version_id']=vid
            state['is_published_view']=kind=='V1' and published
            data,prefs,codes,snap=b.frame(s,row,kind,version_id=vid,live=kind=='V2')
            state['disabled_validation_rules']=['B_WORK_TIME'] if data.rules.get('validate_nonshift_work_time') is False else []
            prior_months=s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.year==data.year,m.PlanningMonth.month<data.month)).all()
            approved_prior={x.month for x in prior_months if (s.get(m.BusinessSchedule,x.id) and s.get(m.BusinessSchedule,x.id).approved_at)}
            state['approved_history_gaps']=sorted(set(range(1,data.month))-approved_prior)
            state['boundary_history_days']=b.hard_history_days(data)
            result=b.check_grid(data,codes,prefs,snap.work_policy)
            base=service.calendar_in_session(s,month_id,vid)
            base['assignments']=[dict(employee_id=i,day=str(d),code=c) for (i,d),c in codes.items()]
            base['snapshot_validation']=base['validation']
            base['validation']=result['report']
            base['validation_scope']='CURRENT_OPERATIONAL_POLICY' if kind=='V2' else 'SNAPSHOT'
            from core.data.effective_staff import calendar_states
            base['effective_staff']=calendar_states(data)
            context=b.metric_context(s,data.year,'V2' if kind=='V2' else ('V0' if kind=='V0' else 'APPROVED'),month=data.month)
            stats=b.metrics(data,codes,context)
            if include_year:
                from .overtime import annual_report
                yearly={e['employee_id']:e for e in annual_report(s,data.year)['employees']}
                for i,values in stats.items():
                    values.update({k:yearly.get(i,{}).get(k) for k in ('recorded_credit','remaining_credit','forecast_credit','deviation_credit')})
            return dict(lifecycle=state,calendar=base,checks=result['checks'],findings=result['findings'],metrics=stats,year_metrics_loaded=include_year)

    @app.post('/api/business/months/{month_id}/draft')
    def draft(month_id:int,payload:Draft):
        with service.sessions.begin() as s:
            s.execute(update(m.State).where(m.State.id==1).values(revision=m.State.revision))
            if revision(s)!=payload.revision: raise Conflict('Đầu vào đã đổi; tải lại.')
            b.approved_guard(s,month_id)
            v=require(s,m.ScheduleVersion,payload.version_id)
            if v.month_id!=month_id or v.status!='DRAFT': raise ValueError('Chỉ chọn bản nháp đúng tháng làm V1.')
            from .input_dependencies import assert_versions_current
            assert_versions_current(s,[v],payload.revision)
            row=b.lifecycle(s,month_id);row.v1_id=v.id
            # Selecting a computed draft is metadata only, not an input mutation.
            audit(s,'SELECT_V1_DRAFT',month_id,{'version_id':v.id})
            return {'revision':payload.revision}

    @app.post('/api/business/months/{month_id}/approve')
    def approve(month_id:int,payload:Approval): return b.approve(service,month_id,payload)

    @app.get('/api/business/months/{month_id}/reopen-preview')
    def reopen_preview(month_id:int):
        from .reopening import preview
        return preview(service,month_id)

    @app.post('/api/business/months/{month_id}/reopen')
    def reopen(month_id:int,payload:Reopen):
        from .reopening import reopen as perform
        return perform(service,month_id,payload)

    @app.get('/api/business/months/{month_id}/recovery/{recovery_id}')
    def recovery_archive(month_id:int,recovery_id:str):
        with service.sessions() as s:
            record=require(s,m.V1Reopen,recovery_id)
            if record.month_id!=month_id:raise ValueError('Bản lưu không thuộc tháng này.')
            return row_dict(record)

    @app.post('/api/business/months/{month_id}/publish-preliminary')
    def publish_preliminary(month_id:int,payload:Revision):
        from .publications import publish
        return publish(service,month_id,payload)

    @app.post('/api/business/months/{month_id}/swap-preview')
    def preview(month_id:int,payload:Swap): return b.swap(service,month_id,payload)

    @app.post('/api/business/months/{month_id}/swap')
    def swap(month_id:int,payload:Swap): return b.swap(service,month_id,payload,True)

    @app.get('/api/business/months/{month_id}/swaps')
    def logs(month_id:int):
        with service.sessions() as s:
            cutoff=max((r.old_operational_revision for r in s.scalars(select(m.V1Reopen).where(m.V1Reopen.month_id==month_id))),default=-1)
            return [{**row_dict(x),'archived':x.after_revision<=cutoff} for x in s.scalars(select(m.SwapLog).where(m.SwapLog.month_id==month_id).order_by(m.SwapLog.created_at.desc()))]

    @app.get('/api/business/years/{year}')
    def year_metrics(year:int):
        with service.sessions() as s:
            totals={};missing=[];approved=[]
            from .schedule_sources import version_frames
            all_contexts=b.metric_context(s,year,('V0','APPROVED','FORECAST'))
            contexts={key:all_contexts[source] for key,source in [('plan','V0'),('approved','APPROVED'),('future','FORECAST')]}
            contexts['forecast']=contexts['future']
            months=list(s.execute(select(m.PlanningMonth,m.BusinessSchedule).outerjoin(m.BusinessSchedule,
                m.BusinessSchedule.month_id==m.PlanningMonth.id).where(m.PlanningMonth.year==year).order_by(m.PlanningMonth.month)))
            loaded=version_frames(s,[vid for month,row in months for vid in (month.baseline_version_id,row.v1_id if row else None)])
            for month,state in months:
                row=state or m.BusinessSchedule(month_id=month.id,planning_month=month)
                if row.approved_at: approved.append(month.month)
                else: missing.append(month.month)
                for bucket,vid in [('plan',row.v0_id),('approved',row.v1_id if row.approved_at else None),('future',row.v0_id if not row.approved_at else None),('forecast',row.v1_id if row.approved_at else row.v0_id)]:
                    if not vid: continue
                    _,snap,codes=loaded[vid]
                    data,_=deserialize(snap.payload)
                    stats=b.metrics(data,codes,contexts[bucket])
                    for e in data.employees:
                        item=totals.setdefault(e.id,dict(employee_id=e.id,name=e.name,group=e.group,allowed_shifts=list(e.allowed_shifts),plan={},approved={},future={},forecast={}))
                        for k,v in stats[e.id].items():
                            if k!='minutes_per_credit':item[bucket][k]=item[bucket].get(k,0)+v
            groups=defaultdict(list)
            for item in totals.values():
                keys=set(item['plan'])|set(item['approved'])|set(item['future'])
                # Group on equivalent duties and annual target, separate SHIFT from ADMIN.
                item['participation']=dict(shift_days=item['forecast'].get('shift_active_days',0),admin_days=item['forecast'].get('admin_active_days',0))
                item['comparison_group']=str((item['group'],item['allowed_shifts'],item['plan'].get('target'),item['participation']['shift_days']))
                groups[item['comparison_group']].append(item)
            summary={}
            for group,people in groups.items():
                summary[group]={}
                for key in people[0]['forecast']:
                    values=[p['forecast'].get(key,0) for p in people]
                    avg=sum(values)/len(values)
                    summary[group][key]=dict(min=min(values),max=max(values),mean=avg,gap=max(values)-min(values))
                    for p in people:p.setdefault('deviation',{})[key]=p['forecast'].get(key,0)-avg
            from .overtime import annual_report
            return dict(year=year,source='V1 APPROVED + V0 chưa duyệt; không sử dụng V2',approved_months=approved,unapproved_months=missing,missing_calendar_months=sorted(set(range(1,13))-set(approved)-set(missing)),employees=list(totals.values()),groups=summary,work_credit=annual_report(s,year))
