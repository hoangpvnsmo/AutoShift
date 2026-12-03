"""Hand-count date-effective ledgers and verify independent CP expressions."""
from dataclasses import replace
from datetime import date
from sqlalchemy import delete,select
from ortools.sat.python import cp_model
from tests.test_v50 import DBCase,fixture,seed_month,ASOF
from autoshift5 import models as m,business as b
from autoshift5.repository import load_month,snapshot,codes_for
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.cascade_model import CascadeFrame,LinkedModel,physical_previous
from autoshift5.year_metrics import YearMetrics
from autoshift5.year_balance_cp import add_terms
from autoshift5.repair_balance_context import month_record
from autoshift5.repair import RepairOptions
from autoshift5.worker import execute
from autoshift5.schemas import JobInput,ConfirmInput
from autoshift5.cascade_service import confirm_cascade
from autoshift5.business_api import Approval,Swap
from autoshift5.domain import CODE_ID,deserialize
from core.data.effective_staff import employee_on
from core.model.model_builder import build_model
from core.constraints.hard_constraints import add_shift_eligibility
from validator.quality import validate_quality


class EffectiveInputTests(DBCase):
    def test_monthly_permission_edit_replaces_partial_grants_and_preserves_other_months(self):
        _,_,mid=self.seed()
        with self.service.sessions.begin() as s:
            s.add_all([m.Permission(employee_id=1,shift=3,valid_from=date(2027,12,1),valid_until=date(2028,3,31)),
                m.Permission(employee_id=1,shift=3,valid_from=date(2028,2,1),valid_until=date(2028,6,30)),
                m.Permission(employee_id=1,shift=2,valid_from=date(2028,1,10),valid_until=date(2028,1,20))])
            old=s.get(m.PlanningMonth,mid).baseline_version_id
        from autoshift5.schemas import EmployeeInput
        self.service.employee(EmployeeInput(revision=1,id=1,name='Updated',group='SHIFT',is_leader=True,allowed_shifts=[2],month_ids=[mid]))
        with self.service.sessions() as s:
            data,_=load_month(s,mid);person=data.employees[0]
            for day in (1,15,31):self.assertEqual(employee_on(data,person,date(2028,1,day)).allowed_shifts,(2,))
            grants=list(s.scalars(select(m.Permission).where(m.Permission.employee_id==1,m.Permission.shift==3)))
            self.assertEqual(sorted((g.valid_from,g.valid_until) for g in grants),[(date(2027,12,1),date(2027,12,31)),(date(2028,2,1),date(2028,6,30))])
            self.assertEqual(s.get(m.PlanningMonth,mid).baseline_version_id,old)

    def test_dated_relational_permissions_are_shared_by_solver_and_validator(self):
        _,codes,mid=self.seed()
        with self.service.sessions.begin() as s:
            s.execute(delete(m.Permission).where(m.Permission.employee_id==1))
            s.add_all([m.Permission(employee_id=1,shift=1,valid_from=date(2028,1,1),valid_until=date(2028,1,15)),
                m.Permission(employee_id=1,shift=2,valid_from=date(2028,1,16),valid_until=date(2028,1,31))])
        with self.service.sessions() as s:data,_=load_month(s,mid)
        person=data.employees[0]
        self.assertEqual(employee_on(data,person,date(2028,1,15)).allowed_shifts,(1,))
        state=employee_on(data,person,date(2028,1,16))
        self.assertEqual(state.allowed_shifts,(2,));self.assertTrue(state.active)
        self.assertTrue(state.support_allowed)
        ctx=build_model(data);add_shift_eligibility(ctx,data)
        ctx.model.add(ctx.x[1,date(2028,1,16),1]==1)
        self.assertEqual(cp_model.CpSolver().solve(ctx.model),cp_model.INFEASIBLE)
        wrong={**codes,(1,date(2028,1,16)):'1'}
        report=validate_quality(data,wrong)
        self.assertTrue(any(f.rule_id=='A06' for f in report.errors))

    def test_staff_override_retains_precedence_over_relational_envelope(self):
        data,_=fixture();person=data.employees[6]
        data=replace(data,rules={**data.rules,'dated_shift_permissions':{'7':[{'from':'2028-01-01','until':'2028-01-31','shift':2}]},
            'staff_changes':{'7':[{'from':'2028-01-16','group':'INACTIVE','is_leader':False,'allowed_shifts':[]}]}})
        self.assertEqual(employee_on(data,person,date(2028,1,15)).allowed_shifts,(2,))
        state=employee_on(data,person,date(2028,1,16))
        self.assertFalse(state.active);self.assertEqual(state.allowed_shifts,())

    def test_partial_shift_month_counts_and_cp_vector_match_by_hand(self):
        data,codes=fixture()
        data=replace(data,rules={**data.rules,'staff_changes':{'7':[{'from':'2028-01-31','group':'ADMIN','is_leader':False,'allowed_shifts':[2]}]}})
        frame=CascadeFrame(1,data,(),codes,None);ctx=YearMetrics([frame])
        rows,_,_,resource=ctx.counts(codes)
        self.assertEqual(rows[7]['total_shifts'],15)
        self.assertEqual(resource[1],1)
        self.assertEqual(ctx.weights['total_shifts'][7],30)
        self.assertEqual(ctx.weights['total_shifts'][8],31)
        record=next(r for r in month_record(data,codes)['employees'] if r['id']==7)
        self.assertEqual(record['shifts'],15)
        linked=LinkedModel([frame],None,RepairOptions(as_of=ASOF),quality=False,repair_terms=False)
        terms=add_terms(linked,ctx,codes,[0])
        for key,var in linked.values.items():linked.model.add(var==CODE_ID[codes[key]])
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        self.assertEqual(solver.solve(linked.model),cp_model.OPTIMAL,solver.solution_info())
        self.assertEqual([int(solver.value(t)) for _,t in terms],ctx.report(codes)['score'])

    def test_admin_becoming_shift_is_included_only_for_participating_days(self):
        data,codes=fixture();people=tuple(replace(e,group='ADMIN',is_leader=False) if e.id==7 else e for e in data.employees)
        data=replace(data,employees=people,rules={**data.rules,'staff_changes':{'7':[{'from':'2028-01-31','group':'SHIFT','is_leader':True,'allowed_shifts':[2]}]}})
        ctx=YearMetrics([CascadeFrame(1,data,(),codes,None)])
        self.assertIn(7,ctx.ids)
        self.assertEqual(ctx.counts(codes)[0][7]['total_shifts'],1)
        self.assertEqual(ctx.weights['total_shifts'][7],1)

    def test_hard_tail_uses_five_v2_days_and_preserves_sixth_v1_day(self):
        data,codes=fixture(2028,2)
        v1={(i,d):c for (i,d),c in data.previous.items()}
        physical={key:'OFF' if code!='OFF' else '2' for key,code in v1.items()}
        loaded=physical_previous(data,v1,physical)
        self.assertEqual(loaded.previous[7,date(2028,1,26)],v1[7,date(2028,1,26)])
        for number in range(27,32):self.assertEqual(loaded.previous[7,date(2028,1,number)],physical[7,date(2028,1,number)])

    def test_year_balance_without_overtime_keeps_v1_ledger_and_v2_boundary(self):
        with self.service.sessions.begin() as s:
            plan=m.AnnualPlan(year=2028,name='Physical boundary without overtime',baseline_frozen=True,status='PLANNED');s.add(plan);s.flush();pid=plan.id
            data,codes=fixture();jan=seed_month(s,data,codes,plan_id=pid)
            feb=seed_month(s,*fixture(2028,2),plan_id=pid)
            save_version(s,jan,snapshot(s,jan),codes,validate_month(data,codes).to_dict(),source='REPAIR')
        b.approve(self.service,jan,Approval(revision=1,actor='Leader'))
        changed=None;day=date(2028,1,31)
        for i in range(7,13):
            for j in range(i+1,13):
                if codes[i,day]==codes[j,day]:continue
                swap=Swap(revision=2,operational_revision=1,direct_edit=True,edits=[dict(employee_id=i,day=day,code=codes[j,day]),dict(employee_id=j,day=day,code=codes[i,day])])
                if b.swap(self.service,jan,swap)['validation']['valid']:
                    b.swap(self.service,jan,swap,True);changed=(i,j);break
            if changed:break
        self.assertIsNotNone(changed)
        with self.service.sessions() as s:
            v1=s.get(m.BusinessSchedule,jan).v1_id;v2=b.operational_codes(s,jan)
        job=self.service.enqueue(JobInput(revision=3,mode='BALANCE',annual_plan_id=pid,budget=2,max_changes=0,as_of=ASOF))
        execute(self.engine,job['id']);result=self.service.job(job['id'])
        self.assertEqual(result['status'],'SUCCEEDED',result['error'] or result['log'])
        with self.service.sessions() as s:
            versions=result['result']['version_ids'];self.assertEqual(codes_for(s,versions[0]),codes)
            saved,_=deserialize(s.get(m.InputSnapshot,s.get(m.ScheduleVersion,versions[1]).snapshot_id).payload)
            for i in changed:self.assertEqual(saved.previous[i,day],v2[i,day])
        confirm_cascade(self.service,job['id'],ConfirmInput(revision=3,expected_current_version_id=v1))
        with self.service.sessions() as s:
            self.assertEqual(s.get(m.BusinessSchedule,jan).v1_id,v1)
            self.assertEqual(b.operational_codes(s,jan),v2)
