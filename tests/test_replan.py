"""REPLAN integration on isolated SQLite, independent checks and real linked CP."""
from datetime import date
from sqlalchemy import select,func
from tests.test_v50 import DBCase,fixture,seed_month
from autoshift5 import models as m,business as b
from autoshift5.replan import ReplanInput,StaffChange,enqueue,confirm,frames_for,result_codes,manifest
from autoshift5.replan_worker import objective_for,inspect
from autoshift5.worker import execute
from autoshift5.schemas import Revision
from autoshift5.db import revision,bump
from autoshift5.repository import codes_for, snapshot, load_month
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.business_api import Approval,Swap
from autoshift5.domain import Conflict


class ReplanTests(DBCase):
    def test_monthly_repair_after_replan_accepts_added_roster_and_compares_versions(self):
        from tests.test_v50 import ASOF
        from autoshift5.schemas import JobInput
        pid,[mid]=self.seed_plan()
        with self.service.sessions.begin() as s:
            data,codes=fixture(2028,12)
            old=save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        job,result=self.run_replan(pid,[StaffChange(employee_id=19,name='New person',group='SHIFT',allowed_shifts=[2],is_leader=True,previous_codes=['OFF']*6)],budget=4)
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        confirm(self.service,pid,job['id'],Revision(revision=1))
        with self.service.sessions() as s:
            self.assertEqual(b.repair_reference(s,s.get(m.PlanningMonth,mid))[1],'V0_REPLAN')
        # Explicitly choosing the old V1 is also safe for a declared future entrant.
        repair=self.service.enqueue(JobInput(revision=2,mode='REPAIR',month_id=mid,baseline_version_id=old,as_of=ASOF,budget=5,repair_balance=False))
        execute(self.engine,repair['id']);out=self.service.job(repair['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'])
        comparison=self.service.compare(old,out['result']['version_ids'][0])
        self.assertTrue(any(c['employee_id']==19 and c['before'] is None for c in comparison['changes']))
    def test_insufficient_staff_and_demand_change(self):
        pid,_=self.seed_plan()
        changes=[StaffChange(employee_id=i,group='INACTIVE') for i in range(7,13)]
        _,failed=self.run_replan(pid,changes,budget=2)
        self.assertEqual(failed['status'],'INFEASIBLE',failed['error'])
        job,result=self.run_replan(pid,[],effective='2028-12-15',demand={'2':4},budget=6)
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        with self.service.sessions() as s:
            flat=result_codes(s,s.get(m.SolverRun,job['id']))
            for day in range(1,32):
                self.assertEqual(sum(c=='2' for (i,d),c in flat.items() if d.day==day),4 if day>=15 else 3)

    def test_staff_changes_revoke_legacy_checkpoint_proofs(self):
        from dataclasses import replace
        from pathlib import Path
        from core.engine.checkpoint import Checkpoint,fingerprints
        from core.engine.engine_checkpoint import historical_fingerprints,migrate_checkpoint
        data,_=fixture(2028,12);root=Path.cwd()
        old=Checkpoint(*historical_fingerprints(data,(),root,'48'),{},(),7)
        data=replace(data,rules={**data.rules,'staff_changes':{'7':[{'from':'2028-12-01','group':'INACTIVE','is_leader':False,'allowed_shifts':[]}]}})
        self.assertIsNone(migrate_checkpoint(old,data,(),root,fingerprints(data,(),root))[1])
    def test_v1_ledger_and_v2_tail_have_separate_sources(self):
        pid,(nov,dec)=self.seed_plan((11,12))
        with self.service.sessions.begin() as s:
            data,codes=fixture(2028,11)
            save_version(s,nov,snapshot(s,nov),codes,validate_month(data,codes).to_dict(),source='REPAIR')
        b.approve(self.service,nov,Approval(revision=1,actor='Leader'))
        found=False
        for i in range(7,13):
            for j in range(i+1,13):
                day=date(2028,11,30)
                if codes[i,day]==codes[j,day]:continue
                p=Swap(revision=2,operational_revision=1,direct_edit=True,edits=[dict(employee_id=i,day=day,code=codes[j,day]),dict(employee_id=j,day=day,code=codes[i,day])])
                if b.swap(self.service,nov,p)['validation']['valid']:
                    b.swap(self.service,nov,p,True);found=True;break
            if found:break
        self.assertTrue(found)
        raw=ReplanInput(revision=3,effective_date='2028-12-01',reason='Check separate sources',changes=[StaffChange(employee_id=7,group='SHIFT',allowed_shifts=[2],is_leader=False)],budget=8)
        job=enqueue(self.service,pid,raw)
        with self.service.sessions() as s:
            ledger,frames,_,original=frames_for(s,s.get(m.SolverRun,job['id']))
            self.assertEqual(ledger[0].baseline,codes)
            actual=b.operational_codes(s,nov)
            self.assertNotEqual(actual,codes)
            for key in [(i,day),(j,day)]:self.assertEqual(frames[0].data.previous[key],actual[key])
            objective=objective_for(s,s.get(m.SolverRun,job['id']),ledger,frames,original)
            self.assertEqual(objective.ledger[0].baseline,codes)
        execute(self.engine,job['id'])
        result=self.service.job(job['id']);self.assertEqual(result['status'],'SUCCEEDED',result['error'])

    def test_confirmation_failure_rolls_back_entire_revision_and_all_pointers(self):
        pid,_=self.seed_plan()
        job,result=self.run_replan(pid,[StaffChange(employee_id=7,group='SHIFT',allowed_shifts=[2],is_leader=False)],budget=3)
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        with self.service.sessions() as s:old=manifest(s,pid)
        with self.engine.begin() as conn:
            conn.exec_driver_sql("CREATE TRIGGER fail_replan_accept BEFORE INSERT ON annual_revisions WHEN NEW.number=1 BEGIN SELECT RAISE(ABORT,'simulated failure'); END")
        from sqlalchemy.exc import IntegrityError
        with self.assertRaises(IntegrityError):confirm(self.service,pid,job['id'],Revision(revision=1))
        with self.service.sessions() as s:
            self.assertEqual(revision(s),1);self.assertEqual(manifest(s,pid),old)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.AnnualRevision)),0)

    def test_shift_to_admin_keeps_admin_policy_and_standard_credit(self):
        pid,[mid]=self.seed_plan()
        with self.service.sessions.begin() as s:
            month=s.get(m.PlanningMonth,mid);old=s.get(m.RuleProfile,month.rule_profile_id)
            profile=m.RuleProfile(name='Explicit T hours',revision=1,rules=old.rules,work_policy={'min_rest_hours':8,'codes':{'T':{'kind':'work','start':'08:00','end':'17:00'}}})
            s.add(profile);s.flush();month.rule_profile_id=profile.id
        job,result=self.run_replan(pid,[StaffChange(employee_id=7,group='ADMIN',allowed_shifts=[2])],budget=8)
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        with self.service.sessions() as s:
            run=s.get(m.SolverRun,job['id']);_,frames,_,_=frames_for(s,run);flat=result_codes(s,run)
            self.assertFalse(inspect(frames,None,flat,run.options)[0][0]['report'].errors)
            for (i,d),c in flat.items():
                if i==7:self.assertNotEqual(c,'1')
        confirm(self.service,pid,job['id'],Revision(revision=1))
        with self.service.sessions() as s:
            data,_=load_month(s,mid)
            self.assertEqual(next(e.group for e in data.employees if e.id==7),'ADMIN')
            self.assertFalse(validate_month(data,codes_for(s,manifest(s,pid)[str(mid)]),work_policy=profile.work_policy).errors)
    def seed_plan(self,numbers=(12,)):
        with self.service.sessions.begin() as s:
            plan=m.AnnualPlan(year=2028,name='REPLAN fixture',baseline_frozen=True,status='PLANNED');s.add(plan);s.flush();pid=plan.id
            mids=[]
            for number in numbers:
                data,codes=fixture(2028,number);mids.append(seed_month(s,data,codes,plan_id=pid))
        return pid,mids

    def run_replan(self,pid,changes,effective='2028-12-01',rev=1,demand=None,budget=8):
        raw=ReplanInput(revision=rev,effective_date=effective,reason='Test long term change',changes=changes,demand=demand or {},budget=budget)
        job=enqueue(self.service,pid,raw);execute(self.engine,job['id']);result=self.service.job(job['id'])
        return job,result

    def test_remove_shift_trial_confirm_preserves_old_v0_and_creates_atomic_manifest(self):
        pid,[mid]=self.seed_plan()
        with self.service.sessions() as s:old=manifest(s,pid);before=codes_for(s,old[str(mid)])
        job,result=self.run_replan(pid,[StaffChange(employee_id=7,group='INACTIVE')])
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        with self.service.sessions() as s:
            self.assertEqual(manifest(s,pid),old)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.AnnualRevision)),0)
            flat=result_codes(s,s.get(m.SolverRun,job['id']))
            self.assertTrue(all(c=='OFF' for (i,d),c in flat.items() if i==7))
        applied=confirm(self.service,pid,job['id'],Revision(revision=1))
        self.assertEqual(applied['number'],1)
        with self.service.sessions() as s:
            rows=list(s.scalars(select(m.AnnualRevision).order_by(m.AnnualRevision.number)))
            self.assertEqual([r.number for r in rows],[0,1]);self.assertEqual(rows[0].versions,old)
            self.assertEqual(codes_for(s,old[str(mid)]),before)
            self.assertEqual(manifest(s,pid),rows[1].versions)
            self.assertNotIn('cells',s.get(m.SolverRun,job['id']).result['candidates'][0])
            data,_=load_month(s,mid)
            self.assertFalse(validate_month(data,codes_for(s,manifest(s,pid)[str(mid)])).errors)
        self.assertTrue(confirm(self.service,pid,job['id'],Revision(revision=1))['already_applied'])

    def test_add_shift_midmonth_has_explicit_history_and_can_apply_then_replan_again(self):
        pid,[mid]=self.seed_plan()
        change=StaffChange(employee_id=19,name='New staff',group='SHIFT',is_leader=True,allowed_shifts=[2],previous_codes=['OFF']*6)
        job,result=self.run_replan(pid,[change],effective='2028-12-15')
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        with self.service.sessions() as s:
            self.assertIsNone(s.get(m.Employee,19))
            flat=result_codes(s,s.get(m.SolverRun,job['id']))
            self.assertTrue(all(c=='OFF' for (i,d),c in flat.items() if i==19 and d.day<15))
        confirm(self.service,pid,job['id'],Revision(revision=1))
        next_job,result=self.run_replan(pid,[StaffChange(employee_id=19,group='INACTIVE')],effective='2028-12-25',rev=2)
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        confirm(self.service,pid,next_job['id'],Revision(revision=2))
        with self.service.sessions() as s:
            self.assertEqual([r.number for r in s.scalars(select(m.AnnualRevision).order_by(m.AnnualRevision.number))],[0,1,2])

    def test_leader_loss_is_enforced_independently_and_infeasible_does_not_change_plan(self):
        pid,[mid]=self.seed_plan()
        changes=[StaffChange(employee_id=i,group='SHIFT',allowed_shifts=[2],is_leader=False) for i in range(7,13)]
        with self.service.sessions() as s:old=manifest(s,pid)
        job,result=self.run_replan(pid,changes,budget=3)
        self.assertEqual(result['status'],'INFEASIBLE',result['error'])
        with self.service.sessions() as s:self.assertEqual(manifest(s,pid),old)
        with self.assertRaises(Conflict):confirm(self.service,pid,job['id'],Revision(revision=1))

    def test_stale_trial_rejected_and_no_official_revision_created(self):
        pid,_=self.seed_plan()
        job,result=self.run_replan(pid,[StaffChange(employee_id=7,group='SHIFT',allowed_shifts=[2],is_leader=False)],budget=4)
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        with self.service.sessions.begin() as s:
            # A counter increment alone is no longer evidence of stale inputs.
            # Change the actual plan inputs as well to exercise stale rejection.
            mid=s.scalar(select(m.PlanningMonth.id).where(m.PlanningMonth.annual_plan_id==pid))
            month=s.get(m.PlanningMonth,mid)
            s.add(m.Holiday(month_id=mid,day=date(month.year,month.month,1),note='Changed after trial'))
            bump(s,1)
        with self.assertRaises(Conflict):confirm(self.service,pid,job['id'],Revision(revision=2))
        with self.service.sessions() as s:self.assertEqual(s.scalar(select(func.count()).select_from(m.AnnualRevision)),0)

    def test_approved_v1_v2_stay_unchanged_when_replanning_same_month(self):
        pid,[mid]=self.seed_plan()
        with self.service.sessions.begin() as s:
            data,codes=fixture(2028,12)
            vid=save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        with self.service.sessions() as s:
            before=b.operational_codes(s,mid);approval=s.get(m.BusinessSchedule,mid).approved_at
        job,result=self.run_replan(pid,[StaffChange(employee_id=7,group='SHIFT',allowed_shifts=[2],is_leader=False)],effective='2028-12-15',rev=2,budget=4)
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        confirm(self.service,pid,job['id'],Revision(revision=2))
        with self.service.sessions() as s:
            row=s.get(m.BusinessSchedule,mid)
            self.assertEqual(row.v1_id,vid);self.assertEqual(row.approved_at,approval)
            self.assertEqual(b.operational_codes(s,mid),before)
            self.assertEqual(codes_for(s,vid),before)

    def test_preview_and_history_api_are_read_only(self):
        pid,_=self.seed_plan()
        from fastapi.testclient import TestClient
        from autoshift5.api import create_app
        with TestClient(create_app(self.path,start_workers=False)) as c:
            url=f'/api/annual-plans/{pid}'
            body=dict(revision=1,effective_date='2028-12-01',reason='Preview',changes=[dict(employee_id=7,group='INACTIVE')])
            response=c.post(url+'/replan-preview',json=body)
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(c.get(url+'/revisions').json()[0]['number'],0)
            self.assertEqual(c.get(url+'/revisions/0/export').status_code,200)
        with self.service.sessions() as s:
            self.assertEqual(revision(s),1)
            self.assertEqual(s.scalar(select(func.count()).select_from(m.AnnualRevision)),0)
