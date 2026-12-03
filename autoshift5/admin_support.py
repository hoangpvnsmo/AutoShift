"""Shared dated permissions, immutable solver capture and live conflict warnings."""
from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from pydantic import StrictBool
from sqlalchemy import select
from core.data.calendar_utils import month_days
from core.data.effective_staff import employee_on,admin_support_allowed
from . import models as m
from .schemas import Revision
from .db import bump,revision,audit
from .repository import require,codes_for
from .domain import deserialize,now,LOCAL_TZ
from .serialization import row_dict


KEY='admin_support_permissions'


class DefaultInput(Revision):
    allowed:StrictBool


class ExceptionInput(DefaultInput):
    employee_id:int
    valid_from:date
    valid_until:date


def view(s,day=None):
    day=day or now().astimezone(LOCAL_TZ).date()
    defaults={r.employee_id:r.allowed for r in s.scalars(select(m.AdminSupportDefault))}
    exceptions=[row_dict(r) for r in s.scalars(select(m.AdminSupportException).order_by(m.AdminSupportException.employee_id,m.AdminSupportException.valid_from))]
    data=SimpleNamespace(rules={KEY:dict(defaults={str(i):v for i,v in defaults.items()},exceptions=[
        dict(employee_id=r['employee_id'],**{'from':str(r['valid_from']),'until':str(r['valid_until'])},allowed=r['allowed']) for r in exceptions])})
    admin_ids=set(s.scalars(select(m.MonthlySetting.employee_id).where(m.MonthlySetting.group=='ADMIN')))
    people=[dict(employee_id=e.id,name=e.name,group=e.group,is_admin=e.group=='ADMIN' or e.id in admin_ids,
        default_allowed=defaults.get(e.id,True),effective_allowed=admin_support_allowed(data,e.id,day)) for e in s.scalars(select(m.Employee).order_by(m.Employee.id))]
    return dict(revision=revision(s),day=str(day),employees=people,exceptions=exceptions,warnings=conflicts(s,config=data.rules[KEY]))


def conflicts(s,employee_id=None,*,config=None):
    """Inspect current pointers only; never mutate assignments or historic snapshots."""
    from .schedule_sources import version_frames
    from .input_data import support_configuration
    config=config if config is not None else support_configuration(s)
    warnings=[]
    months=list(s.execute(select(m.PlanningMonth,m.BusinessSchedule).outerjoin(m.BusinessSchedule,
        m.BusinessSchedule.month_id==m.PlanningMonth.id).order_by(m.PlanningMonth.year,m.PlanningMonth.month)))
    loaded=version_frames(s,[vid for month,row in months for vid in (month.baseline_version_id,month.current_version_id,row.v1_id if row else None)])
    operational={}
    for a in s.scalars(select(m.OperationalAssignment)):
        operational.setdefault(a.month_id,{})[a.employee_id,a.day]=a.code
    for month,row in months:
        versions={}
        v0=(row.v0_id if row else None) or month.baseline_version_id
        if v0:versions['V0']=v0
        if row and row.v1_id:versions['V1']=row.v1_id
        elif month.current_version_id:versions['CURRENT']=month.current_version_id
        if row and row.approved_at:versions['V2']=row.v1_id
        for kind,vid in versions.items():
            version,snap,saved=loaded[vid]
            data,_=deserialize(snap.payload);data=attach(s,data,config);people={e.id:e for e in data.employees}
            if kind=='V2':
                cells=operational.get(month.id) or saved
            else:cells=saved
            for (i,d),code in cells.items():
                if employee_id is not None and i!=employee_id:continue
                if code not in ('1','2','3') or i not in people:continue
                if employee_on(data,people[i],d).group!='ADMIN' or admin_support_allowed(data,i,d):continue
                protected=kind=='V2' or kind=='V1' and bool(row.approved_at) or version.status in ('PUBLISHED','ACTUAL')
                warnings.append(dict(employee_id=i,name=people[i].name,day=str(d),code=code,kind=kind,month_id=month.id,
                    year=month.year,month=month.month,approved=bool(protected),version_id=vid,
                    message='Ca đã có không phù hợp quyền hỗ trợ mới. Lịch giữ nguyên; cần người quản lý xử lý.'))
    return warnings


