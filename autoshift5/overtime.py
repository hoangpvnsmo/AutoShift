"""Confirmed manual minutes and policy capture; no schedule mutation on entry edits."""
from copy import deepcopy
from dataclasses import replace
from datetime import date
from uuid import uuid4
from sqlalchemy import select
from pydantic import Field
from typing import Literal
from core.data.overtime import DEFAULT_POLICY,ConvertedBalance,policy
from core.data.calendar_utils import month_days,standard_credit
from . import models as m
from .schemas import Revision
from .db import bump,revision,audit
from .repository import require
from .services import row_dict
from .domain import now,Conflict,deserialize


class PolicyInput(Revision):
    enabled:bool
    minutes_per_credit:int=Field(default=480,ge=1,le=1440)
    shift_minutes:dict[Literal['1','2','3'],int]


class EntryInput(Revision):
    employee_id:int=Field(gt=0)
    day:date
    description:str=Field(min_length=1,max_length=4000)
    minutes:int=Field(ge=1,le=1000000)
    entry_revision:int|None=None


class Transition(Revision):
    entry_revision:int
    status:Literal['CONFIRMED','CANCELLED','DRAFT']
    actor:str=Field(default='Nội bộ (chưa xác thực)',min_length=1,max_length=200)


def current_policy(s):
    # Existing workers can finish safely while an additive upgrade is prepared.
    if not s.connection().exec_driver_sql("SELECT 1 FROM sqlite_master WHERE type='table' AND name='overtime_policy'").scalar():return deepcopy(DEFAULT_POLICY)
    row=s.get(m.OvertimePolicy,1)
    return deepcopy(row.payload if row else DEFAULT_POLICY)


def captured_entries(s,year):
    rows=s.scalars(select(m.OvertimeEntry).where(m.OvertimeEntry.status=='CONFIRMED',m.OvertimeEntry.day.between(date(year,1,1),date(year,12,31))).order_by(m.OvertimeEntry.id))
    return [dict(id=r.id,employee_id=r.employee_id,day=str(r.day),minutes=r.minutes,revision=r.revision) for r in rows]


def attach(s,data):
    p=current_policy(s)
    if not p['enabled']:
        return replace(data,rules={k:v for k,v in data.rules.items() if k!='overtime'}) if 'overtime' in data.rules else data
    rules={**data.rules,'overtime':dict(policy=p,entries=captured_entries(s,data.year) if p['enabled'] else [])}
    return replace(data,rules=rules)


def save_policy(service,payload):
    if set(payload.shift_minutes)!={'1','2','3'} or any(type(n)is not int or not 0<=n<=1440 for n in payload.shift_minutes.values()):raise ValueError('Cần định mức phút nguyên cho đủ ba ca, từ 0 đến 1440.')
    with service.sessions.begin() as s:
        bump(s,payload.revision)
        values=payload.model_dump(exclude={'revision'})
        row=s.get(m.OvertimePolicy,1)
        if row:row.payload=values
        else:s.add(m.OvertimePolicy(id=1,payload=values))
        audit(s,'OVERTIME_POLICY',1,values)
        return dict(revision=revision(s),policy=values)


def history(s,row):
    s.flush();s.add(m.OvertimeRevision(entry_id=row.id,revision=row.revision,payload=row_dict(row)))


def save_entry(service,payload,entry_id=None):
    with service.sessions.begin() as s:
        bump(s,payload.revision);require(s,m.Employee,payload.employee_id)
        if not payload.description.strip():raise ValueError('Cần nội dung công việc.')
        if entry_id:
            row=require(s,m.OvertimeEntry,entry_id)
            if row.revision!=payload.entry_revision:raise Conflict('Khoản thêm giờ đã đổi; tải lại trước khi sửa.')
            row.revision+=1
            row.employee_id,row.day,row.description,row.minutes=payload.employee_id,payload.day,payload.description.strip(),payload.minutes
            row.status='DRAFT';row.confirmed_at=row.confirmed_by=None
        else:
            row=m.OvertimeEntry(id=str(uuid4()),employee_id=payload.employee_id,day=payload.day,description=payload.description.strip(),minutes=payload.minutes,status='DRAFT',revision=1)
            s.add(row)
        history(s,row);audit(s,'OVERTIME_SAVE',row.id,{'entry_revision':row.revision})
        return dict(revision=revision(s),entry=row_dict(row))


