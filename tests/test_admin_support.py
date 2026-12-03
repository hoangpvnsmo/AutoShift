"""Dated ADMIN rights: independent checks, real solvers and immutable official grids."""
from dataclasses import replace
from datetime import date,timedelta
from sqlalchemy import select,func
from ortools.sat.python import cp_model
from fastapi.testclient import TestClient
from tests.test_v50 import DBCase,fixture,seed_month,ASOF
from core.data.models import Employee
from core.data.calendar_utils import month_days
from core.data.effective_staff import admin_support_allowed
from core.validation.admin_checks import admin_policy,admin_allowed,validate_support_permissions
from core.model.engine_model import build_stage3
from validator.quality import validate_quality
from autoshift5 import models as m,business as b,admin_support as a
from autoshift5.repository import load_month, snapshot, codes_for
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.schemas import Revision,JobInput
from autoshift5.business_api import Approval,Swap
from autoshift5.worker import execute
from autoshift5.db import revision
from autoshift5.domain import Conflict,deserialize
from autoshift5.api import create_app


def admin_fixture(year=2028,month=4,*,support=False):
    data,codes=fixture(year,month);days=month_days(year,month)
    people=tuple(Employee(i,'Admin '+str(i),'ADMIN',False,(2,3)) for i in range(19,24))
    code=lambda d:'T' if d.weekday()<5 else 'OFF'
    data=replace(data,employees=(*data.employees,*people),rules={**data.rules,'validate_nonshift_work_time':False},
        previous={**data.previous,**{(e.id,days[0]-timedelta(days=k)):code(days[0]-timedelta(days=k)) for e in people for k in range(1,7)}})
    codes={**codes,**{(e.id,d):code(d) for e in people for d in days}}
    if support:
        day=next(d for d in days if d.weekday()<5 and codes[7,d]=='2')
        codes[7,day]='OFF';codes[19,day]='2'
    validate_month(data,codes)
    return data,codes


