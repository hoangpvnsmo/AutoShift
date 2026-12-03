"""Minute accounting, durable confirmation and real CP integration."""
from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from sqlalchemy import select
from tests.test_v50 import DBCase,fixture,seed_month,ASOF
from autoshift5 import models as m,business as b
from autoshift5 import overtime as ot
from autoshift5.schemas import Revision,JobInput
from autoshift5.worker import execute
from autoshift5.repository import snapshot, codes_for
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.cascade_model import CascadeFrame,LinkedModel
from autoshift5.repair import RepairOptions
from autoshift5.year_metrics import YearMetrics
from autoshift5.business_api import Approval,Swap
from core.data.overtime import ConvertedBalance,DEFAULT_POLICY
from ortools.sat.python import cp_model


def with_overtime(data,entries=(),on=True):
    return replace(data,rules={**data.rules,'overtime':{'policy':{**DEFAULT_POLICY,'enabled':on},'entries':list(entries)}})


class OvertimeTests(DBCase):
    def test_converted_year_windows_keep_global_change_cap_and_valid_seams(self):
        from autoshift5.year_balance import balance_year
        from autoshift5.validation import boundary_report
        frames=[];entry=dict(id='task',employee_id=7,day='2028-01-01',minutes=4800,revision=2)
        for number in (1,2,3):
            data,codes=fixture(2028,number);frames.append(CascadeFrame(number,with_overtime(data,[entry]),(),codes,None))
        result=balance_year(frames,None,RepairOptions(as_of=ASOF,budget=5,max_changes=2),window_months=1)
        self.assertEqual(result.status,'FEASIBLE');self.assertEqual(len(result.entries),3)
        self.assertLessEqual(result.metrics['changed_cells'],2)
        for left,right in zip(result.entries,result.entries[1:]):
            self.assertEqual(boundary_report(left['data'],left['codes'],right['data'],right['codes'])['errors'],0)

    def test_real_annual_generation_captures_policy_and_confirms_v0_atomically(self):
        from autoshift5.annual import confirm_plan
        with self.service.sessions.begin() as s:
            plan=m.AnnualPlan(year=2028,name='Converted annual test');s.add(plan);s.flush();pid=plan.id
            for number in (1,2):
                data,_=fixture(2028,number,fixed=True);seed_month(s,data,plan_id=pid)
        rev=self.enable()
        job=self.service.enqueue(JobInput(revision=rev,mode='ANNUAL',annual_plan_id=pid,budget=12,as_of=ASOF))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'] or out['log'])
        self.assertEqual(len(out['result']['boundaries']),1)
        self.assertEqual(out['result']['boundaries'][0]['errors'],0)
        confirm_plan(self.service,pid,out['result']['version_ids'],rev)
        with self.service.sessions() as s:
            for vid in out['result']['version_ids']:
                v=s.get(m.ScheduleVersion,vid);snap=s.get(m.InputSnapshot,v.snapshot_id)
                self.assertEqual(snap.payload['rules']['overtime']['policy']['shift_minutes']['1'],45)
                self.assertEqual(s.get(m.PlanningMonth,v.month_id).baseline_version_id,vid)

    def test_balance_job_confirmation_keeps_v1_and_physical_v2_distinct(self):
        from autoshift5.cascade_service import confirm_cascade
        from autoshift5.schemas import ConfirmInput
        from autoshift5.domain import deserialize
        with self.service.sessions.begin() as s:
            plan=m.AnnualPlan(year=2028,name='V1 V2 annual test',baseline_frozen=True,status='PLANNED');s.add(plan);s.flush();pid=plan.id
            data,codes=fixture();jan=seed_month(s,data,codes,plan_id=pid)
            fd,fc=fixture(2028,2);feb=seed_month(s,fd,fc,plan_id=pid)
            save_version(s,jan,snapshot(s,jan),codes,validate_month(data,codes).to_dict(),source='REPAIR')
        b.approve(self.service,jan,Approval(revision=1,actor='Leader'))
        found=False
        for i in range(7,13):
            for j in range(i+1,13):
                day=date(2028,1,31)
                if codes[i,day]==codes[j,day]:continue
                p=Swap(revision=2,operational_revision=1,direct_edit=True,edits=[dict(employee_id=i,day=day,code=codes[j,day]),dict(employee_id=j,day=day,code=codes[i,day])])
                if b.swap(self.service,jan,p)['validation']['valid']:
                    b.swap(self.service,jan,p,True);found=True;break
            if found:break
        self.assertTrue(found)
        rev=self.enable(3);confirmed=self.task(rev=rev);rev=confirmed['revision']
        with self.service.sessions() as s:
            v1=s.get(m.BusinessSchedule,jan).v1_id;v2=b.operational_codes(s,jan)
            before={mid:s.get(m.PlanningMonth,mid).baseline_version_id for mid in (jan,feb)}
        job=self.service.enqueue(JobInput(revision=rev,mode='BALANCE',annual_plan_id=pid,budget=6,max_changes=2,as_of=ASOF))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'] or out['log'])
        with self.service.sessions() as s:
            ids=out['result']['version_ids'];self.assertEqual(codes_for(s,ids[0]),codes)
            data,_=deserialize(s.get(m.InputSnapshot,s.get(m.ScheduleVersion,ids[1]).snapshot_id).payload)
            self.assertEqual(data.previous[i,day],v2[i,day]);self.assertEqual(data.previous[j,day],v2[j,day])
        confirm_cascade(self.service,job['id'],ConfirmInput(revision=rev,expected_current_version_id=v1))
        with self.service.sessions() as s:
            self.assertEqual(s.get(m.BusinessSchedule,jan).v1_id,v1)
            self.assertEqual(codes_for(s,v1),codes);self.assertEqual(b.operational_codes(s,jan),v2)
            self.assertEqual({mid:s.get(m.PlanningMonth,mid).baseline_version_id for mid in (jan,feb)},before)

    def test_replan_overtime_only_runs_and_creates_revision_on_confirmation(self):
        from autoshift5.replan import ReplanInput,enqueue,confirm,manifest,frames_for
        from autoshift5.replan_worker import objective_for
        with self.service.sessions.begin() as s:
            plan=m.AnnualPlan(year=2028,name='Credit only REPLAN',baseline_frozen=True,status='PLANNED');s.add(plan);s.flush();pid=plan.id
            data,codes=fixture(2028,12);seed_month(s,data,codes,plan_id=pid)
        rev=self.enable();confirmed=self.task(rev=rev);rev=confirmed['revision']
        with self.service.sessions() as s:before=manifest(s,pid)
        job=enqueue(self.service,pid,ReplanInput(revision=rev,effective_date='2028-12-01',reason='Outside work obligation',budget=6))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'])
        with self.service.sessions() as s:
            run=s.get(m.SolverRun,job['id']);ledger,frames,_,original=frames_for(s,run)
            self.assertEqual(objective_for(s,run,ledger,frames,original).converted.manual[7],4800)
            self.assertEqual(manifest(s,pid),before)
        self.assertEqual(confirm(self.service,pid,job['id'],Revision(revision=rev))['number'],1)

    def test_fresh_month_uses_captured_annual_ledger_and_converted_refinement(self):
        self.seed(fixed=True);rev=self.enable();confirmed=self.task(rev=rev)
        with self.service.sessions.begin() as s:
            fd,fc=fixture(2028,2,fixed=True);feb=seed_month(s,fd,fc)
        job=self.service.enqueue(JobInput(revision=confirmed['revision'],mode='FRESH',month_id=feb,budget=8,as_of=ASOF))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'] or out['log'])
        with self.service.sessions() as s:
            proof=s.get(m.ScheduleVersion,out['result']['version_ids'][0]).proof
            report=proof['converted_month_balance']
            self.assertTrue(report['converted_enabled'])
            group=next(g for g in report['after'] if g['field']=='converted')
            self.assertGreater(group['counts']['7'] if '7' in group['counts'] else group['counts'][7],4800)

    def test_late_confirmation_is_captured_by_next_february_job_only(self):
        data,codes,jan=self.seed()
        with self.service.sessions.begin() as s:
            fd,fc=fixture(2028,2);feb=seed_month(s,fd,fc)
            save_version(s,jan,snapshot(s,jan),codes,validate_month(data,codes).to_dict(),source='REPAIR')
        b.approve(self.service,jan,Approval(revision=1,actor='Leader'));rev=self.enable(2)
        confirmed=self.task(rev=rev)
        job=self.service.enqueue(JobInput(revision=confirmed['revision'],mode='REPAIR',month_id=feb,as_of=ASOF,budget=4))
        with self.service.sessions.begin() as s:
            run=s.get(m.SolverRun,job['id']);old_sid=run.snapshots[0];run.status='CANCELLED';run.cancel_requested=True
        edited=ot.save_entry(self.service,ot.EntryInput(revision=confirmed['revision'],entry_revision=2,employee_id=7,day='2028-01-01',description='Late correction',minutes=60),confirmed['entry']['id'])
        changed=ot.transition(self.service,confirmed['entry']['id'],ot.Transition(revision=edited['revision'],entry_revision=3,status='CONFIRMED'))
        following=self.service.enqueue(JobInput(revision=changed['revision'],mode='REPAIR',month_id=feb,as_of=ASOF,budget=4))
        with self.service.sessions() as s:
            old=s.get(m.InputSnapshot,old_sid).payload['rules']['overtime']['entries']
            new=s.get(m.InputSnapshot,following['snapshots'][0]).payload['rules']['overtime']['entries']
            self.assertEqual(old[0]['minutes'],4800);self.assertEqual(new[0]['minutes'],60)
            self.assertEqual(codes_for(s,s.get(m.BusinessSchedule,jan).v1_id),codes)
    def test_year_balance_counts_january_manual_work_when_solving_february(self):
        from autoshift5.year_balance import balance_year
        jan,jc=fixture();feb,fc=fixture(2028,2)
        task=dict(id='jan-task',employee_id=7,day='2028-01-01',minutes=4800,revision=2)
        jan=with_overtime(jan,[task]);feb=with_overtime(feb,[task])
        frames=[CascadeFrame(1,jan,(),jc,None,status='ACTUAL',locks=tuple(jc)),CascadeFrame(2,feb,(),fc,None)]
        before=YearMetrics(frames).report({**jc,**fc})
        result=balance_year(frames,None,RepairOptions(as_of=ASOF,budget=8,max_changes=2))
        self.assertTrue(result.entries,result.status)
        self.assertEqual(result.entries[0]['codes'],jc)
        self.assertLess(result.metrics['annual_balance']['after']['score'],before['score'])
        self.assertEqual(YearMetrics(frames).converted.manual[7],4800)

    def test_replan_includes_annual_manual_minutes_and_cp_objective_matches(self):
        from autoshift5.replan_objectives import ReplanObjective
        jan,jc=fixture();feb,fc=fixture(2028,2)
        entry=dict(id='manual',employee_id=7,day='2028-01-01',minutes=4800,revision=3)
        jan=with_overtime(jan,[entry]);feb=with_overtime(feb,[entry])
        ledger=[CascadeFrame(1,jan,(),jc,None)];frames=[CascadeFrame(2,feb,(),fc,None)]
        objective=ReplanObjective(ledger,frames,{**jc,**fc},date(2028,2,1),[])
        self.assertEqual(objective.converted.manual[7],4800)
        linked=LinkedModel(frames,None,RepairOptions(as_of=ASOF,budget=3),quality=False,repair_terms=False)
        terms=objective.terms(linked)
        from autoshift5.domain import CODE_ID
        for k,v in linked.values.items():linked.model.add(v==CODE_ID[fc[k]])
        solver=cp_model.CpSolver();self.assertIn(solver.solve(linked.model),(cp_model.OPTIMAL,cp_model.FEASIBLE))
        self.assertEqual([solver.value(t) for _,t in terms],objective.score(fc))

    def test_api_filters_confirmation_audit_export_and_late_entries(self):
        self.seed();self.enable()
        from fastapi.testclient import TestClient
        from autoshift5.api import create_app
        with TestClient(create_app(self.path,start_workers=False)) as c:
            created=c.post('/api/overtime',json=dict(revision=2,employee_id=7,day='2028-01-01',description='Outside duty',minutes=4800))
            self.assertEqual(created.status_code,200,created.text);eid=created.json()['entry']['id']
            self.assertEqual(c.get('/api/overtime?year=2028&month=1&employee_id=7').json()['summary'],[])
            confirm=c.post(f'/api/overtime/{eid}/status',json=dict(revision=3,entry_revision=1,status='CONFIRMED',actor='Confirming officer'))
            self.assertEqual(confirm.status_code,200,confirm.text)
            self.assertEqual(c.get('/api/overtime?year=2028&month=1').json()['summary'][0]['minutes'],4800)
            self.assertEqual(c.get('/api/overtime?year=2028&month=2').json()['entries'],[])
            self.assertEqual(c.get('/api/overtime-export?year=2028').status_code,200)
            self.assertEqual(len(c.get(f'/api/overtime/{eid}/history').json()),2)
            self.assertEqual(c.get('/api/work-credit/2028').json()['employees'][6]['outside_extra_minutes'],4800)
    def enable(self,rev=1):return ot.save_policy(self.service,ot.PolicyInput(revision=rev,enabled=True,minutes_per_credit=480,shift_minutes={'1':45,'2':30,'3':30}))['revision']

    def task(self,eid=7,minutes=4800,rev=2):
        out=ot.save_entry(self.service,ot.EntryInput(revision=rev,employee_id=eid,day='2028-01-01',description='Outside shift task',minutes=minutes))
        row=out['entry'];return ot.transition(self.service,row['id'],ot.Transition(revision=out['revision'],entry_revision=row['revision'],status='CONFIRMED',actor='Test approver'))

    def test_exact_minutes_and_different_shift_types(self):
        data,codes=fixture();data=with_overtime(data)
        result=ot.breakdown(data,codes)
        self.assertEqual(result[1]['shift_extra_minutes'],result[1]['base_credit']*45)
        self.assertEqual(result[7]['shift_extra_minutes'],result[7]['base_credit']*30)
        self.assertEqual(result[1]['converted_minutes'],result[1]['base_credit']*480+result[1]['shift_extra_minutes'])
        self.assertEqual(result[1]['base_credit'],result[7]['base_credit'])
        self.assertNotEqual(result[1]['converted_minutes'],result[7]['converted_minutes'])

    def test_custom_rates_and_denominator_are_input_values(self):
        data,codes=fixture();data=with_overtime(data)
        data.rules['overtime']['policy']={'enabled':True,'minutes_per_credit':420,'shift_minutes':{'1':60,'2':10,'3':5}}
        result=ot.breakdown(data,codes)
        self.assertEqual(result[1]['shift_extra_minutes'],result[1]['base_credit']*60)
        self.assertEqual(result[7]['converted_minutes'],result[7]['base_credit']*420+result[7]['base_credit']*10)
        self.assertEqual(result[13]['shift_extra_minutes'],result[13]['base_credit']*5)

    def test_month_export_uses_captured_minutes_not_live_edits(self):
        data,codes,mid=self.seed();rev=self.enable();task=self.task(rev=rev)
        with self.service.sessions.begin() as s:
            snap=snapshot(s,mid);vid=save_version(s,mid,snap,codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        ot.save_entry(self.service,ot.EntryInput(revision=task['revision'],entry_revision=2,employee_id=7,day='2028-01-01',description='Changed',minutes=60),task['entry']['id'])
        from autoshift5.reporting import export_version
        from openpyxl import load_workbook
        path=export_version(self.service,vid,self.tmp.name)
        wb=load_workbook(path,data_only=True)
        try:
            rows=list(wb['Cong quy doi'].values);row=next(r for r in rows[1:] if r[0]==7)
            self.assertEqual(row[4],4800)
            self.assertEqual(row[6],row[2]*480+row[3]+4800)
        finally:wb.close()

    def test_only_confirmed_captured_and_edit_revokes_credit_without_mutating_snapshot(self):
        _,_,mid=self.seed();rev=self.enable()
        created=ot.save_entry(self.service,ot.EntryInput(revision=rev,employee_id=7,day='2028-01-01',description='Task',minutes=4800))
        row=created['entry']
        with self.service.sessions() as s:self.assertEqual(ot.captured_entries(s,2028),[])
        confirmed=ot.transition(self.service,row['id'],ot.Transition(revision=created['revision'],entry_revision=1,status='CONFIRMED'))
        with self.service.sessions.begin() as s:sid=snapshot(s,mid).id
        edited=ot.save_entry(self.service,ot.EntryInput(revision=confirmed['revision'],entry_revision=2,employee_id=7,day='2028-01-01',description='Correction',minutes=60),row['id'])
        with self.service.sessions() as s:
            self.assertEqual(ot.captured_entries(s,2028),[])
            self.assertEqual(s.get(m.InputSnapshot,sid).payload['rules']['overtime']['entries'][0]['minutes'],4800)
            self.assertEqual(len(list(s.scalars(select(m.OvertimeRevision)))),3)

    def test_year_cp_matches_integer_ledger_without_rounding_or_duplicate_entries(self):
        data,codes=fixture();entry=dict(id='task',employee_id=7,day='2028-01-01',minutes=4801,revision=2)
        data=with_overtime(data,[entry,entry]);frame=CascadeFrame(1,data,(),codes,None)
        ledger=ConvertedBalance([frame]);self.assertEqual(ledger.manual[7],4801)
        model=LinkedModel([frame],None,RepairOptions(as_of=ASOF,budget=3),quality=False,repair_terms=False)
        terms=ledger.terms(model,{})
        from autoshift5.domain import CODE_ID
        for k,v in model.values.items():model.model.add(v==CODE_ID[codes[k]])
        solver=cp_model.CpSolver();self.assertIn(solver.solve(model.model),(cp_model.OPTIMAL,cp_model.FEASIBLE))
        self.assertEqual([solver.value(t) for _,t in terms],list(ledger.score(codes)))
        self.assertEqual(ot.breakdown(data,codes)[7]['outside_extra_minutes'],4801)

    def test_disabled_keeps_original_year_score(self):
        data,codes=fixture();a=YearMetrics([CascadeFrame(1,data,(),codes,None)])
        off=with_overtime(data,[dict(id='x',employee_id=7,day='2028-01-01',minutes=99999)],False)
        other=YearMetrics([CascadeFrame(1,off,(),codes,None)])
        self.assertEqual(a.report(codes)['score'],other.report(codes)['score'])
        self.assertEqual(ot.breakdown(off,codes)[7]['total_converted_credit'],ot.breakdown(off,codes)[7]['base_credit'])

    def test_repair_no_new_request_can_gradually_reduce_duty_after_outside_work(self):
        data,codes,mid=self.seed()
        with self.service.sessions.begin() as s:vid=save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        rev=self.enable();confirmed=self.task(rev=rev)
        job=self.service.enqueue(JobInput(revision=confirmed['revision'],mode='REPAIR',month_id=mid,as_of=ASOF,budget=12,repair_balance=True))
        execute(self.engine,job['id']);out=self.service.job(job['id'])
        self.assertEqual(out['status'],'SUCCEEDED',out['error'])
        report=out['result']['repair']['repair_balance']
        self.assertLessEqual(report['selected_changes'],2)
        with self.service.sessions() as s:
            after=codes_for(s,out['result']['version_ids'][0])
            self.assertLess(sum(c in ('1','2','3') for (i,d),c in after.items() if i==7),sum(c in ('1','2','3') for (i,d),c in codes.items() if i==7))

    def test_v2_swaps_do_not_change_annual_credit(self):
        data,codes,mid=self.seed()
        with self.service.sessions.begin() as s:save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR')
        b.approve(self.service,mid,Approval(revision=1,actor='Approver'));rev=self.enable(2);confirmed=self.task(rev=rev)
        with self.service.sessions() as s:before=ot.annual_report(s,2028)
        p=Swap(revision=confirmed['revision'],operational_revision=1,direct_edit=True,edits=[dict(employee_id=7,day='2028-01-01',code='OFF'),dict(employee_id=10,day='2028-01-01',code='2')])
        b.swap(self.service,mid,p,True)
        with self.service.sessions() as s:self.assertEqual(ot.annual_report(s,2028),before)
