"""Month fairness, scoped CP/independent scores and timeout incumbents."""
import unittest
from unittest.mock import patch,MagicMock
from dataclasses import replace
from datetime import date
from ortools.sat.python import cp_model
from tests.test_v50 import fixture,ASOF
from tests.test_admin_support import admin_fixture
from tests.test_overtime import with_overtime
from core.data.models import Request
from core.data.calendar_utils import month_days
from autoshift5.cascade_model import CascadeFrame,LinkedModel,previous_with
from autoshift5.cascade import solve_cascade
from autoshift5.repair import RepairOptions
from autoshift5.replan_objectives import ReplanObjective
from autoshift5.domain import CODE_ID
from autoshift5.year_metrics import YearMetrics
from autoshift5.replan_worker import _window


def context(numbers=(3,4),overtime=False):
    frames=[]
    for n in numbers:
        data,codes=admin_fixture(month=n) if overtime else fixture(2028,n)
        if overtime:data=with_overtime(data)
        frames.append(CascadeFrame(n,data,(),codes,'fixture-'+str(n)))
    original={k:c for f in frames for k,c in f.baseline.items()}
    return frames,original,ReplanObjective([],frames,original,date(2028,numbers[0],1),())


class ReplanBalanceTests(unittest.TestCase):
    def test_equal_annual_totals_do_not_hide_monthly_imbalance(self):
        frames,flat,obj=context();bad=dict(flat)
        for f,giver,receiver in ((frames[0],7,10),(frames[1],10,7)):
            days=[d for d in month_days(f.data.year,f.data.month) if d.weekday()<5 and flat[giver,d]=='2' and flat[receiver,d]=='OFF'][:3]
            self.assertEqual(len(days),3)
            for d in days:bad[giver,d]='OFF';bad[receiver,d]='2'
        self.assertEqual(obj.counts(flat),obj.counts(bad))
        self.assertGreater(obj.monthly_score(bad),obj.monthly_score(flat))
        obj.level=1
        self.assertEqual(obj.score(flat)[:6],obj.score(bad)[:6])
        self.assertLess(obj.score(flat),obj.score(bad))

    def test_training_is_work_but_reduces_shift_availability(self):
        frames,flat,_=context((3,));f=frames[0]
        days=[d for d in month_days(2028,3) if f.baseline[7,d]=='2'][:2]
        data=replace(f.data,requests=tuple(Request(7,d,'DT') for d in days))
        f=replace(f,data=data);obj=ReplanObjective([],[f],flat,date(2028,3,1),())
        work=next(w for _,name,w in obj.month_groups if name=='work' and 7 in w)
        shifts=next(w for _,name,w in obj.month_groups if name=='total_shifts' and 7 in w)
        self.assertEqual(work[7],work[10]);self.assertLess(shifts[7],shifts[10])

    def test_window_cp_scores_match_whole_year_recount_with_overtime(self):
        frames,flat,obj=context((3,4,5),overtime=True);obj.level=1
        obj.reference=dict(flat)
        window=[replace(frames[1],data=previous_with(frames[1].data,flat))]
        linked=LinkedModel(window,frames[2],RepairOptions(ASOF),quality=False,repair_terms=False)
        for k,v in linked.values.items():linked.model.add(v==CODE_ID[flat[k]])
        terms=obj.terms(linked);solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=3
        status=solver.solve(linked.model)
        self.assertIn(status,(cp_model.FEASIBLE,cp_model.OPTIMAL))
        self.assertEqual([int(solver.value(v)) for _,v in terms],obj.score({k:flat[k] for k in linked.values}))

    def test_unknown_keeps_valid_incumbent_and_visits_month_goals(self):
        frames,flat,obj=context((3,));obj.level=1;obj.seed=flat
        fake=MagicMock();fake.solve.return_value=cp_model.UNKNOWN;fake.status_name.return_value='UNKNOWN'
        with patch('autoshift5.cascade.cp_model.CpSolver',return_value=fake):
            out=solve_cascade(frames,None,RepairOptions(ASOF,budget=3),objective_factory=obj)
        self.assertEqual(out.status,'FEASIBLE');self.assertEqual(out.entries[0]['codes'],flat)
        layers=out.attempts[0]['layers']
        self.assertTrue(any(l['layer'].startswith('MONTH_') and l['status']=='UNKNOWN' for l in layers))
        self.assertFalse(out.proof['r1_global_optimal'])

    def test_exchange_prefix_matches_independent_scores_after_transfer(self):
        frames,flat,obj=context((3,4),overtime=True);obj.level=1
        ctx=YearMetrics(frames);score=obj.exchange_score(ctx)
        day=next(d for d in month_days(2028,4) if flat[7,d]=='2' and flat[10,d]=='OFF')
        candidate={**flat,(7,day):'OFF',(10,day):'2'}
        for codes in (flat,candidate):
            rows,monthly,_,resource=ctx.counts(codes)
            point=score(rows,monthly,resource,0)
            self.assertEqual(list(point),obj.score(codes)[:len(point)])

    def test_cp_sparse_totals_match_changed_admin_support_and_custom_minutes(self):
        frames,flat,_=context((4,5),overtime=True)
        for f in frames:
            f.data.rules['overtime']['policy']={'enabled':True,'minutes_per_credit':420,'shift_minutes':{'1':60,'2':10,'3':5}}
            f.data.rules['overtime']['entries']=[dict(id='confirmed-once',employee_id=7,day='2028-04-03',minutes=720)]
        obj=ReplanObjective([],frames,flat,date(2028,4,1),());obj.level=1
        day=next(d for d in month_days(2028,4) if d.weekday()<5 and flat[7,d]=='2')
        candidate={**flat,(7,day):'OFF',(19,day):'2'}
        linked=LinkedModel([frames[0]],frames[1],RepairOptions(ASOF),quality=False,repair_terms=False)
        for k,v in linked.values.items():linked.model.add(v==CODE_ID[candidate[k]])
        terms=obj.terms(linked);solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        self.assertIn(solver.solve(linked.model),(cp_model.FEASIBLE,cp_model.OPTIMAL))
        self.assertEqual([int(solver.value(v)) for _,v in terms],obj.score(candidate))
        report=obj.report(candidate)
        self.assertEqual(report['admin'],sum(m['admin'] for m in report['months']))
        self.assertEqual(report['admin'],obj.counts(candidate)[2])

    def test_midmonth_fair_v1_prefix_is_separate_from_physical_history(self):
        frames,flat,_=context((3,4),overtime=True)
        day=next(d for d in month_days(2028,4) if flat[7,d]=='OFF')
        fair={(7,day):'CT'}
        obj=ReplanObjective([],frames,flat,date(2028,4,15),(),fair);obj.level=1
        ctx=YearMetrics(frames);score=obj.exchange_score(ctx)
        rows,monthly,_,resource=ctx.counts(flat)
        point=score(rows,monthly,resource,0)
        self.assertEqual(list(point),obj.score(flat)[:len(point)])
        self.assertEqual(flat[7,day],'OFF')
        block=[replace(frames[1],data=previous_with(frames[1].data,flat))]
        linked=LinkedModel(block,None,RepairOptions(ASOF),quality=False,repair_terms=False)
        for k,v in linked.values.items():linked.model.add(v==CODE_ID[flat[k]])
        terms=obj.terms(linked);solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        self.assertIn(solver.solve(linked.model),(cp_model.FEASIBLE,cp_model.OPTIMAL))
        self.assertEqual([int(solver.value(v)) for _,v in terms],obj.score(flat))

    def test_quality_window_keeps_both_frozen_seams_and_matches_full_score(self):
        frames,flat,obj=context((3,4,5),overtime=True)
        obj.level=2
        block,next_index=_window(frames,flat,1,1,True)
        self.assertEqual(next_index,3)
        self.assertEqual([f.status for f in block],['ACTUAL',frames[1].status,'ACTUAL'])
        linked=LinkedModel(block,None,RepairOptions(ASOF),quality=True,repair_terms=False)
        for k,v in linked.values.items():linked.model.add(v==CODE_ID[flat[k]])
        terms=obj.terms(linked);solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        self.assertIn(solver.solve(linked.model),(cp_model.FEASIBLE,cp_model.OPTIMAL))
        self.assertEqual([int(solver.value(v)) for _,v in terms],obj.score(flat))


if __name__=='__main__':unittest.main()