class AdminSupportTests(DBCase):
    def seed_admin(self,numbers=(4,),support=False,plan=False):
        with self.service.sessions.begin() as s:
            pid=None
            if plan:
                p=m.AnnualPlan(year=2028,name='ADMIN rights test',baseline_frozen=True,status='PLANNED');s.add(p);s.flush();pid=p.id
            mids=[]
            for number in numbers:
                data,codes=admin_fixture(month=number,support=support);mids.append(seed_month(s,data,codes,plan_id=pid))
        return pid,mids

    def test_legacy_permissions_unchanged_when_no_personal_setting(self):
        _,[mid]=self.seed_admin()
        with self.service.sessions() as s:
            data,_=load_month(s,mid)
            self.assertNotIn(a.KEY,data.rules)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.AdminSupportDefault)),0)
            self.assertTrue(all(admin_support_allowed(data,i,date(2028,4,3)) for i in range(19,24)))

    def test_three_to_five_admins_in_april_may_then_three_in_june(self):
        _,mids=self.seed_admin((3,4,5,6));rev=1
        for i in (22,23):
            rev=a.save_default(self.service,i,a.DefaultInput(revision=rev,allowed=False))['revision']
            rev=a.save_exception(self.service,a.ExceptionInput(revision=rev,employee_id=i,valid_from='2028-04-01',valid_until='2028-05-31',allowed=True))['revision']
        with self.service.sessions() as s:
            for mid,n in zip(mids,(3,5,5,3)):
                data,_=load_month(s,mid)
                self.assertEqual(sum(admin_support_allowed(data,i,date(2028,data.month,1)) for i in range(19,24)),n)
            apr,_=load_month(s,mids[1]);may,_=load_month(s,mids[2]);jun,_=load_month(s,mids[3])
            self.assertTrue(admin_support_allowed(apr,23,date(2028,4,1)))
            self.assertTrue(admin_support_allowed(may,23,date(2028,5,31)))
            self.assertFalse(admin_support_allowed(jun,23,date(2028,6,1)))
            self.assertEqual(s.scalar(select(func.count()).select_from(m.AdminSupportDefault)),2)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.AdminSupportException)),2)
            self.assertTrue(all(a.KEY not in p.rules for p in s.scalars(select(m.RuleProfile))))

    def test_disabling_exception_restores_default_and_checks_endpoints(self):
        _,[mid]=self.seed_admin()
        a.save_exception(self.service,a.ExceptionInput(revision=1,employee_id=19,valid_from='2028-04-10',valid_until='2028-04-20',allowed=False))
        with self.service.sessions() as s:
            data,_=load_month(s,mid)
            self.assertTrue(admin_support_allowed(data,19,date(2028,4,9)))
            for n in (10,15,20):self.assertFalse(admin_support_allowed(data,19,date(2028,4,n)))
            self.assertTrue(admin_support_allowed(data,19,date(2028,4,21)))

    def test_conflicting_overlap_shared_endpoint_rejected_atomically_same_value_allowed(self):
        self.seed_admin()
        first=a.save_exception(self.service,a.ExceptionInput(revision=1,employee_id=19,valid_from='2028-04-01',valid_until='2028-04-20',allowed=True))
        with self.assertRaises(ValueError):a.save_exception(self.service,a.ExceptionInput(revision=2,employee_id=19,valid_from='2028-04-20',valid_until='2028-05-01',allowed=False))
        with self.service.sessions() as s:self.assertEqual(revision(s),2)
        second=a.save_exception(self.service,a.ExceptionInput(revision=2,employee_id=19,valid_from='2028-04-10',valid_until='2028-04-30',allowed=True))
        with self.assertRaises(ValueError):a.save_exception(self.service,a.ExceptionInput(revision=3,employee_id=19,valid_from='2028-04-10',valid_until='2028-04-30',allowed=False),second['id'])
        a.remove_exception(self.service,first['id'],Revision(revision=3))
        a.save_exception(self.service,a.ExceptionInput(revision=4,employee_id=19,valid_from='2028-05-01',valid_until='2028-05-31',allowed=False),second['id'])
        with self.service.sessions() as s:self.assertEqual(s.scalar(select(func.count()).select_from(m.AdminSupportException)),1)

    def test_snapshot_and_official_v1_v2_preserved_with_conflict_warning(self):
        _,[mid]=self.seed_admin(support=True);data,codes=admin_fixture(support=True)
        with self.service.sessions.begin() as s:
            vid=save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        result=a.save_default(self.service,19,a.DefaultInput(revision=2,allowed=False))
        self.assertTrue(any(w['kind']=='V1' and w['approved'] for w in result['warnings']))
        self.assertTrue(any(w['kind']=='V2' and w['approved'] for w in result['warnings']))
        with self.service.sessions() as s:
            self.assertEqual(codes_for(s,vid),codes);self.assertEqual(b.operational_codes(s,mid),codes)
            self.assertNotIn(a.KEY,s.get(m.InputSnapshot,s.get(m.ScheduleVersion,vid).snapshot_id).payload['rules'])
            live,_,_,_=b.frame(s,s.get(m.BusinessSchedule,mid),'V2')
            self.assertTrue(any(f.rule_id=='D_ALLOWED' for f in validate_quality(live,codes).errors))

    def test_swap_uses_live_rights_even_when_approved_snapshot_allowed_admin(self):
        _,[mid]=self.seed_admin();data,codes=admin_fixture()
        with self.service.sessions.begin() as s:save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR')
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        a.save_default(self.service,19,a.DefaultInput(revision=2,allowed=False))
        day=next(d for (i,d),c in codes.items() if i==7 and c=='2' and d.weekday()<5)
        payload=Swap(revision=3,operational_revision=1,direct_edit=True,edits=[dict(employee_id=7,day=day,code='OFF'),dict(employee_id=19,day=day,code='2')])
        result=b.swap(self.service,mid,payload)['validation']
        self.assertFalse(result['valid']);self.assertTrue(any(f['rule_id']=='D_ALLOWED' for f in result['findings']))
        with self.assertRaises(Conflict):b.swap(self.service,mid,payload,True)
        with self.service.sessions() as s:self.assertEqual(b.operational_codes(s,mid),codes)

    def test_solver_and_validator_agree_on_forbidden_admin_all_shifts(self):
        data,codes=admin_fixture(support=True)
        for allowed in (False,True):
            current=replace(data,rules={**data.rules,a.KEY:dict(defaults={'19':allowed},exceptions=[])})
            ctx,_,_,_=build_stage3(current)
            for (i,d,s),v in ctx.x.items():ctx.model.add(v==int(codes[i,d]==str(s)))
            solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=3
            status=solver.solve(ctx.model)
            self.assertEqual(status,cp_model.OPTIMAL if allowed else cp_model.INFEASIBLE)
            errors=validate_quality(current,codes).errors
            self.assertEqual(any(f.rule_id=='D_ALLOWED' for f in errors),not allowed)
        p=admin_policy(current);person=current.employees[-5]
        self.assertFalse(admin_allowed(person,date(2028,4,3),1,current,p))
        self.assertFalse(admin_allowed(person,date(2028,4,1),2,current,p))
        self.assertFalse(admin_allowed(replace(person,is_leader=True),date(2028,4,3),2,current,p))
        self.assertFalse(admin_allowed(replace(person,allowed_shifts=()),date(2028,4,3),2,current,p))

    def test_monthly_repair_removes_forbidden_support_and_preserves_baseline(self):
        _,[mid]=self.seed_admin(support=True)
        with self.service.sessions() as s:old=s.get(m.PlanningMonth,mid).current_version_id;before=codes_for(s,old)
        a.save_default(self.service,19,a.DefaultInput(revision=1,allowed=False))
        job=self.service.enqueue(JobInput(revision=2,mode='REPAIR',month_id=mid,budget=7,as_of=ASOF,repair_balance=False))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'] or out['log'])
        with self.service.sessions() as s:
            candidate=codes_for(s,out['result']['version_ids'][0])
            self.assertFalse(any(i==19 and c in ('1','2','3') for (i,d),c in candidate.items()))
            self.assertEqual(codes_for(s,old),before);self.assertEqual(s.get(m.PlanningMonth,mid).current_version_id,old)

    def test_cascade_repairs_both_affected_months(self):
        _,mids=self.seed_admin((4,5),support=True)
        a.save_exception(self.service,a.ExceptionInput(revision=1,employee_id=19,valid_from='2028-04-01',valid_until='2028-05-31',allowed=False))
        job=self.service.enqueue(JobInput(revision=2,mode='REPAIR',month_id=mids[0],cascade=True,cascade_months=2,budget=12,as_of=ASOF,repair_balance=False))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'] or out['log']);self.assertEqual(len(out['result']['version_ids']),2)
        with self.service.sessions() as s:
            for vid in out['result']['version_ids']:
                self.assertFalse(any(i==19 and c in ('1','2','3') for (i,d),c in codes_for(s,vid).items()))

    def test_replan_rights_only_creates_revision_without_per_month_config_copy(self):
        from autoshift5.replan import ReplanInput,enqueue,confirm,manifest
        pid,[mid]=self.seed_admin((12,),support=True,plan=True)
        a.save_default(self.service,19,a.DefaultInput(revision=1,allowed=False))
        with self.service.sessions() as s:before=manifest(s,pid)
        job=enqueue(self.service,pid,ReplanInput(revision=2,effective_date='2028-12-01',reason='ADMIN support rights change',budget=7))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'])
        self.assertEqual(confirm(self.service,pid,job['id'],Revision(revision=2))['number'],1)
        with self.service.sessions() as s:
            self.assertNotEqual(manifest(s,pid),before)
            month=s.get(m.PlanningMonth,mid)
            self.assertNotIn(a.KEY,s.get(m.RuleProfile,month.rule_profile_id).rules)
            self.assertFalse(any(i==19 and c in ('1','2','3') for (i,d),c in codes_for(s,month.baseline_version_id).items()))

    def test_api_boundaries_invalid_intervals_stale_and_crud(self):
        self.seed_admin()
        with TestClient(create_app(self.path,start_workers=False)) as c:
            out=c.put('/api/employees/19/admin-support',json=dict(revision=1,allowed=False));self.assertEqual(out.status_code,200,out.text)
            body=dict(revision=2,employee_id=19,valid_from='2028-04-01',valid_until='2028-05-31',allowed=True)
            out=c.post('/api/admin-support/exceptions',json=body);self.assertEqual(out.status_code,200,out.text);eid=out.json()['id']
            for day,expected in [('2028-03-31',False),('2028-04-01',True),('2028-05-31',True),('2028-06-01',False)]:
                row=next(r for r in c.get('/api/admin-support?day='+day).json()['employees'] if r['employee_id']==19)
                self.assertEqual(row['effective_allowed'],expected)
            out=c.post('/api/admin-support/exceptions',json={**body,'revision':3,'valid_from':'2028-05-31','valid_until':'2028-06-02','allowed':False})
            self.assertEqual(out.status_code,422)
            out=c.put('/api/employees/19/admin-support',json=dict(revision=2,allowed=True));self.assertEqual(out.status_code,409)
            out=c.put('/api/admin-support/exceptions/'+str(eid),json={**body,'revision':3,'valid_until':'2028-04-30'})
            self.assertEqual(out.status_code,200,out.text)
            out=c.request('DELETE','/api/admin-support/exceptions/'+str(eid),json=dict(revision=4));self.assertEqual(out.status_code,200,out.text)
            self.assertEqual(c.get('/api/admin-support').json()['exceptions'],[])
        with self.service.sessions() as s:
            self.assertEqual(len(list(s.scalars(select(m.AuditLog).where(m.AuditLog.action.like('ADMIN_SUPPORT%'))))),4)

    def test_invalid_snapshot_overlap_fails_config_validation(self):
        data,_=admin_fixture()
        data=replace(data,rules={**data.rules,a.KEY:dict(defaults={},exceptions=[
            dict(employee_id=19,**{'from':'2028-04-01','until':'2028-04-30'},allowed=True),
            dict(employee_id=19,**{'from':'2028-04-30','until':'2028-05-01'},allowed=False)])})
        with self.assertRaises(ValueError):validate_support_permissions(data)