def response(s,employee_id,first=date.min,last=date.max):
    warnings=conflicts(s,employee_id)
    affected=[]
    for month in s.scalars(select(m.PlanningMonth).join(m.MonthlySetting).where(m.MonthlySetting.employee_id==employee_id).order_by(m.PlanningMonth.year,m.PlanningMonth.month)):
        days=month_days(month.year,month.month)
        if days[0]<=last and first<=days[-1]:affected.append(dict(year=month.year,month=month.month,month_id=month.id))
    return dict(revision=revision(s),warnings=warnings,
        affected_months=affected)


def save_default(service,employee_id,payload):
    with service.sessions.begin() as s:
        bump(s,payload.revision);require(s,m.Employee,employee_id)
        row=s.get(m.AdminSupportDefault,employee_id);before=row.allowed if row else True
        if row:row.allowed=payload.allowed
        else:s.add(m.AdminSupportDefault(employee_id=employee_id,allowed=payload.allowed))
        audit(s,'ADMIN_SUPPORT_DEFAULT',employee_id,dict(before=before,allowed=payload.allowed));s.flush()
        return response(s,employee_id)


def save_exception(service,payload,exception_id=None):
    if payload.valid_until<payload.valid_from:raise ValueError('Ngày kết thúc phải từ ngày bắt đầu trở đi.')
    with service.sessions.begin() as s:
        bump(s,payload.revision);require(s,m.Employee,payload.employee_id)
        row=require(s,m.AdminSupportException,exception_id) if exception_id else None
        if row and row.employee_id!=payload.employee_id:raise ValueError('Không chuyển ngoại lệ sang nhân sự khác; xóa và tạo lại.')
        overlap=select(m.AdminSupportException.id).where(m.AdminSupportException.employee_id==payload.employee_id,
            m.AdminSupportException.valid_from<=payload.valid_until,m.AdminSupportException.valid_until>=payload.valid_from,
            m.AdminSupportException.allowed!=payload.allowed)
        if row:overlap=overlap.where(m.AdminSupportException.id!=row.id)
        if s.scalar(overlap.limit(1)):raise ValueError('Ngoại lệ chồng lấn có quyền mâu thuẫn; sửa khoảng ngày trước khi lưu.')
        before=row_dict(row) if row else None
        if row is None:row=m.AdminSupportException(employee_id=payload.employee_id);s.add(row)
        row.valid_from,row.valid_until,row.allowed=payload.valid_from,payload.valid_until,payload.allowed
        s.flush();audit(s,'ADMIN_SUPPORT_EXCEPTION',row.id,dict(before=before,after=row_dict(row)))
        first=min(payload.valid_from,before['valid_from']) if before else payload.valid_from
        last=max(payload.valid_until,before['valid_until']) if before else payload.valid_until
        return dict(id=row.id,**response(s,payload.employee_id,first,last))


def remove_exception(service,exception_id,payload):
    with service.sessions.begin() as s:
        bump(s,payload.revision);row=require(s,m.AdminSupportException,exception_id);employee_id=row.employee_id
        first,last=row.valid_from,row.valid_until
        audit(s,'ADMIN_SUPPORT_EXCEPTION_DELETE',row.id,row_dict(row));s.delete(row);s.flush()
        return response(s,employee_id,first,last)


def register(app,service):
    @app.get('/api/admin-support')
    def read(day:date|None=None):
        with service.sessions() as s:return view(s,day)

    @app.put('/api/employees/{employee_id}/admin-support')
    def default(employee_id:int,payload:DefaultInput):return save_default(service,employee_id,payload)

    @app.post('/api/admin-support/exceptions')
    def create(payload:ExceptionInput):return save_exception(service,payload)

    @app.put('/api/admin-support/exceptions/{exception_id}')
    def edit(exception_id:int,payload:ExceptionInput):return save_exception(service,payload,exception_id)

    @app.delete('/api/admin-support/exceptions/{exception_id}')
    def remove(exception_id:int,payload:Revision):return remove_exception(service,exception_id,payload)

from .input_data import admin_support_configured as configured,attach_admin_support as attach