def transition(service,entry_id,payload):
    with service.sessions.begin() as s:
        bump(s,payload.revision);row=require(s,m.OvertimeEntry,entry_id)
        if row.revision!=payload.entry_revision:raise Conflict('Khoản thêm giờ đã đổi; tải lại.')
        row.revision+=1;row.status=payload.status
        row.confirmed_by=payload.actor.strip() if row.status=='CONFIRMED' else None
        row.confirmed_at=now() if row.status=='CONFIRMED' else None
        if row.status=='CONFIRMED' and not row.confirmed_by:raise ValueError('Cần người xác nhận.')
        history(s,row);audit(s,'OVERTIME_'+row.status,row.id,{'actor':payload.actor,'entry_revision':row.revision,'declared_no_duplicate':row.status=='CONFIRMED'})
        return dict(revision=revision(s),entry=row_dict(row))


def breakdown(data,codes):
    p=policy(data);D=p['minutes_per_credit'];manual={};seen=set()
    for r in data.rules.get('overtime',{}).get('entries',[]) if p['enabled'] else []:
        if r['id'] in seen or date.fromisoformat(r['day']).month!=data.month or date.fromisoformat(r['day']).year!=data.year:continue
        seen.add(r['id']);manual[r['employee_id']]=manual.get(r['employee_id'],0)+r['minutes']
    out={}
    for e in data.employees:
        values=[codes[e.id,d] for d in month_days(data.year,data.month)]
        base=sum(data.rules['work_credit'][c] for c in values)
        auto=sum(p['shift_minutes'].get(c,0) for c in values) if p['enabled'] else 0
        outside=manual.get(e.id,0);total=base*D+auto+outside
        out[e.id]=dict(base_credit=base,shift_extra_minutes=auto,outside_extra_minutes=outside,
            shift_extra_credit=auto/D,outside_extra_credit=outside/D,
            extra_credit=(auto+outside)/D,total_converted_credit=total/D,converted_minutes=total,
            minutes_per_credit=D,standard_credit=standard_credit(data) if e.target_credit is None else e.target_credit)
    return out


def annual_report(s,year):
    from .repository import codes_for
    from .cascade_model import CascadeFrame
    frames=[];sources=[];totals={};D=current_policy(s)['minutes_per_credit']
    for month in s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.year==year).order_by(m.PlanningMonth.month)):
        row=s.get(m.BusinessSchedule,month.id)
        official=bool(row and row.approved_at)
        vid=row.v1_id if official else (row.v0_id if row and row.v0_id else month.baseline_version_id)
        if not vid:continue
        snap=require(s,m.InputSnapshot,require(s,m.ScheduleVersion,vid).snapshot_id);data,_=deserialize(snap.payload);data=attach(s,data)
        codes=codes_for(s,vid);frames.append(CascadeFrame(month.id,data,(),codes,vid));sources.append(dict(month=month.month,version_id=vid,kind='V1' if official else 'V0'))
        for i,b in breakdown(data,codes).items():
            e=next(e for e in data.employees if e.id==i)
            item=totals.setdefault(i,dict(employee_id=i,name=e.name,base_credit=0,shift_extra_minutes=0,outside_extra_minutes=0,recorded_minutes=0,remaining_minutes=0,standard_credit=0))
            for key in ('base_credit','shift_extra_minutes','standard_credit'):item[key]+=b[key]
            item['recorded_minutes' if official else 'remaining_minutes']+=b['base_credit']*D+b['shift_extra_minutes']
    p=current_policy(s)
    for r in captured_entries(s,year) if p['enabled'] else []:
        if r['employee_id'] not in totals:
            e=require(s,m.Employee,r['employee_id']);totals[e.id]=dict(employee_id=e.id,name=e.name,base_credit=0,shift_extra_minutes=0,outside_extra_minutes=0,recorded_minutes=0,remaining_minutes=0,standard_credit=0)
        totals[r['employee_id']]['outside_extra_minutes']+=r['minutes'];totals[r['employee_id']]['recorded_minutes']+=r['minutes']
    balance=ConvertedBalance(frames) if frames else None
    forecast={i:v['recorded_minutes']+v['remaining_minutes'] for i,v in totals.items()};W=sum(balance.weights.values()) if balance else 0
    fair=balance.counts({}) if balance else {}
    C=sum(fair.values())
    for i,item in totals.items():
        target=C*balance.weights.get(i,0)/W if W else 0
        fair_unit=balance.policy['minutes_per_credit'] if balance else D
        item.update(total_converted_credit=forecast[i]/D,forecast_credit=forecast[i]/D,recorded_credit=item['recorded_minutes']/D,
            remaining_credit=item['remaining_minutes']/D,extra_credit=(item['shift_extra_minutes']+item['outside_extra_minutes'])/D,
            target_converted_credit=target/fair_unit,deviation_credit=(fair.get(i,0)-target)/fair_unit,fairness_converted_credit=fair.get(i,0)/fair_unit)
    return dict(year=year,policy=p,employees=list(totals.values()),sources=sources,source='V1 đã duyệt + V0 hiện hành; không dùng V2. Nhiệm vụ xác nhận đếm một lần.')
