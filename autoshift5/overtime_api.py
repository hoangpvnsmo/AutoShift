"""Local overtime management, derived totals and Excel export."""
from uuid import uuid4
from datetime import date
from sqlalchemy import select
from fastapi.responses import FileResponse
from . import overtime as ot,models as m
from .db import revision,ROOT
from .repository import require
from .services import row_dict


def register(app,service):
    @app.get('/api/overtime/policy')
    def policy():
        with service.sessions() as s:return dict(revision=revision(s),policy=ot.current_policy(s))

    @app.put('/api/overtime/policy')
    def save_policy(payload:ot.PolicyInput):return ot.save_policy(service,payload)

    @app.get('/api/overtime')
    def entries(year:int|None=None,month:int|None=None,employee_id:int|None=None):
        with service.sessions() as s:
            query=select(m.OvertimeEntry).order_by(m.OvertimeEntry.day.desc(),m.OvertimeEntry.created_at.desc())
            if year:query=query.where(m.OvertimeEntry.day.between(date(year,month or 1,1),date(year+(month==12 or not month),1 if not month or month==12 else month+1,1)-__import__('datetime').timedelta(days=1)))
            if employee_id:query=query.where(m.OvertimeEntry.employee_id==employee_id)
            names={e.id:e.name for e in s.scalars(select(m.Employee))}
            rows=[{**row_dict(r),'employee_name':names[r.employee_id]} for r in s.scalars(query)]
            summary={}
            for r in rows:
                if r['status']!='CONFIRMED':continue
                key=(r['employee_id'],str(r['day'])[:7]);summary[key]=summary.get(key,0)+r['minutes']
            return dict(revision=revision(s),entries=rows,summary=[dict(employee_id=i,employee_name=names[i],month=mo,minutes=minutes) for (i,mo),minutes in summary.items()])

    @app.post('/api/overtime')
    def create(payload:ot.EntryInput):return ot.save_entry(service,payload)

    @app.put('/api/overtime/{entry_id}')
    def edit(entry_id:str,payload:ot.EntryInput):return ot.save_entry(service,payload,entry_id)

    @app.post('/api/overtime/{entry_id}/status')
    def transition(entry_id:str,payload:ot.Transition):return ot.transition(service,entry_id,payload)

    @app.get('/api/overtime/{entry_id}/history')
    def history(entry_id:str):
        with service.sessions() as s:
            require(s,m.OvertimeEntry,entry_id)
            return [row_dict(r) for r in s.scalars(select(m.OvertimeRevision).where(m.OvertimeRevision.entry_id==entry_id).order_by(m.OvertimeRevision.revision.desc()))]

    @app.get('/api/work-credit/{year}')
    def report(year:int):
        with service.sessions() as s:return ot.annual_report(s,year)

    @app.get('/api/overtime-export')
    def export(year:int,month:int|None=None,employee_id:int|None=None):
        from openpyxl import Workbook
        raw=entries(year,month,employee_id);wb=Workbook();ws=wb.active;ws.title='Them gio'
        ws.append(['ID','Nhân sự','Ngày','Nội dung','Phút','Giờ','Trạng thái','Người xác nhận'])
        for r in raw['entries']:
            ws.append([r['employee_id'],r['employee_name'],r['day'],r['description'],r['minutes'],r['minutes']/60,r['status'],r['confirmed_by']])
            for column in (2,4,8):ws.cell(ws.max_row,column).data_type='s'
        ws.freeze_panes='A2';ws.column_dimensions['D'].width=60
        total=wb.create_sheet('Tong hop');total.append(['ID','Nhân sự','Tháng','Phút đã xác nhận'])
        for r in raw['summary']:total.append([r['employee_id'],r['employee_name'],r['month'],r['minutes']]);total.cell(total.max_row,2).data_type='s'
        path=ROOT/'artifacts'/'exports'/f'Them_gio_{year}_{uuid4().hex[:8]}.xlsx';path.parent.mkdir(parents=True,exist_ok=True);wb.save(path);wb.close()
        return FileResponse(path,filename=path.name)
